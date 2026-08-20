```sql
-- ---------------------------------------------------------
-- Students - Australian locations and name-based emails
-- ---------------------------------------------------------
INSERT INTO students
(user_id, first_name, last_name, date_of_birth, gender, email, phone, address, program, year_level, registration_date, status)
VALUES
((SELECT user_id FROM users WHERE username='student1'),
 'Aarav', 'Shrestha', '2003-04-12', 'Male',
 'aaravshrestha@gmail.com', '0412000001',
 'Melbourne, Victoria, Australia',
 'BSc Computer Science', 2, '2024-08-15', 'Active'),

((SELECT user_id FROM users WHERE username='student2'),
 'Priya', 'Gurung', '2002-11-03', 'Female',
 'priyagurung@gmail.com', '0412000002',
 'Sydney, New South Wales, Australia',
 'BSc Computer Science', 3, '2023-08-20', 'Active'),

((SELECT user_id FROM users WHERE username='student3'),
 'Bibek', 'Thapa', '2004-01-27', 'Male',
 'bibekthapa@gmail.com', '0412000003',
 'Brisbane, Queensland, Australia',
 'BBA', 1, '2025-08-10', 'Active'),

((SELECT user_id FROM users WHERE username='student4'),
 'Sabina', 'Karki', '2003-07-19', 'Female',
 'sabinakarki@gmail.com', '0412000004',
 'Perth, Western Australia, Australia',
 'BSc Computer Science', 2, '2024-08-15', 'Active'),

((SELECT user_id FROM users WHERE username='student5'),
 'Nischal', 'Adhikari', '2002-09-05', 'Male',
 'nischaladhikari@gmail.com', '0412000005',
 'Adelaide, South Australia, Australia',
 'BSc Information Tech.', 3, '2023-08-20', 'Active');


-- ---------------------------------------------------------
-- Lecturers
-- ---------------------------------------------------------
INSERT INTO lecturers
(first_name, last_name, email, phone, department, specialization, status)
VALUES
('John', 'Smith', 'john.smith@college.edu', '0411000001',
 'Computer Science', 'Databases & Backend Systems', 'Active'),

('Emily', 'Johnson', 'emily.johnson@college.edu', '0411000002',
 'Computer Science', 'Programming Fundamentals', 'Active'),

('Michael', 'Lee', 'michael.lee@college.edu', '0411000003',
 'Computer Science', 'Data Structures & Algorithms', 'Active'),

('Sarah', 'Davis', 'sarah.davis@college.edu', '0411000004',
 'Computer Science', 'Web Development', 'Active'),

('Rajiv', 'Malhotra', 'rajiv.malhotra@college.edu', '0411000005',
 'Business Studies', 'Business Communication', 'Active');
```
