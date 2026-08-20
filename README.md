# Student Course Registration System

A full-stack academic project for managing students, lecturers, courses,
course offerings, and enrolments at an educational institution — built with
Python (Flask), MySQL, and Bootstrap 5.

This system has been built and **smoke-tested end-to-end** against a real
MySQL/MariaDB instance: schema creation, seed data loading, login for both
roles, prerequisite enforcement, duplicate-enrolment prevention, course
capacity limits, grade entry, GPA calculation, and all four admin reports
were all verified to work correctly (see `tests/test_cases.md`).

## Objectives

- Give an administrator full control over students, lecturers, courses,
  prerequisites, offerings, and enrolments.
- Let students browse available courses, enrol (subject to prerequisite and
  capacity rules), track their current and past enrolments, and view their
  academic record and GPA.
- Demonstrate a properly normalized relational database design, secure
  authentication, and role-based authorization in a codebase that stays
  readable for a university project.

## Features

**Administrator**
- Student, lecturer, and course management (add/edit/search/activate/deactivate/delete)
- Prerequisite management per course
- Course offering creation and editing, tied to a lecturer, semester, and year
- Enrolment oversight and final grade entry (auto-creates the permanent academic record)
- Four reports: Course Enrolment, Student Enrolment, Course Popularity, Academic Performance

**Student**
- Personal dashboard with current courses, completed courses, credits, and GPA
- Browse available course offerings, with prerequisite status shown inline
- Enrol / drop courses, with every business rule enforced server-side
- Enrolment history across all terms and statuses
- Academic records page with GPA (credit-weighted average)

**Security**
- Passwords hashed with Werkzeug (scrypt) — never stored in plain text
- Session-based authentication with role-based route protection
- Every SQL query is parameterized (no string concatenation of user input)
- Friendly error messages; raw database errors are never shown to users
- Secrets (DB credentials, Flask secret key) loaded from a `.env` file, never hard-coded

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask |
| Database | MySQL 8+ (also tested against MariaDB 10.11) |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5 |
| Auth | Werkzeug password hashing, Flask sessions |
| Config | python-dotenv |

## Database Architecture

Eight tables, normalized to 3NF: `users`, `students`, `lecturers`, `courses`,
`course_prerequisites`, `course_offerings`, `enrolments`, `academic_records`.

