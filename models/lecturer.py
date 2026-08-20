"""Lecturer model: handles the `lecturers` table."""

from models.db import run_query


def get_all_lecturers(search=None):
    if search:
        like = f"%{search}%"
        return run_query(
            """
            SELECT * FROM lecturers
            WHERE first_name LIKE %s OR last_name LIKE %s
               OR email LIKE %s OR department LIKE %s
            ORDER BY lecturer_id DESC
            """,
            (like, like, like, like),
            fetch=True,
        )
    return run_query("SELECT * FROM lecturers ORDER BY lecturer_id DESC", fetch=True)


def get_active_lecturers():
    return run_query(
        "SELECT * FROM lecturers WHERE status = 'Active' ORDER BY first_name",
        fetch=True,
    )


def get_lecturer_by_id(lecturer_id):
    return run_query(
        "SELECT * FROM lecturers WHERE lecturer_id = %s", (lecturer_id,), fetch_one=True
    )


def email_exists(email, exclude_lecturer_id=None):
    if exclude_lecturer_id:
        row = run_query(
            "SELECT lecturer_id FROM lecturers WHERE email = %s AND lecturer_id != %s",
            (email, exclude_lecturer_id),
            fetch_one=True,
        )
    else:
        row = run_query(
            "SELECT lecturer_id FROM lecturers WHERE email = %s", (email,), fetch_one=True
        )
    return row is not None


def create_lecturer(first_name, last_name, email, phone, department, specialization):
    return run_query(
        """
        INSERT INTO lecturers (first_name, last_name, email, phone, department, specialization)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (first_name, last_name, email, phone, department, specialization),
        commit=True,
    )


def update_lecturer(lecturer_id, first_name, last_name, email, phone, department,
                     specialization, status):
    run_query(
        """
        UPDATE lecturers
        SET first_name = %s, last_name = %s, email = %s, phone = %s,
            department = %s, specialization = %s, status = %s
        WHERE lecturer_id = %s
        """,
        (first_name, last_name, email, phone, department, specialization, status, lecturer_id),
        commit=True,
    )


def set_lecturer_status(lecturer_id, status):
    run_query(
        "UPDATE lecturers SET status = %s WHERE lecturer_id = %s",
        (status, lecturer_id),
        commit=True,
    )
