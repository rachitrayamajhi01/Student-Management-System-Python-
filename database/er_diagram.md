# Entity-Relationship Diagram

## Mermaid ER Diagram

Paste this into any Mermaid renderer (e.g. mermaid.live), or recreate it in
MySQL Workbench using **Database > Reverse Engineer** against `schema.sql`.

```mermaid
erDiagram
    USERS ||--o| STUDENTS : "has profile"
    STUDENTS ||--o{ ENROLMENTS : "makes"
    STUDENTS ||--o{ ACADEMIC_RECORDS : "owns"
    COURSES ||--o{ COURSE_OFFERINGS : "is offered as"
    COURSES ||--o{ COURSE_PREREQUISITES : "requires"
    COURSES ||--o{ COURSE_PREREQUISITES : "is prerequisite for"
    LECTURERS ||--o{ COURSE_OFFERINGS : "teaches"
    COURSE_OFFERINGS ||--o{ ENROLMENTS : "receives"
    COURSE_OFFERINGS ||--o{ ACADEMIC_RECORDS : "produces"

    USERS {
        int user_id PK
        varchar username
        varchar email
        varchar password_hash
        enum role
        timestamp created_at
    }

    STUDENTS {
        int student_id PK
        int user_id FK
        varchar first_name
        varchar last_name
        date date_of_birth
        enum gender
        varchar email
        varchar phone
        varchar address
        varchar program
        tinyint year_level
        date registration_date
        enum status
    }

    LECTURERS {
        int lecturer_id PK
        varchar first_name
        varchar last_name
        varchar email
        varchar phone
        varchar department
        varchar specialization
        enum status
    }

    COURSES {
        int course_id PK
        varchar course_code
        varchar course_name
        text description
        tinyint credit_hours
        varchar department
        enum status
    }

    COURSE_PREREQUISITES {
        int prerequisite_id PK
        int course_id FK
        int prerequisite_course_id FK
    }

    COURSE_OFFERINGS {
        int offering_id PK
        int course_id FK
        int lecturer_id FK
        enum semester
        year academic_year
        varchar room
        int capacity
        varchar schedule
        enum status
    }

    ENROLMENTS {
        int enrolment_id PK
        int student_id FK
        int offering_id FK
        date enrolment_date
        enum status
        varchar grade
    }

    ACADEMIC_RECORDS {
        int record_id PK
        int student_id FK
        int offering_id FK
        varchar grade
        decimal grade_point
        enum completion_status
        date completed_at
    }
```

## Relationships in Plain Language

| Relationship | Cardinality | Explanation |
|---|---|---|
| User → Student | 1 : 0..1 | Each login account may have one student profile (administrators don't have one). |
| Student → Enrolments | 1 : N | One student can enrol in many course offerings over time. |
| Course → Course Offerings | 1 : N | One course can be taught in many semesters/years, possibly by different lecturers. |
| Lecturer → Course Offerings | 1 : N | One lecturer can teach many course offerings, but not at the same time slot. |
| Course → Course Prerequisites | 1 : N (self-referencing) | One course can require multiple other courses to be completed first. |
| Course Offering → Enrolments | 1 : N | One course offering can have many enrolled students, up to its capacity. |
| Student → Academic Records | 1 : N | One student accumulates one academic record per completed offering. |

## Normalization Notes

The schema is normalized to **Third Normal Form (3NF)**:

- **1NF**: Every column holds a single atomic value (e.g. `first_name`/`last_name` are
  separate columns rather than one combined "name" field; no repeating groups).
- **2NF**: Every non-key attribute depends on the *whole* primary key. Junction tables
  (`course_prerequisites`, `enrolments`) exist specifically so that composite
  relationships aren't collapsed into a single table with partial dependencies.
- **3NF**: No transitive dependencies. For example, `course_offerings` doesn't
  store `lecturer_name` (that would depend on `lecturer_id`, not on `offering_id`
  directly) — it stores a foreign key and the name is looked up via `lecturers`.

`academic_records` is deliberately kept separate from `enrolments` even though
they overlap: `enrolments` tracks the *current* state of registration (including
in-progress courses), while `academic_records` is the finalized, permanent
transcript entry created once an enrolment reaches `Completed`. This avoids
overloading a single row with both "in-progress" and "historical" semantics.