See [`database/er_diagram.md`](database/er_diagram.md) for the full ER diagram
(Mermaid format — paste into [mermaid.live](https://mermaid.live) or
reverse-engineer directly in MySQL Workbench), relationship cardinalities,
and normalization notes.

## Project Structure

```
student-course-registration/
│
├── app.py                     # Flask application entry point
├── config.py                  # Configuration loaded from .env
├── requirements.txt
├── .env.example                # Copy to .env and fill in your values
├── .gitignore
├── README.md
│
├── database/
│   ├── schema.sql              # Full DDL — creates the database and all tables
│   ├── seed.sql                # Realistic sample data (run after schema.sql)
│   └── er_diagram.md           # ER diagram + relationship documentation
│
├── routes/
│   ├── auth.py                 # Login / logout
│   ├── admin.py                # All administrator routes
│   ├── student.py              # All student routes
│   └── decorators.py           # @login_required / @role_required
│
├── models/
│   ├── db.py                   # Central DB connection + query helper
│   ├── user.py
│   ├── student.py
│   ├── lecturer.py
│   ├── course.py                # Courses, prerequisites, offerings
│   └── enrolment.py             # Enrolments, academic records, GPA
│
├── services/
│   ├── auth_service.py          # Password hashing / verification
│   ├── enrolment_service.py     # All enrolment business rules
│   └── report_service.py        # Aggregation queries for reports
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── errors/                  # 403 / 404 / 500 pages
│   ├── admin/                   # All administrator pages
│   └── student/                 # All student pages
│
├── static/
│   ├── css/style.css
│   └── js/app.js
│
└── tests/
    └── test_cases.md            # Test case table with real, executed results
```

## Installation & Setup

### 1. Install Python

Install Python 3.10+ from [python.org](https://www.python.org/downloads/).
Verify with:
```bash
python3 --version
```

### 2. Install MySQL

Install MySQL Community Server 8+ from
[dev.mysql.com](https://dev.mysql.com/downloads/mysql/), or use MariaDB as
a drop-in alternative. Make sure the server is running and you know your
root (or a dedicated) username and password.

### 3. Create the database

From a terminal, using the MySQL client:
```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/seed.sql
```

This creates the `student_course_registration` database, all tables, and
loads realistic demo data (5 students, 5 lecturers, 10 courses, 7
prerequisite links, 8 course offerings across two terms, 12 enrolments, and
5 completed academic records).

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set your real MySQL credentials:
```
FLASK_SECRET_KEY=replace-with-a-long-random-string
FLASK_DEBUG=True

DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password_here
DB_NAME=student_course_registration
```

Never commit your real `.env` file — it's already in `.gitignore`.

### 5. Install dependencies

It's recommended to use a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

The app will start at **http://127.0.0.1:5000**.

### 7. Log in

Open http://127.0.0.1:5000 in your browser.

**Demo accounts (development only — change these before any real use):**

| Role | Email | Password |
|---|---|---|
| Administrator | `admin@example.com` | `Admin@123` |
| Student | `student1@example.com` | `Student@123` |
| Student | `student2@example.com` | `Student@123` |
| Student | `student3@example.com` | `Student@123` |
| Student | `student4@example.com` | `Student@123` |
| Student | `student5@example.com` | `Student@123` |

Log in as `admin@example.com` to explore student/course/lecturer/offering
management and reports. Log in as any `studentN@example.com` account to
browse courses, enrol, and view academic records — student1 and student2
already have completed course history seeded, so their Academic Records
page will show a real GPA immediately.

## User Roles

- **Administrator** — full management access: students, lecturers, courses,
  prerequisites, offerings, enrolment oversight, grade entry, and reports.
  Cannot access student-only routes (blocked with 403).
- **Student** — self-service access: profile, course browsing, enrolment,
  enrolment history, and academic records. Cannot access administrator
  routes (blocked with 403).

## Business Rules Enforced (server-side, not just in the UI)

Before any enrolment is created, the system checks, in order:
1. The course offering exists and is `Active`.
2. The underlying course is `Active`.
3. The student isn't already enrolled (or completed) in that offering.
4. The offering isn't full (`enrolled_count < capacity`).
5. Every prerequisite course has been `Completed` by the student.
6. The enrolment wouldn't push the student over the per-term credit-hour
   limit (`Config.MAX_CREDIT_HOURS_PER_TERM`, default 18).

All of this lives in `services/enrolment_service.py`, independent of any
particular route, so the rules can't be bypassed by hitting a different URL.

## Grading Scale

| Grade | Grade Point |
|---|---|
| A | 4.00 |
| A- | 3.70 |
| B+ | 3.30 |
| B | 3.00 |
| B- | 2.70 |
| C+ | 2.30 |
| C | 2.00 |
| C- | 1.70 |
| D | 1.00 |
| F | 0.00 |

GPA is the credit-hour-weighted average of grade points across all
`Completed` academic records: `sum(grade_point × credit_hours) / sum(credit_hours)`.

## Testing

See [`tests/test_cases.md`](tests/test_cases.md) for the full test case
table. These are not hypothetical — every test listed was actually executed
against a running instance of this app and a real MySQL database during
development, including prerequisite blocking, duplicate-enrolment
prevention, full-course rejection, grade entry, and GPA calculation.

## Future Improvements

- Self-service student registration (currently administrators create student accounts)
- Email notifications for enrolment confirmations and grade postings
- CSV export for reports
- An enrolment period / add-drop deadline window
- Waitlists for full courses
- Pagination for large student/course lists
- Unit tests using `pytest` and a disposable test database (this project
  validated behavior via live manual/integration testing instead)

## Development Rules Followed

- Fully normalized (3NF) schema; no unnecessary tables
- Every password hashed (Werkzeug/scrypt); never stored in plain text
- Every SQL query parameterized; no string concatenation of user input
- Backend and frontend code kept in separate, purpose-specific modules
- Every business rule (prerequisites, capacity, duplicates, credit limits)
  enforced server-side, independent of frontend validation
- Real database errors are caught and translated into friendly messages
