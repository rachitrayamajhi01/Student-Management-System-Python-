```sql
-- ---------------------------------------------------------
-- Enrolments
-- ---------------------------------------------------------

INSERT INTO enrolments
(student_id, offering_id, enrolment_date, status, grade)
VALUES

-- Current term (Fall 2026)

((SELECT student_id FROM students WHERE email='aaravshrestha@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='CS201')
  AND semester='Fall' AND academic_year=2026),
 '2026-07-01', 'Enrolled', NULL),

((SELECT student_id FROM students WHERE email='aaravshrestha@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='BUS101')
  AND semester='Fall' AND academic_year=2026),
 '2026-07-01', 'Enrolled', NULL),

((SELECT student_id FROM students WHERE email='priyagurung@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='CS301')
  AND semester='Fall' AND academic_year=2026),
 '2026-07-02', 'Enrolled', NULL),

((SELECT student_id FROM students WHERE email='bibekthapa@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='CS101')
  AND semester='Fall' AND academic_year=2026),
 '2026-07-03', 'Enrolled', NULL),

((SELECT student_id FROM students WHERE email='sabinakarki@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='CS201')
  AND semester='Fall' AND academic_year=2026),
 '2026-07-03', 'Enrolled', NULL),

((SELECT student_id FROM students WHERE email='nischaladhikari@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='CS302')
  AND semester='Fall' AND academic_year=2026),
 '2026-07-04', 'Enrolled', NULL),

-- Dropped enrolment
((SELECT student_id FROM students WHERE email='priyagurung@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='BUS101')
  AND semester='Fall' AND academic_year=2026),
 '2026-07-02', 'Dropped', NULL),

-- Past term (Spring 2025)

((SELECT student_id FROM students WHERE email='aaravshrestha@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='CS101')
  AND semester='Spring' AND academic_year=2025),
 '2025-01-10', 'Completed', 'A'),

((SELECT student_id FROM students WHERE email='priyagurung@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='CS101')
  AND semester='Spring' AND academic_year=2025),
 '2025-01-10', 'Completed', 'A-'),

((SELECT student_id FROM students WHERE email='priyagurung@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='CS201')
  AND semester='Spring' AND academic_year=2025),
 '2025-01-10', 'Completed', 'B+'),

((SELECT student_id FROM students WHERE email='sabinakarki@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='CS101')
  AND semester='Spring' AND academic_year=2025),
 '2025-01-10', 'Completed', 'B'),

((SELECT student_id FROM students WHERE email='nischaladhikari@gmail.com'),
 (SELECT offering_id FROM course_offerings
  WHERE course_id=(SELECT course_id FROM courses WHERE course_code='MATH101')
  AND semester='Spring' AND academic_year=2025),
 '2025-01-10', 'Completed', 'A');

