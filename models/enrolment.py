"""Enrolment model: handles `enrolments` and `academic_records`."""

from models.db import run_query


# ---------------------------------------------------------------
# Enrolments
# ---------------------------------------------------------------

def get_enrolment(student_id, offering_id):
    return run_query(
        "SELECT * FROM enrolments WHERE student_id = %s AND offering_id = %s",
        (student_id, offering_id),
        fetch_one=True,
    )


def get_enrolment_by_id(enrolment_id):
    return run_query(
        "SELECT * FROM enrolments WHERE enrolment_id = %s", (enrolment_id,), fetch_one=True
    )


def get_active_enrolment_count(offering_id):
    row = run_query(
        "SELECT COUNT(*) AS cnt FROM enrolments WHERE offering_id = %s AND status = 'Enrolled'",
        (offering_id,),
        fetch_one=True,
    )
    return row["cnt"] if row else 0


def get_student_enrolments(student_id):
    """Full enrolment history for a student, with course/offering details."""
    return run_query(
        """
        SELECT e.*, c.course_code, c.course_name, c.credit_hours,
               o.semester, o.academic_year, o.status AS offering_status,
               l.first_name AS lecturer_first_name, l.last_name AS lecturer_last_name
        FROM enrolments e
        JOIN course_offerings o ON o.offering_id = e.offering_id
        JOIN courses c ON c.course_id = o.course_id
        JOIN lecturers l ON l.lecturer_id = o.lecturer_id
        WHERE e.student_id = %s
        ORDER BY o.academic_year DESC, e.enrolment_date DESC
        """,
        (student_id,),
        fetch=True,
    )


def get_current_enrolments(student_id):
    return run_query(
        """
        SELECT e.*, c.course_code, c.course_name, c.credit_hours,
               o.semester, o.academic_year, o.schedule, o.room,
               l.first_name AS lecturer_first_name, l.last_name AS lecturer_last_name
        FROM enrolments e
        JOIN course_offerings o ON o.offering_id = e.offering_id
        JOIN courses c ON c.course_id = o.course_id
        JOIN lecturers l ON l.lecturer_id = o.lecturer_id
        WHERE e.student_id = %s AND e.status = 'Enrolled'
        ORDER BY o.academic_year DESC
        """,
        (student_id,),
        fetch=True,
    )


def get_completed_course_ids(student_id):
    """Set of course_ids the student has already COMPLETED (used for prerequisite checks)."""
    rows = run_query(
        """
        SELECT DISTINCT o.course_id
        FROM enrolments e
        JOIN course_offerings o ON o.offering_id = e.offering_id
        WHERE e.student_id = %s AND e.status = 'Completed'
        """,
        (student_id,),
        fetch=True,
    )
    return {row["course_id"] for row in rows}


def get_current_term_credit_hours(student_id, semester, academic_year):
    row = run_query(
        """
        SELECT COALESCE(SUM(c.credit_hours), 0) AS total
        FROM enrolments e
        JOIN course_offerings o ON o.offering_id = e.offering_id
        JOIN courses c ON c.course_id = o.course_id
        WHERE e.student_id = %s AND e.status = 'Enrolled'
          AND o.semester = %s AND o.academic_year = %s
        """,
        (student_id, semester, academic_year),
        fetch_one=True,
    )
    return row["total"] if row else 0


def create_enrolment(student_id, offering_id):
    return run_query(
        "INSERT INTO enrolments (student_id, offering_id) VALUES (%s, %s)",
        (student_id, offering_id),
        commit=True,
    )


def update_enrolment_status(enrolment_id, status, grade=None):
    run_query(
        "UPDATE enrolments SET status = %s, grade = %s WHERE enrolment_id = %s",
        (status, grade, enrolment_id),
        commit=True,
    )


# ---------------------------------------------------------------
# Academic Records
# ---------------------------------------------------------------

GRADE_POINTS = {
    "A": 4.00, "A-": 3.70,
    "B+": 3.30, "B": 3.00, "B-": 2.70,
    "C+": 2.30, "C": 2.00, "C-": 1.70,
    "D": 1.00,
    "F": 0.00,
}


def grade_to_point(grade):
    return GRADE_POINTS.get(grade.upper(), None) if grade else None


def create_academic_record(student_id, offering_id, grade, completion_status):
    grade_point = grade_to_point(grade) if completion_status == "Completed" else 0.00
    return run_query(
        """
        INSERT INTO academic_records
            (student_id, offering_id, grade, grade_point, completion_status)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            grade = VALUES(grade), grade_point = VALUES(grade_point),
            completion_status = VALUES(completion_status)
        """,
        (student_id, offering_id, grade, grade_point, completion_status),
        commit=True,
    )


def get_student_academic_records(student_id):
    return run_query(
        """
        SELECT r.*, c.course_code, c.course_name, c.credit_hours,
               o.semester, o.academic_year
        FROM academic_records r
        JOIN course_offerings o ON o.offering_id = r.offering_id
        JOIN courses c ON c.course_id = o.course_id
        WHERE r.student_id = %s
        ORDER BY o.academic_year DESC
        """,
        (student_id,),
        fetch=True,
    )


def calculate_gpa(student_id):
    """Simple credit-weighted GPA over all 'Completed' academic records."""
    rows = run_query(
        """
        SELECT r.grade_point, c.credit_hours
        FROM academic_records r
        JOIN course_offerings o ON o.offering_id = r.offering_id
        JOIN courses c ON c.course_id = o.course_id
        WHERE r.student_id = %s AND r.completion_status = 'Completed'
        """,
        (student_id,),
        fetch=True,
    )
    if not rows:
        return {"gpa": 0.0, "total_credits": 0}

    total_points = sum(r["grade_point"] * r["credit_hours"] for r in rows)
    total_credits = sum(r["credit_hours"] for r in rows)
    gpa = round(total_points / total_credits, 2) if total_credits else 0.0
    return {"gpa": gpa, "total_credits": total_credits}
