"""Administrator routes: dashboard, CRUD management, enrolment oversight, reports."""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from mysql.connector import Error as DBError, IntegrityError

from routes.decorators import role_required
from models.db import run_query
from models import student as student_model
from models import lecturer as lecturer_model
from models import course as course_model
from models import enrolment as enrolment_model
from models import user as user_model
from services.auth_service import hash_password
from services.enrolment_service import record_final_grade, EnrolmentError
from services import report_service

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# ---------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------

@admin_bp.route("/dashboard")
@role_required("administrator")
def dashboard():
    try:
        totals = run_query(
            """
            SELECT
                (SELECT COUNT(*) FROM students) AS total_students,
                (SELECT COUNT(*) FROM courses) AS total_courses,
                (SELECT COUNT(*) FROM lecturers) AS total_lecturers,
                (SELECT COUNT(*) FROM course_offerings WHERE status = 'Active') AS active_offerings,
                (SELECT COUNT(*) FROM enrolments) AS total_enrolments
            """,
            fetch_one=True,
        )
    except DBError:
        flash("Could not load dashboard statistics from the database.", "danger")
        totals = {"total_students": 0, "total_courses": 0, "total_lecturers": 0,
                   "active_offerings": 0, "total_enrolments": 0}
    return render_template("admin/dashboard.html", totals=totals)


# ---------------------------------------------------------------
# Student Management
# ---------------------------------------------------------------

@admin_bp.route("/students")
@role_required("administrator")
def students_list():
    search = request.args.get("q", "").strip()
    students = student_model.get_all_students(search or None)
    return render_template("admin/students.html", students=students, search=search)


