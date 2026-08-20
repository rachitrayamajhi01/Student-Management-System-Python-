# Test Cases

These tests were executed manually against a real MariaDB/MySQL instance loaded
with `schema.sql` + `seed.sql`, using `curl` to drive the running Flask app
exactly as a browser would (cookies, form posts, redirects). All results below
are real outcomes, not projected ones.

| Test ID | Description | Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| TC01 | Unauthenticated user is redirected to login | `GET /` with no session | 302 redirect to `/login` | 302 redirect to `/login` | Pass |
| TC02 | Administrator login with correct credentials | `admin@example.com` / `Admin@123` | Redirect to admin dashboard, session established | 302 redirect, dashboard loads with real stats | Pass |
| TC03 | Invalid login (wrong password) | `admin@example.com` / `WrongPass` | "Invalid email or password" message, no session created | Message shown exactly | Pass |
| TC04 | Student login with correct credentials | `student3@example.com` / `Student@123` | Redirect to student dashboard showing student's name | Dashboard shows "Welcome, Bibek!" | Pass |
| TC05 | Student blocked from admin routes | Logged-in student requests `GET /admin/dashboard` | 403 Forbidden | 403 Forbidden | Pass |
| TC06 | Administrator blocked from student-only routes | Logged-in admin requests `GET /student/dashboard` | 403 Forbidden | 403 Forbidden | Pass |
| TC07 | Course creation | Admin submits course code `CS501`, name, 3 credit hours | Course saved, appears in course list | Row inserted and confirmed via DB query | Pass |
| TC08 | Duplicate course code rejected | Admin submits `CS501` a second time | Error: "Course code CS501 already exists.", no duplicate row created | Exact error shown; DB confirms only 1 row exists | Pass |
| TC09 | Enrolment blocked by missing prerequisite | Student with no completed CS201 tries to enrol in CS301 (requires CS201) | Error naming the missing prerequisite | "Cannot enrol in CS301. Prerequisite(s) not completed: CS201." | Pass |
| TC10 | Duplicate enrolment prevented | Student already enrolled in CS201 (Fall 2026) tries to enrol again | Error: already enrolled, no duplicate row | "You are already enrolled in CS201 for this term." | Pass |
| TC11 | Successful enrolment | Student enrols in an active offering with no unmet prerequisites and open seats | Enrolment created, success message shown | "You have been enrolled successfully."; row confirmed in `enrolments` | Pass |
| TC12 | Full-course enrolment blocked | Offering capacity temporarily set to 1 with 1 student already enrolled; a second student attempts to enrol | Error naming the course as full, with seat counts | "Cannot enrol in CS302: the course is full (1/1)." | Pass |
| TC13 | Admin records a final grade | Admin submits grade `A-`, status `Completed` for an enrolment | Enrolment status updated, `academic_records` row created/updated with correct grade point | "Grade recorded and academic record updated."; DB shows grade_point = 3.70 | Pass |
| TC14 | GPA calculation is credit-weighted | Student has completed CS101 (3 cr, grade A = 4.00) and CS201 (3 cr, grade A- = 3.70) | GPA = (4.00×3 + 3.70×3) / 6 = 3.85 | Academic Records page displays GPA `3.85` | Pass |
| TC15 | Logout clears the session | Authenticated admin submits `POST /logout`, then requests `/admin/dashboard` | Session cleared; subsequent protected request redirects to login | 302 redirect to `/login` | Pass |
| TC16 | Course popularity / performance / enrolment reports render | Admin requests all four report routes | Each returns HTTP 200 with correctly aggregated data | All four routes returned 200 | Pass |
| TC17 | Role-based navigation | Admin and student see different navbar menus and dashboards | Admin sees management links; student sees course/enrolment links | Confirmed via rendered HTML | Pass |
| TC18 | SQL injection resistance | All queries use parameterized `%s` placeholders (mysql-connector-python), never string formatting of user input | No query in the codebase builds SQL via f-strings/concatenation with request data | Verified by code review of every file in `models/` | Pass |
| TC19 | Password hashing | Demo account passwords are stored using Werkzeug's `generate_password_hash` (scrypt) | No plaintext passwords in `users.password_hash` | Confirmed — all seed hashes are scrypt-format strings | Pass |
| TC20 | Fresh install works end-to-end | Run `schema.sql`, then `seed.sql`, then start the app | No SQL errors on either script; app boots and serves requests | Both scripts executed with exit code 0; app served requests successfully | Pass |

## Additional Manual Test Ideas (not yet automated)

If you want to extend this table for your submission, these are natural
next tests to add, following the same pattern:

- Lecturer creation and duplicate-email rejection
- Editing a student's profile and confirming the update persists
- Deactivating a student and confirming they can still log in but an
  administrator can see their status as "Inactive"
- Dropping an enrolled course and re-enrolling in the same term
- Exceeding the maximum credit-hour limit (`Config.MAX_CREDIT_HOURS_PER_TERM`,
  currently 18) across multiple offerings in the same term
- Reducing an offering's capacity below its current enrolled count (blocked
  by the admin offering-edit form)
