"""
Enrolment service: all business-rule validation for enrolling students
into course offerings lives here, kept separate from routes and models
so the rules are enforced no matter which route calls them.
"""

from config import Config
from models import course as course_model
from models import enrolment as enrolment_model


class EnrolmentError(Exception):
    """Raised with a user-friendly message when an enrolment rule is violated."""
    pass


def validate_and_enrol(student_id, offering_id):
    """
    Runs every enrolment precondition, then creates the enrolment.
    Raises EnrolmentError with a specific, human-readable message on failure.
    """
    offering = course_model.get_offering_by_id(offering_id)
    if not offering:
        raise EnrolmentError("The selected course offering does not exist.")

    if offering["status"] != "Active":
        raise EnrolmentError(
            f"Cannot enrol: the offering for {offering['course_code']} is not active."
        )

    course = course_model.get_course_by_id(offering["course_id"])
    if not course or course["status"] != "Active":
        raise EnrolmentError(
            f"Cannot enrol: {offering['course_code']} is not currently an active course."
        )

    existing = enrolment_model.get_enrolment(student_id, offering_id)
    if existing and existing["status"] in ("Enrolled", "Completed"):
        raise EnrolmentError(
            f"You are already enrolled in {offering['course_code']} for this term."
        )

    enrolled_count = enrolment_model.get_active_enrolment_count(offering_id)
    if enrolled_count >= offering["capacity"]:
        raise EnrolmentError(
            f"Cannot enrol in {offering['course_code']}: the course is full "
            f"({enrolled_count}/{offering['capacity']})."
        )

    # Prerequisite check
    prerequisites = course_model.get_prerequisites(offering["course_id"])
    if prerequisites:
        completed_course_ids = enrolment_model.get_completed_course_ids(student_id)
        missing = [p for p in prerequisites if p["course_id"] not in completed_course_ids]
        if missing:
            missing_codes = ", ".join(p["course_code"] for p in missing)
            raise EnrolmentError(
                f"Cannot enrol in {offering['course_code']}. "
                f"Prerequisite(s) not completed: {missing_codes}."
            )

    # Credit hour limit for the term
    current_credits = enrolment_model.get_current_term_credit_hours(
        student_id, offering["semester"], offering["academic_year"]
    )
    if current_credits + course["credit_hours"] > Config.MAX_CREDIT_HOURS_PER_TERM:
        raise EnrolmentError(
            f"Cannot enrol in {offering['course_code']}: this would exceed the "
            f"maximum of {Config.MAX_CREDIT_HOURS_PER_TERM} credit hours for the term "
            f"(currently at {current_credits})."
        )

    if existing and existing["status"] in ("Dropped", "Withdrawn"):
        # Re-enrolling after a previous drop/withdrawal: reuse the row via status update.
        enrolment_model.update_enrolment_status(existing["enrolment_id"], "Enrolled", None)
        return existing["enrolment_id"]

    return enrolment_model.create_enrolment(student_id, offering_id)


def drop_enrolment(student_id, enrolment_id):
    enrolment = enrolment_model.get_enrolment_by_id(enrolment_id)
    if not enrolment or enrolment["student_id"] != student_id:
        raise EnrolmentError("Enrolment not found.")
    if enrolment["status"] != "Enrolled":
        raise EnrolmentError("Only currently enrolled courses can be dropped.")
    enrolment_model.update_enrolment_status(enrolment_id, "Dropped", None)


def record_final_grade(enrolment_id, grade, completion_status="Completed"):
    """
    Administrator action: finalize a grade for an enrolment.
    Updates the enrolment row and writes/updates the permanent academic record.
    """
    enrolment = enrolment_model.get_enrolment_by_id(enrolment_id)
    if not enrolment:
        raise EnrolmentError("Enrolment not found.")

    enrolment_model.update_enrolment_status(enrolment_id, completion_status, grade)
    enrolment_model.create_academic_record(
        enrolment["student_id"], enrolment["offering_id"], grade, completion_status
    )