@admin_bp.route("/students/add", methods=["GET", "POST"])
@role_required("administrator")
def student_add():
    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        date_of_birth = request.form.get("date_of_birth") or None
        gender = request.form.get("gender") or None
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        program = request.form.get("program", "").strip()
        year_level = request.form.get("year_level") or None

        errors = []
        if not first_name or not last_name:
            errors.append("First and last name are required.")
        if not email or "@" not in email:
            errors.append("A valid email is required.")
        if not username:
            errors.append("A username is required.")
        if not password or len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if student_model.email_exists(email):
            errors.append("A student with this email already exists.")
        if user_model.email_exists(email):
            errors.append("This email is already registered to a user account.")
        if user_model.username_exists(username):
            errors.append("This username is already taken.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("admin/student_form.html", student=request.form, mode="add")

        try:
            user_id = user_model.create_user(username, email, hash_password(password), "student")
            student_model.create_student(
                user_id, first_name, last_name, date_of_birth, gender, email,
                phone, address, program, year_level
            )
            flash(f"Student {first_name} {last_name} added successfully.", "success")
            return redirect(url_for("admin.students_list"))
        except (DBError, IntegrityError):
            flash("Could not save the student due to a database error.", "danger")
            return render_template("admin/student_form.html", student=request.form, mode="add")

    return render_template("admin/student_form.html", student=None, mode="add")


@admin_bp.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
@role_required("administrator")
def student_edit(student_id):
    existing = student_model.get_student_by_id(student_id)
    if not existing:
        flash("Student not found.", "danger")
        return redirect(url_for("admin.students_list"))

    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip()
        date_of_birth = request.form.get("date_of_birth") or None
        gender = request.form.get("gender") or None
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        program = request.form.get("program", "").strip()
        year_level = request.form.get("year_level") or None
        status = request.form.get("status", "Active")

        errors = []
        if not first_name or not last_name:
            errors.append("First and last name are required.")
        if not email or "@" not in email:
            errors.append("A valid email is required.")
        if student_model.email_exists(email, exclude_student_id=student_id):
            errors.append("Another student already uses this email.")

        if errors:
            for e in errors:
                flash(e, "danger")
            merged = {**existing, **request.form}
            return render_template("admin/student_form.html", student=merged, mode="edit")

        try:
            student_model.update_student(
                student_id, first_name, last_name, date_of_birth, gender, email,
                phone, address, program, year_level, status
            )
            flash("Student updated successfully.", "success")
            return redirect(url_for("admin.students_list"))
        except DBError:
            flash("Could not update the student due to a database error.", "danger")

    return render_template("admin/student_form.html", student=existing, mode="edit")


@admin_bp.route("/students/<int:student_id>/view")
@role_required("administrator")
def student_view(student_id):
    existing = student_model.get_student_by_id(student_id)
    if not existing:
        flash("Student not found.", "danger")
        return redirect(url_for("admin.students_list"))
    history = enrolment_model.get_student_enrolments(student_id)
    gpa_info = enrolment_model.calculate_gpa(student_id)
    return render_template("admin/student_view.html", student=existing, history=history, gpa_info=gpa_info)


@admin_bp.route("/students/<int:student_id>/deactivate", methods=["POST"])
@role_required("administrator")
def student_deactivate(student_id):
    student_model.set_student_status(student_id, "Inactive")
    flash("Student deactivated.", "info")
    return redirect(url_for("admin.students_list"))


@admin_bp.route("/students/<int:student_id>/activate", methods=["POST"])
@role_required("administrator")
def student_activate(student_id):
    student_model.set_student_status(student_id, "Active")
    flash("Student re-activated.", "info")
    return redirect(url_for("admin.students_list"))


@admin_bp.route("/students/<int:student_id>/delete", methods=["POST"])
@role_required("administrator")
def student_delete(student_id):
    try:
        student_model.delete_student(student_id)
        flash("Student deleted.", "info")
    except DBError:
        flash("Could not delete student — they may have existing enrolment records.", "danger")
    return redirect(url_for("admin.students_list"))


# ---------------------------------------------------------------
# Lecturer Management
# ---------------------------------------------------------------

@admin_bp.route("/lecturers")
@role_required("administrator")
def lecturers_list():
    search = request.args.get("q", "").strip()
    lecturers = lecturer_model.get_all_lecturers(search or None)
    return render_template("admin/lecturers.html", lecturers=lecturers, search=search)


@admin_bp.route("/lecturers/add", methods=["GET", "POST"])
@role_required("administrator")
def lecturer_add():
    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        department = request.form.get("department", "").strip()
        specialization = request.form.get("specialization", "").strip()

        errors = []
        if not first_name or not last_name:
            errors.append("First and last name are required.")
        if not email or "@" not in email:
            errors.append("A valid email is required.")
        if lecturer_model.email_exists(email):
            errors.append("A lecturer with this email already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("admin/lecturer_form.html", lecturer=request.form, mode="add")

        try:
            lecturer_model.create_lecturer(first_name, last_name, email, phone, department, specialization)
            flash(f"Lecturer {first_name} {last_name} added successfully.", "success")
            return redirect(url_for("admin.lecturers_list"))
        except DBError:
            flash("Could not save the lecturer due to a database error.", "danger")

    return render_template("admin/lecturer_form.html", lecturer=None, mode="add")


@admin_bp.route("/lecturers/<int:lecturer_id>/edit", methods=["GET", "POST"])
@role_required("administrator")
def lecturer_edit(lecturer_id):
    existing = lecturer_model.get_lecturer_by_id(lecturer_id)
    if not existing:
        flash("Lecturer not found.", "danger")
        return redirect(url_for("admin.lecturers_list"))

    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        department = request.form.get("department", "").strip()
        specialization = request.form.get("specialization", "").strip()
        status = request.form.get("status", "Active")

        errors = []
        if not first_name or not last_name:
            errors.append("First and last name are required.")
        if lecturer_model.email_exists(email, exclude_lecturer_id=lecturer_id):
            errors.append("Another lecturer already uses this email.")

        if errors:
            for e in errors:
                flash(e, "danger")
            merged = {**existing, **request.form}
            return render_template("admin/lecturer_form.html", lecturer=merged, mode="edit")

        try:
            lecturer_model.update_lecturer(
                lecturer_id, first_name, last_name, email, phone, department, specialization, status
            )
            flash("Lecturer updated successfully.", "success")
            return redirect(url_for("admin.lecturers_list"))
        except DBError:
            flash("Could not update the lecturer due to a database error.", "danger")

    return render_template("admin/lecturer_form.html", lecturer=existing, mode="edit")


@admin_bp.route("/lecturers/<int:lecturer_id>/deactivate", methods=["POST"])
@role_required("administrator")
def lecturer_deactivate(lecturer_id):
    lecturer_model.set_lecturer_status(lecturer_id, "Inactive")
    flash("Lecturer deactivated.", "info")
    return redirect(url_for("admin.lecturers_list"))


@admin_bp.route("/lecturers/<int:lecturer_id>/activate", methods=["POST"])
@role_required("administrator")
def lecturer_activate(lecturer_id):
    lecturer_model.set_lecturer_status(lecturer_id, "Active")
    flash("Lecturer re-activated.", "info")
    return redirect(url_for("admin.lecturers_list"))


# ---------------------------------------------------------------
# Course Management
# ---------------------------------------------------------------

@admin_bp.route("/courses")
@role_required("administrator")
def courses_list():
    search = request.args.get("q", "").strip()
    courses = course_model.get_all_courses(search or None)
    return render_template("admin/courses.html", courses=courses, search=search)


@admin_bp.route("/courses/add", methods=["GET", "POST"])
@role_required("administrator")
def course_add():
    if request.method == "POST":
        course_code = request.form.get("course_code", "").strip().upper()
        course_name = request.form.get("course_name", "").strip()
        description = request.form.get("description", "").strip()
        credit_hours = request.form.get("credit_hours")
        department = request.form.get("department", "").strip()

        errors = []
        if not course_code or not course_name:
            errors.append("Course code and name are required.")
        if not credit_hours or not credit_hours.isdigit() or int(credit_hours) <= 0:
            errors.append("Credit hours must be a positive number.")
        if course_model.code_exists(course_code):
            errors.append(f"Course code {course_code} already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("admin/course_form.html", course=request.form, mode="add")

        try:
            course_model.create_course(course_code, course_name, description, int(credit_hours), department)
            flash(f"Course {course_code} added successfully.", "success")
            return redirect(url_for("admin.courses_list"))
        except DBError:
            flash("Could not save the course due to a database error.", "danger")

    return render_template("admin/course_form.html", course=None, mode="add")


@admin_bp.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@role_required("administrator")
def course_edit(course_id):
    existing = course_model.get_course_by_id(course_id)
    if not existing:
        flash("Course not found.", "danger")
        return redirect(url_for("admin.courses_list"))

    if request.method == "POST":
        course_code = request.form.get("course_code", "").strip().upper()
        course_name = request.form.get("course_name", "").strip()
        description = request.form.get("description", "").strip()
        credit_hours = request.form.get("credit_hours")
        department = request.form.get("department", "").strip()
        status = request.form.get("status", "Active")

        errors = []
        if not course_code or not course_name:
            errors.append("Course code and name are required.")
        if not credit_hours or not credit_hours.isdigit() or int(credit_hours) <= 0:
            errors.append("Credit hours must be a positive number.")
        if course_model.code_exists(course_code, exclude_course_id=course_id):
            errors.append(f"Course code {course_code} is already used by another course.")

        if errors:
            for e in errors:
                flash(e, "danger")
            merged = {**existing, **request.form}
            return render_template("admin/course_form.html", course=merged, mode="edit")

        try:
            course_model.update_course(
                course_id, course_code, course_name, description, int(credit_hours), department, status
            )
            flash("Course updated successfully.", "success")
            return redirect(url_for("admin.courses_list"))
        except DBError:
            flash("Could not update the course due to a database error.", "danger")

    return render_template("admin/course_form.html", course=existing, mode="edit")


@admin_bp.route("/courses/<int:course_id>/deactivate", methods=["POST"])
@role_required("administrator")
def course_deactivate(course_id):
    course_model.set_course_status(course_id, "Inactive")
    flash("Course deactivated.", "info")
    return redirect(url_for("admin.courses_list"))


@admin_bp.route("/courses/<int:course_id>/activate", methods=["POST"])
@role_required("administrator")
def course_activate(course_id):
    course_model.set_course_status(course_id, "Active")
    flash("Course activated.", "info")
    return redirect(url_for("admin.courses_list"))


# ---------------------------------------------------------------
# Prerequisites
# ---------------------------------------------------------------

@admin_bp.route("/courses/<int:course_id>/prerequisites", methods=["GET", "POST"])
@role_required("administrator")
def course_prerequisites(course_id):
    course = course_model.get_course_by_id(course_id)
    if not course:
        flash("Course not found.", "danger")
        return redirect(url_for("admin.courses_list"))

    if request.method == "POST":
        prereq_course_id = request.form.get("prerequisite_course_id")
        if not prereq_course_id:
            flash("Please select a prerequisite course.", "danger")
        elif int(prereq_course_id) == course_id:
            flash("A course cannot be a prerequisite of itself.", "danger")
        elif course_model.prerequisite_link_exists(course_id, int(prereq_course_id)):
            flash("That prerequisite is already set for this course.", "warning")
        else:
            try:
                course_model.add_prerequisite(course_id, int(prereq_course_id))
                flash("Prerequisite added.", "success")
            except (DBError, ValueError):
                flash("Could not add the prerequisite due to a database error.", "danger")
        return redirect(url_for("admin.course_prerequisites", course_id=course_id))

    prerequisites = course_model.get_prerequisites(course_id)
    all_courses = [c for c in course_model.get_all_courses() if c["course_id"] != course_id]
    return render_template(
        "admin/course_prerequisites.html", course=course, prerequisites=prerequisites, all_courses=all_courses
    )


@admin_bp.route("/prerequisites/<int:prerequisite_id>/remove", methods=["POST"])
@role_required("administrator")
def prerequisite_remove(prerequisite_id):
    course_id = request.form.get("course_id")
    course_model.remove_prerequisite(prerequisite_id)
    flash("Prerequisite removed.", "info")
    return redirect(url_for("admin.course_prerequisites", course_id=course_id))


# ---------------------------------------------------------------
# Course Offerings
# ---------------------------------------------------------------

@admin_bp.route("/offerings")
@role_required("administrator")
def offerings_list():
    offerings = course_model.get_all_offerings()
    return render_template("admin/offerings.html", offerings=offerings)


@admin_bp.route("/offerings/add", methods=["GET", "POST"])
@role_required("administrator")
def offering_add():
    courses = course_model.get_active_courses()
    lecturers = lecturer_model.get_active_lecturers()

    if request.method == "POST":
        course_id = request.form.get("course_id")
        lecturer_id = request.form.get("lecturer_id")
        semester = request.form.get("semester")
        academic_year = request.form.get("academic_year")
        room = request.form.get("room", "").strip()
        capacity = request.form.get("capacity")
        schedule = request.form.get("schedule", "").strip()

        errors = []
        if not course_id or not lecturer_id or not semester or not academic_year:
            errors.append("Course, lecturer, semester, and academic year are all required.")
        if not capacity or not capacity.isdigit() or int(capacity) <= 0:
            errors.append("Capacity must be a positive number.")
        if course_id and lecturer_id and semester and academic_year:
            if course_model.offering_exists(int(course_id), semester, int(academic_year), int(lecturer_id)):
                errors.append("An identical offering (same course, lecturer, semester, and year) already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template(
                "admin/offering_form.html", courses=courses, lecturers=lecturers, offering=request.form
            )

        try:
            course_model.create_offering(
                int(course_id), int(lecturer_id), semester, int(academic_year), room, int(capacity), schedule
            )
            flash("Course offering created successfully.", "success")
            return redirect(url_for("admin.offerings_list"))
        except DBError:
            flash("Could not save the offering due to a database error.", "danger")

    return render_template("admin/offering_form.html", courses=courses, lecturers=lecturers, offering=None)


@admin_bp.route("/offerings/<int:offering_id>/edit", methods=["GET", "POST"])
@role_required("administrator")
def offering_edit(offering_id):
    existing = course_model.get_offering_by_id(offering_id)
    if not existing:
        flash("Offering not found.", "danger")
        return redirect(url_for("admin.offerings_list"))

    lecturers = lecturer_model.get_active_lecturers()

    if request.method == "POST":
        lecturer_id = request.form.get("lecturer_id")
        room = request.form.get("room", "").strip()
        capacity = request.form.get("capacity")
        schedule = request.form.get("schedule", "").strip()
        status = request.form.get("status", "Active")

        errors = []
        if not capacity or not capacity.isdigit() or int(capacity) <= 0:
            errors.append("Capacity must be a positive number.")
        if capacity and capacity.isdigit() and int(capacity) < existing["enrolled_count"]:
            errors.append(
                f"Capacity cannot be lower than the current number of enrolled students ({existing['enrolled_count']})."
            )

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("admin/offering_edit.html", offering=existing, lecturers=lecturers)

        try:
            course_model.update_offering(offering_id, int(lecturer_id), room, int(capacity), schedule, status)
            flash("Offering updated successfully.", "success")
            return redirect(url_for("admin.offerings_list"))
        except DBError:
            flash("Could not update the offering due to a database error.", "danger")

    return render_template("admin/offering_edit.html", offering=existing, lecturers=lecturers)


# ---------------------------------------------------------------
# Enrolment Management
# ---------------------------------------------------------------

@admin_bp.route("/enrolments")
@role_required("administrator")
def enrolments_list():
    enrolments = run_query(
        """
        SELECT e.*, s.first_name, s.last_name, c.course_code, c.course_name,
               o.semester, o.academic_year
        FROM enrolments e
        JOIN students s ON s.student_id = e.student_id
        JOIN course_offerings o ON o.offering_id = e.offering_id
        JOIN courses c ON c.course_id = o.course_id
        ORDER BY e.enrolment_date DESC
        """,
        fetch=True,
    )
    return render_template("admin/enrolments.html", enrolments=enrolments)


@admin_bp.route("/enrolments/<int:enrolment_id>/grade", methods=["GET", "POST"])
@role_required("administrator")
def enrolment_grade(enrolment_id):
    enrolment = run_query(
        """
        SELECT e.*, s.first_name, s.last_name, c.course_code, c.course_name
        FROM enrolments e
        JOIN students s ON s.student_id = e.student_id
        JOIN course_offerings o ON o.offering_id = e.offering_id
        JOIN courses c ON c.course_id = o.course_id
        WHERE e.enrolment_id = %s
        """,
        (enrolment_id,),
        fetch_one=True,
    )
    if not enrolment:
        flash("Enrolment not found.", "danger")
        return redirect(url_for("admin.enrolments_list"))

    if request.method == "POST":
        grade = request.form.get("grade", "").strip().upper()
        completion_status = request.form.get("completion_status", "Completed")
        valid_grades = {"A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"}
        if grade not in valid_grades:
            flash("Please select a valid grade.", "danger")
        else:
            try:
                record_final_grade(enrolment_id, grade, completion_status)
                flash("Grade recorded and academic record updated.", "success")
                return redirect(url_for("admin.enrolments_list"))
            except EnrolmentError as e:
                flash(str(e), "danger")
            except DBError:
                flash("Could not record the grade due to a database error.", "danger")

    return render_template("admin/enrolment_grade.html", enrolment=enrolment)


# ---------------------------------------------------------------
# Reports
# ---------------------------------------------------------------

@admin_bp.route("/reports")
@role_required("administrator")
def reports():
    return render_template("admin/reports.html")


@admin_bp.route("/reports/course-enrolment")
@role_required("administrator")
def report_course_enrolment():
    data = report_service.course_enrolment_report()
    return render_template("admin/report_course_enrolment.html", data=data)


@admin_bp.route("/reports/student-enrolment")
@role_required("administrator")
def report_student_enrolment():
    data = report_service.student_enrolment_report()
    return render_template("admin/report_student_enrolment.html", data=data)


@admin_bp.route("/reports/course-popularity")
@role_required("administrator")
def report_course_popularity():
    data = report_service.course_popularity_report()
    return render_template("admin/report_course_popularity.html", data=data)


@admin_bp.route("/reports/academic-performance")
@role_required("administrator")
def report_academic_performance():
    data = report_service.academic_performance_report()
    return render_template("admin/report_academic_performance.html", data=data)
