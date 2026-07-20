CREATE TABLE users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    hash TEXT NOT NULL,
    role TEXT CHECK(role IN ('student','faculty','admin')),
    full_name TEXT NOT NULL,
    department TEXT
, usn TEXT, email TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE courses(
    course_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name TEXT NOT NULL UNIQUE,
    course_code TEXT NOT NULL UNIQUE,
    faculty_id INTEGER NOT NULL,
    FOREIGN KEY(faculty_id) REFERENCES users(id)
);
CREATE TABLE enrollments(
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    PRIMARY KEY(student_id, course_id),
    FOREIGN KEY(student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(course_id) REFERENCES courses(course_id) ON DELETE RESTRICT
);
CREATE TABLE notifications(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, is_read INTEGER DEFAULT 0,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX idx_notifications_user
ON notifications(user_id);
CREATE INDEX idx_courses_faculty
ON courses(faculty_id);
CREATE TABLE attendance(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    date DATE NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('present','absent')),
    UNIQUE(student_id, course_id, date),
    FOREIGN KEY(student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(course_id) REFERENCES courses(course_id) ON DELETE RESTRICT
);
CREATE TABLE assignments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    due_date DATE,
    FOREIGN KEY(course_id)
    REFERENCES courses(course_id)
    ON DELETE CASCADE
);
CREATE TABLE submissions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assignment_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    file_path TEXT,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, marks INTEGER,
    UNIQUE(assignment_id, student_id),
    FOREIGN KEY(assignment_id)
    REFERENCES assignments(id)
    ON DELETE CASCADE,
    FOREIGN KEY(student_id)
    REFERENCES users(id)
    ON DELETE CASCADE
);
CREATE INDEX idx_attendance_student
ON attendance(student_id);
CREATE INDEX idx_attendance_course
ON attendance(course_id);
CREATE INDEX idx_assignments_course
ON assignments(course_id);
CREATE INDEX idx_submissions_assignment
ON submissions(assignment_id);
CREATE INDEX idx_submissions_student
ON submissions(student_id);
CREATE UNIQUE INDEX idx_users_usn
ON users(usn);
CREATE UNIQUE INDEX idx_users_email
ON users(email);
