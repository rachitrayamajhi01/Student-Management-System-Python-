"""Student routes: dashboard, profile, browsing courses, enrolling, history, records."""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from mysql.connector import Error as DBError

from routes.decorators import role_required
from models import student as student_model
from models import course as course_model
from models import enrolment as enrolment_model
from services.enrolment_service import validate_and_enrol, drop_enrolment, EnrolmentError

student_bp = Blueprint("student", __name__, url_prefix="/student")


def _current_student():
    """Look up the students-table row for the logged-in user."""
    return student_model.get_student_by_user_id(session["user_id"])


@student_bp.route("/dashboard")
@role_required("student")
def dashboard():
    profile = _current_student()
    if not profile:
        flash("No student profile is linked to this account. Please contact an administrator.", "danger")
        return redirect(url_for("auth.login"))

    current = enrolment_model.get_current_enrolments(profile["student_id"])
    completed = [
        e for e in enrolment_model.get_student_enrolments(profile["student_id"])
        if e["status"] == "Completed"
    ]
    gpa_info = enrolment_model.calculate_gpa(profile["student_id"])
    available = course_model.get_active_offerings()

    return render_template(
        "student/dashboard.html",
        profile=profile,
        current=current,
        completed_count=len(completed),
        gpa_info=gpa_info,
        available_count=len(available),
    )


@student_bp.route("/profile")
@role_required("student")
def profile():
    profile = _current_student()
    if not profile:
        flash("No student profile is linked to this account.", "danger")
        return redirect(url_for("student.dashboard"))
    return render_template("student/profile.html", profile=profile)


@student_bp.route("/courses")
@role_required("student")
def available_courses():
    profile = _current_student()
    offerings = course_model.get_active_offerings()
    completed_ids = enrolment_model.get_completed_course_ids(profile["student_id"]) if profile else set()

    # Attach prerequisite-met flag for display purposes
    for o in offerings:
        prereqs = course_model.get_prerequisites(o["course_id"])
        o["prerequisites"] = prereqs
        o["prerequisites_met"] = all(p["course_id"] in completed_ids for p in prereqs)

    return render_template("student/available_courses.html", offerings=offerings)


@student_bp.route("/courses/<int:offering_id>")
@role_required("student")
def course_details(offering_id):
    offering = course_model.get_offering_by_id(offering_id)
    if not offering:
        flash("Course offering not found.", "danger")
        return redirect(url_for("student.available_courses"))
    prerequisites = course_model.get_prerequisites(offering["course_id"])
    return render_template("student/course_details.html", offering=offering, prerequisites=prerequisites)


@student_bp.route("/courses/<int:offering_id>/enrol", methods=["POST"])
@role_required("student")
def enrol(offering_id):
    profile = _current_student()
    if not profile:
        flash("No student profile is linked to this account.", "danger")
        return redirect(url_for("student.dashboard"))

    try:
        validate_and_enrol(profile["student_id"], offering_id)
        flash("You have been enrolled successfully.", "success")
    except EnrolmentError as e:
        flash(str(e), "danger")
    except DBError:
        flash("Could not complete enrolment due to a database error.", "danger")

    return redirect(url_for("student.available_courses"))


@student_bp.route("/enrolments")
@role_required("student")
def my_enrolments():
    profile = _current_student()
    current = enrolment_model.get_current_enrolments(profile["student_id"]) if profile else []
    return render_template("student/my_enrolments.html", current=current)


@student_bp.route("/enrolments/<int:enrolment_id>/drop", methods=["POST"])
@role_required("student")
def drop(enrolment_id):
    profile = _current_student()
    try:
        drop_enrolment(profile["student_id"], enrolment_id)
        flash("Course dropped.", "info")
    except EnrolmentError as e:
        flash(str(e), "danger")
    except DBError:
        flash("Could not drop the course due to a database error.", "danger")
    return redirect(url_for("student.my_enrolments"))


@student_bp.route("/history")
@role_required("student")
def enrolment_history():
    profile = _current_student()
    history = enrolment_model.get_student_enrolments(profile["student_id"]) if profile else []
    return render_template("student/enrolment_history.html", history=history)


@student_bp.route("/academic-records")
@role_required("student")
def academic_records():
    profile = _current_student()
    records = enrolment_model.get_student_academic_records(profile["student_id"]) if profile else []
    gpa_info = enrolment_model.calculate_gpa(profile["student_id"]) if profile else {"gpa": 0, "total_credits": 0}
    return render_template("student/academic_records.html", records=records, gpa_info=gpa_info)
