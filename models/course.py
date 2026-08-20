"""Course model: handles `courses`, `course_prerequisites`, and `course_offerings`."""

from models.db import run_query


# ---------------------------------------------------------------
# Courses
# ---------------------------------------------------------------

def get_all_courses(search=None):
    if search:
        like = f"%{search}%"
        return run_query(
            """
            SELECT * FROM courses
            WHERE course_code LIKE %s OR course_name LIKE %s OR department LIKE %s
            ORDER BY course_code
            """,
            (like, like, like),
            fetch=True,
        )
    return run_query("SELECT * FROM courses ORDER BY course_code", fetch=True)


def get_active_courses():
    return run_query(
        "SELECT * FROM courses WHERE status = 'Active' ORDER BY course_code", fetch=True
    )


def get_course_by_id(course_id):
    return run_query(
        "SELECT * FROM courses WHERE course_id = %s", (course_id,), fetch_one=True
    )


def code_exists(course_code, exclude_course_id=None):
    if exclude_course_id:
        row = run_query(
            "SELECT course_id FROM courses WHERE course_code = %s AND course_id != %s",
            (course_code, exclude_course_id),
            fetch_one=True,
        )
    else:
        row = run_query(
            "SELECT course_id FROM courses WHERE course_code = %s", (course_code,), fetch_one=True
        )
    return row is not None


def create_course(course_code, course_name, description, credit_hours, department):
    return run_query(
        """
        INSERT INTO courses (course_code, course_name, description, credit_hours, department)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (course_code, course_name, description, credit_hours, department),
        commit=True,
    )


def update_course(course_id, course_code, course_name, description, credit_hours,
                   department, status):
    run_query(
        """
        UPDATE courses
        SET course_code = %s, course_name = %s, description = %s,
            credit_hours = %s, department = %s, status = %s
        WHERE course_id = %s
        """,
        (course_code, course_name, description, credit_hours, department, status, course_id),
        commit=True,
    )


def set_course_status(course_id, status):
    run_query(
        "UPDATE courses SET status = %s WHERE course_id = %s", (status, course_id), commit=True
    )


# ---------------------------------------------------------------
# Prerequisites
# ---------------------------------------------------------------

def get_prerequisites(course_id):
    """Return the list of courses required before taking `course_id`."""
    return run_query(
        """
        SELECT cp.prerequisite_id, c.course_id, c.course_code, c.course_name
        FROM course_prerequisites cp
        JOIN courses c ON c.course_id = cp.prerequisite_course_id
        WHERE cp.course_id = %s
        """,
        (course_id,),
        fetch=True,
    )


def add_prerequisite(course_id, prerequisite_course_id):
    if course_id == prerequisite_course_id:
        raise ValueError("A course cannot be a prerequisite of itself.")
    return run_query(
        """
        INSERT INTO course_prerequisites (course_id, prerequisite_course_id)
        VALUES (%s, %s)
        """,
        (course_id, prerequisite_course_id),
        commit=True,
    )


def remove_prerequisite(prerequisite_id):
    run_query(
        "DELETE FROM course_prerequisites WHERE prerequisite_id = %s",
        (prerequisite_id,),
        commit=True,
    )


def prerequisite_link_exists(course_id, prerequisite_course_id):
    row = run_query(
        """
        SELECT prerequisite_id FROM course_prerequisites
        WHERE course_id = %s AND prerequisite_course_id = %s
        """,
        (course_id, prerequisite_course_id),
        fetch_one=True,
    )
    return row is not None


# ---------------------------------------------------------------
# Course Offerings
# ---------------------------------------------------------------

def get_all_offerings():
    return run_query(
        """
        SELECT o.*, c.course_code, c.course_name, c.credit_hours,
               l.first_name AS lecturer_first_name, l.last_name AS lecturer_last_name,
               (SELECT COUNT(*) FROM enrolments e
                WHERE e.offering_id = o.offering_id AND e.status = 'Enrolled') AS enrolled_count
        FROM course_offerings o
        JOIN courses c ON c.course_id = o.course_id
        JOIN lecturers l ON l.lecturer_id = o.lecturer_id
        ORDER BY o.academic_year DESC, o.semester, c.course_code
        """,
        fetch=True,
    )


def get_active_offerings():
    return run_query(
        """
        SELECT o.*, c.course_code, c.course_name, c.credit_hours,
               l.first_name AS lecturer_first_name, l.last_name AS lecturer_last_name,
               (SELECT COUNT(*) FROM enrolments e
                WHERE e.offering_id = o.offering_id AND e.status = 'Enrolled') AS enrolled_count
        FROM course_offerings o
        JOIN courses c ON c.course_id = o.course_id
        JOIN lecturers l ON l.lecturer_id = o.lecturer_id
        WHERE o.status = 'Active' AND c.status = 'Active'
        ORDER BY o.academic_year DESC, o.semester, c.course_code
        """,
        fetch=True,
    )


def get_offering_by_id(offering_id):
    return run_query(
        """
        SELECT o.*, c.course_code, c.course_name, c.credit_hours,
               l.first_name AS lecturer_first_name, l.last_name AS lecturer_last_name,
               (SELECT COUNT(*) FROM enrolments e
                WHERE e.offering_id = o.offering_id AND e.status = 'Enrolled') AS enrolled_count
        FROM course_offerings o
        JOIN courses c ON c.course_id = o.course_id
        JOIN lecturers l ON l.lecturer_id = o.lecturer_id
        WHERE o.offering_id = %s
        """,
        (offering_id,),
        fetch_one=True,
    )


def offering_exists(course_id, semester, academic_year, lecturer_id):
    row = run_query(
        """
        SELECT offering_id FROM course_offerings
        WHERE course_id = %s AND semester = %s AND academic_year = %s AND lecturer_id = %s
        """,
        (course_id, semester, academic_year, lecturer_id),
        fetch_one=True,
    )
    return row is not None


def create_offering(course_id, lecturer_id, semester, academic_year, room, capacity, schedule):
    return run_query(
        """
        INSERT INTO course_offerings
            (course_id, lecturer_id, semester, academic_year, room, capacity, schedule)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (course_id, lecturer_id, semester, academic_year, room, capacity, schedule),
        commit=True,
    )


def update_offering(offering_id, lecturer_id, room, capacity, schedule, status):
    run_query(
        """
        UPDATE course_offerings
        SET lecturer_id = %s, room = %s, capacity = %s, schedule = %s, status = %s
        WHERE offering_id = %s
        """,
        (lecturer_id, room, capacity, schedule, status, offering_id),
        commit=True,
    )
