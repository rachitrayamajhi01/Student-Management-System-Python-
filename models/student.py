"""Student model: handles the `students` table."""

from models.db import run_query


def get_all_students(search=None):
    if search:
        like = f"%{search}%"
        return run_query(
            """
            SELECT * FROM students
            WHERE first_name LIKE %s OR last_name LIKE %s
               OR email LIKE %s OR program LIKE %s
            ORDER BY student_id DESC
            """,
            (like, like, like, like),
            fetch=True,
        )
    return run_query("SELECT * FROM students ORDER BY student_id DESC", fetch=True)


def get_student_by_id(student_id):
    return run_query(
        "SELECT * FROM students WHERE student_id = %s", (student_id,), fetch_one=True
    )


def get_student_by_user_id(user_id):
    return run_query(
        "SELECT * FROM students WHERE user_id = %s", (user_id,), fetch_one=True
    )


def email_exists(email, exclude_student_id=None):
    if exclude_student_id:
        row = run_query(
            "SELECT student_id FROM students WHERE email = %s AND student_id != %s",
            (email, exclude_student_id),
            fetch_one=True,
        )
    else:
        row = run_query(
            "SELECT student_id FROM students WHERE email = %s", (email,), fetch_one=True
        )
    return row is not None


def create_student(user_id, first_name, last_name, date_of_birth, gender, email,
                    phone, address, program, year_level):
    return run_query(
        """
        INSERT INTO students
            (user_id, first_name, last_name, date_of_birth, gender, email,
             phone, address, program, year_level)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (user_id, first_name, last_name, date_of_birth, gender, email,
         phone, address, program, year_level),
        commit=True,
    )


def update_student(student_id, first_name, last_name, date_of_birth, gender, email,
                    phone, address, program, year_level, status):
    run_query(
        """
        UPDATE students
        SET first_name = %s, last_name = %s, date_of_birth = %s, gender = %s,
            email = %s, phone = %s, address = %s, program = %s,
            year_level = %s, status = %s
        WHERE student_id = %s
        """,
        (first_name, last_name, date_of_birth, gender, email, phone, address,
         program, year_level, status, student_id),
        commit=True,
    )


def set_student_status(student_id, status):
    run_query(
        "UPDATE students SET status = %s WHERE student_id = %s",
        (status, student_id),
        commit=True,
    )


def delete_student(student_id):
    # Deleting the linked user cascades to the student row (see schema.sql).
    run_query(
        "DELETE FROM users WHERE user_id = (SELECT user_id FROM students WHERE student_id = %s)",
        (student_id,),
        commit=True,
    )
