"""Report service: aggregation queries backing the admin reporting pages."""

from models.db import run_query


def course_enrolment_report():
    return run_query(
        """
        SELECT c.course_code, c.course_name,
               CONCAT(l.first_name, ' ', l.last_name) AS lecturer_name,
               o.semester, o.academic_year, o.capacity,
               COUNT(e.enrolment_id) AS enrolled_count,
               (o.capacity - COUNT(e.enrolment_id)) AS available_seats
        FROM course_offerings o
        JOIN courses c ON c.course_id = o.course_id
        JOIN lecturers l ON l.lecturer_id = o.lecturer_id
        LEFT JOIN enrolments e ON e.offering_id = o.offering_id AND e.status = 'Enrolled'
        GROUP BY o.offering_id, c.course_code, c.course_name, lecturer_name,
                 o.semester, o.academic_year, o.capacity
        ORDER BY o.academic_year DESC, o.semester, c.course_code
        """,
        fetch=True,
    )


def student_enrolment_report():
    return run_query(
        """
        SELECT s.student_id, CONCAT(s.first_name, ' ', s.last_name) AS student_name,
               c.course_code, c.course_name, o.semester, o.academic_year, e.status
        FROM enrolments e
        JOIN students s ON s.student_id = e.student_id
        JOIN course_offerings o ON o.offering_id = e.offering_id
        JOIN courses c ON c.course_id = o.course_id
        ORDER BY s.last_name, o.academic_year DESC
        """,
        fetch=True,
    )


def course_popularity_report():
    return run_query(
        """
        SELECT c.course_code, c.course_name, COUNT(e.enrolment_id) AS total_enrolments
        FROM courses c
        LEFT JOIN course_offerings o ON o.course_id = c.course_id
        LEFT JOIN enrolments e ON e.offering_id = o.offering_id
            AND e.status IN ('Enrolled', 'Completed')
        GROUP BY c.course_id, c.course_code, c.course_name
        ORDER BY total_enrolments DESC
        """,
        fetch=True,
    )


def academic_performance_report():
    return run_query(
        """
        SELECT c.course_code, c.course_name,
               COUNT(r.record_id) AS total_students,
               ROUND(AVG(r.grade_point), 2) AS average_gpa,
               ROUND(
                   100.0 * SUM(CASE WHEN r.completion_status = 'Completed' AND r.grade_point >= 1.0 THEN 1 ELSE 0 END)
                   / NULLIF(COUNT(r.record_id), 0), 1
               ) AS pass_rate_percent
        FROM academic_records r
        JOIN course_offerings o ON o.offering_id = r.offering_id
        JOIN courses c ON c.course_id = o.course_id
        GROUP BY c.course_id, c.course_code, c.course_name
        ORDER BY average_gpa DESC
        """,
        fetch=True,
    )
