import os
from datetime import datetime, date
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session, send_from_directory
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
import re
import uuid

from helpers import apology, login_required, role_required

# Configure application
app = Flask(__name__)

# Configure Files Upload
app.config["UPLOAD_DIRECTORY"] = "uploads/"
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50MB

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".pdf",
    ".doc",
    ".docx",
    ".xlsx"
}

# Create uploads folder if it doesn't exist
os.makedirs(app.config["UPLOAD_DIRECTORY"], exist_ok=True)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///erp.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        name = request.form.get("name")
        role = request.form.get("role")
        department = request.form.get("department")
        email = request.form.get("email")
        # Ensure username was submitted
        if not username:
            return apology("must provide username", 400)
        if not name:
            return apology("must provide Full Name", 400)
        if not role:
            return apology("must provide Role", 400)
        if not department:
            return apology("must provide your department", 400)
        if role not in ["student", "faculty", "admin"]:
            return apology("invalid role", 400)
        # Ensure password was submitted
        elif not password:
            return apology("must provide password", 400)
        # Ensure the password was submitted again
        elif not request.form.get("confirmation"):
            return apology("must provide password again", 400)
        if not email:
            return apology("must provide email", 400)
        match = re.search(r"^\w+@(\w+\.)?\w+\.(com|edu|gov|net|org)$", email, re.IGNORECASE)
        if not match:
            return apology("provide valid email", 400)
        if role == "student":
            usn = request.form.get("usn")
            if not usn:
                return apology("Enter your USN", 400)
            numbers = db.execute("SELECT usn FROM users where usn=?", usn)
            if numbers:
                return apology("USN already exists!", 400)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", username
        )
        emails = db.execute("SELECT email FROM users WHERE email=?", email)
        if emails:
            return apology("Email already exists", 400)

        # Ensure username exists and password is correct
        if len(rows) > 0:
            return apology("Username already exists", 400)

        # Ensure passwords match
        if password != request.form.get("confirmation"):
            return apology("Passwords don't match", 400)
        password = generate_password_hash(password)

        # Insert username and password into database
        if role != "student":
            db.execute(
                "INSERT INTO users(username,hash, role, full_name, department, email) VALUES(?,?,?,?,?,?)", username, password, role, name, department, email
            )
        else:
            db.execute(
                "INSERT INTO users(username,hash, role, full_name, department, usn, email) VALUES(?,?,?,?,?,?,?)", username, password, role, name, department, usn, email
            )
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", username
        )
        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]
        session["role"] = rows[0]["role"]
        new_user_id = session["user_id"]
        admin_ids = db.execute("SELECT id FROM users WHERE role='admin'")
        for admin_id in admin_ids:
            db.execute(
                "INSERT INTO notifications(user_id, message) VALUES(?, ?)",
                admin_id["id"],
                f"New User registered with id: {new_user_id}"
            )

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]
        session["role"] = rows[0]["role"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/login")


@app.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        old_password = request.form.get("old_password")
        new_password1 = request.form.get("new_password1")
        new_password2 = request.form.get("new_password2")
        if not old_password:
            return apology("Enter Old Password!", 403)
        elif not new_password1:
            return apology("Enter your new password!", 403)
        elif not new_password2:
            return apology("Re-enter your new password!", 403)
        if new_password1 != new_password2:
            return apology("New Passwords don't match!", 403)
        real_old_password = db.execute(
            "SELECT hash FROM users WHERE id=?", session["user_id"])[0]["hash"]
        if not check_password_hash(real_old_password, old_password):
            return apology("Incorrect Old Password Entered!", 403)
        if check_password_hash(real_old_password, new_password1):
            return apology("New password cannot be the same as the old password!", 403)
        new_password1 = generate_password_hash(new_password1)
        db.execute("UPDATE users SET hash=? WHERE id=?", new_password1, session["user_id"])
        formatted = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        db.execute(
            "INSERT INTO notifications(user_id, message) VALUES(?, ?)",
            session["user_id"],
            f"Your account password was changed successfully on {formatted}."
        )
        flash("Password changed successfully!")
        return redirect("/")

    else:
        return render_template("change_password.html")


@app.route("/")
@login_required
def index():
    if session["role"] == "student":
        return redirect("/student/dashboard")

    elif session["role"] == "faculty":
        return redirect("/faculty/dashboard")

    elif session["role"] == "admin":
        return redirect("/admin/dashboard")
    else:
        return apology("Unauthorized Access", 403)


@app.route("/student/dashboard")
@login_required
@role_required("student")
def student_dashboard():
    id = session["user_id"]
    detail_student = db.execute(
        "SELECT full_name, department, usn, email FROM users where id=?", id)[0]
    detail_courses = db.execute(
        "SELECT course_name FROM courses WHERE course_id IN(SELECT course_id FROM enrollments WHERE student_id=?)", id)
    return render_template("student_dashboard.html", detail_student=detail_student, detail_courses=detail_courses)


@app.route("/faculty/dashboard")
@login_required
@role_required("faculty")
def faculty_dashboard():
    id = session["user_id"]
    detail_faculty = db.execute("SELECT full_name, department, email FROM users where id=?", id)[0]
    detail_courses = db.execute(
        "SELECT course_name, course_code, course_id FROM courses WHERE faculty_id=?", id)
    return render_template("faculty_dashboard.html", detail_faculty=detail_faculty, detail_courses=detail_courses)


@app.route("/admin/dashboard")
@login_required
@role_required("admin")
def admin_dashboard():
    id = session["user_id"]
    admin_detail = db.execute("SELECT full_name, department, email FROM users WHERE id=?", id)[0]
    details = db.execute(
        "SELECT COUNT(CASE WHEN role = 'student' THEN 1 END) AS students, COUNT(CASE WHEN role = 'faculty' THEN 1 END) AS faculty, COUNT(CASE WHEN role = 'admin' THEN 1 END) AS admins FROM users;")[0]
    total_users = db.execute("SELECT COUNT(*) AS total_users FROM users")[0]["total_users"]
    total_courses = db.execute("SELECT COUNT(*) AS total_courses FROM courses")[0]["total_courses"]
    course_details = db.execute(
        "SELECT full_name, course_name, course_code FROM courses JOIN users ON courses.faculty_id=users.id")
    return render_template("admin_dashboard.html", details=details, total_courses=total_courses, total_users=total_users, admin_detail=admin_detail, course_details=course_details)


@app.route("/add_course", methods=["GET", "POST"])
@login_required
@role_required("admin")
def add_course():
    if request.method == "POST":
        course = request.form.get("course")
        course_code = request.form.get("course_code")
        teacher = request.form.get("teacher")
        if not course:
            return apology("Enter course!", 400)
        if not course_code:
            return apology("Enter course code!", 400)
        if not teacher:
            return apology("Enter a faculty!", 400)
        courses = db.execute("SELECT course_name FROM courses WHERE course_name=?", course)
        course_codes = db.execute(
            "SELECT course_code FROM courses WHERE course_code=?", course_code)
        if courses:
            return apology("Course already exists!", 400)
        if course_codes:
            return apology("Course Code already taken!", 400)
        db.execute("INSERT INTO courses(course_name, course_code, faculty_id) VALUES(?,?,?)",
                   course, course_code, teacher)
        db.execute(
            "INSERT INTO notifications(user_id, message) VALUES(?, ?)",
            teacher, f"Registered as faculty to course: {course}"
        )
        return redirect("/admin/dashboard")

    else:
        faculty = db.execute("SELECT * FROM users WHERE role='faculty'")
        return render_template("add_course.html", faculty=faculty)


@app.route("/enroll_student", methods=["GET", "POST"])
@login_required
@role_required("admin")
def enroll_student():
    if request.method == "POST":
        course_id = request.form.get("course_id")
        student_usn = request.form.get("student_usn")
        if not course_id:
            return apology("Select course!", 400)
        student_id = db.execute(
            "SELECT id FROM users WHERE usn=? and role='student'", student_usn)
        if not student_id:
            return apology("Student Name not in records!", 400)
        student_id = student_id[0]["id"]
        enrollment = db.execute(
            "SELECT * FROM enrollments WHERE student_id=? AND course_id=?", student_id, course_id)
        if enrollment:
            return apology("Student has already enrolled in course!", 400)
        db.execute("INSERT INTO enrollments VALUES(?,?)", student_id, course_id)
        course_name = db.execute("SELECT course_name FROM courses WHERE course_id=?", course_id)[
            0]["course_name"]
        db.execute(
            "INSERT INTO notifications(user_id, message) VALUES(?, ?)",
            student_id, f"Enrolled as student to course: {course_name}"
        )
        return redirect("/admin/dashboard")

    else:
        courses = db.execute("SELECT * FROM courses")
        students = db.execute("SELECT id, full_name, usn FROM users WHERE role='student'")
        return render_template("enroll_student.html", courses=courses, students=students)


@app.route("/mark_attendance/<int:course_id>", methods=["GET", "POST"])
@login_required
@role_required("faculty")
def mark_attendance(course_id):
    if request.method == "POST":
        faculty_id = session["user_id"]
        id = db.execute("SELECT faculty_id FROM courses WHERE course_id=?",
                        course_id)[0]["faculty_id"]
        if faculty_id != id:
            return apology("Can't access this attendance list!", 400)
        date = request.form.get("date")
        if not date:
            return apology("Enter a date!", 400)
        dates = db.execute(
            "SELECT date FROM attendance WHERE date=? and course_id=?", date, course_id)
        if dates:
            return apology("Attendance already marked for given date!", 400)
        students = db.execute(
            "SELECT id, full_name, usn FROM users WHERE id IN (SELECT student_id FROM enrollments WHERE course_id = ?)", course_id)
        for student in students:
            field_name = f"status_{student['id']}"
            status = request.form.get(field_name)
            if not status:
                return apology(f"USN {student['id']} attendance hasn't been marked!", 400)
            db.execute("INSERT INTO attendance(student_id, course_id, date, status) VALUES(?,?,?,?)",
                       student['id'], course_id, date, status)
        return redirect("/faculty/dashboard")

    else:
        students = db.execute(
            "SELECT id, full_name, usn FROM users WHERE id IN (SELECT student_id FROM enrollments WHERE course_id = ?)", course_id)
        course_name = db.execute("SELECT course_name FROM courses WHERE course_id=?", course_id)[
            0]["course_name"]
        course_code = db.execute("SELECT course_code FROM courses WHERE course_id=?", course_id)[
            0]["course_code"]
        return render_template("mark_attendance.html", course_id=course_id, students=students, course_name=course_name, course_code=course_code)


@app.route("/view_attendance")
@login_required
@role_required("student")
def view_attendance():
    student_id = session["user_id"]
    courses = db.execute(
        "SELECT course_name,course_code, course_id FROM courses WHERE course_id IN(SELECT course_id FROM enrollments WHERE student_id=?)", student_id)
    total_classes = db.execute(
        "SELECT course_id, COUNT(status) as total FROM attendance WHERE student_id=? GROUP BY course_id", student_id)
    present_classes = db.execute(
        "SELECT course_id, COUNT(status) as total FROM attendance WHERE student_id=? and status='present' GROUP BY course_id", student_id)
    attendance_percentages = {}
    for t_classes in total_classes:
        for p_classes in present_classes:
            if t_classes["course_id"] == p_classes["course_id"]:
                attendance_percentages[t_classes["course_id"]] = int(
                    (p_classes["total"]/t_classes["total"])*100)
    return render_template("attendance.html", courses=courses, attendance_percentages=attendance_percentages)


@app.route("/view_attendance/<int:course_id>")
@login_required
@role_required("student")
def attendance(course_id):
    student_id = session["user_id"]
    id = db.execute("SELECT * FROM enrollments WHERE course_id=? AND student_id=?",
                    course_id, student_id)
    if not id:
        return apology("Not a valid Course ID!", 400)
    subject = db.execute(
        "SELECT course_name, course_code FROM courses WHERE course_id=?", course_id)[0]
    attendance = db.execute(
        "SELECT date, status FROM attendance WHERE course_id=? AND student_id=? ORDER BY date DESC", course_id, student_id)
    total_classes = db.execute(
        "SELECT COUNT(status) as total FROM attendance WHERE student_id=? and course_id=?", student_id, course_id)[0]["total"]
    present_classes = db.execute(
        "SELECT COUNT(status) as total FROM attendance WHERE student_id=? and status='present' and course_id=?", student_id, course_id)[0]["total"]
    if total_classes == 0:
        return apology("No classes been conducted yet!", 400)
    attendance_percentage = (present_classes/total_classes)*100
    return render_template("view_attendance.html", subject=subject, attendance=attendance, attendance_percentage=attendance_percentage)


@app.route("/create_assignment/<int:course_id>", methods=["GET", "POST"])
@login_required
@role_required("faculty")
def create_assignment(course_id):
    if request.method == "POST":
        faculty_id = session["user_id"]
        course_ids = db.execute(
            "SELECT course_id FROM courses WHERE faculty_id=? and course_id=?", faculty_id, course_id)
        if not course_ids:
            return apology("Course not taught by you!", 400)
        title = request.form.get("title")
        description = request.form.get("description")
        due_date = request.form.get("due_date")
        if not title:
            return apology("You haven't entered the title!", 400)
        if not due_date:
            return apology("You haven't entered the due_date!", 400)
        db.execute("INSERT INTO assignments(course_id, title, description, due_date) VALUES(?,?,?,?)",
                   course_id, title, description, due_date)
        students = db.execute(
            "SELECT student_id FROM enrollments WHERE course_id=?",
            course_id
        )
        course_name = db.execute("SELECT course_name FROM courses WHERE course_id=?", course_id)[0]["course_name"]
        for student in students:
            db.execute(
                "INSERT INTO notifications(user_id, message) VALUES(?, ?)",
                student["student_id"],
                f"New assignment '{title}' has been posted for {course_name}."
            )
        return redirect("/faculty/dashboard")

    else:
        course_code = db.execute("SELECT course_code FROM courses WHERE course_id=?", course_id)[
            0]["course_code"]
        course_name = db.execute("SELECT course_name FROM courses WHERE course_id=?", course_id)[
            0]["course_name"]
        return render_template("create_assignment.html", course_id=course_id, course_code=course_code, course_name=course_name)


@app.route("/assignments")
@login_required
@role_required("student")
def assignments():
    student_id = session["user_id"]
    assignments = db.execute("SELECT assignments.*, courses.course_name, submissions.id AS submission_id FROM assignments JOIN courses ON assignments.course_id = courses.course_id LEFT JOIN submissions ON assignments.id = submissions.assignment_id AND submissions.student_id = ? WHERE assignments.course_id IN ( SELECT course_id FROM enrollments WHERE student_id = ?)", student_id, student_id)
    return render_template("assignments.html", student_id=student_id, assignments=assignments)


@app.route("/submit/<int:assignment_id>", methods=["GET", "POST"])
@login_required
@role_required("student")
def submit(assignment_id):
    if request.method == "POST":
        student_id = session["user_id"]
        student_usn = db.execute("SELECT usn FROM users WHERE id=?", student_id)[0]["usn"]
        course_id = db.execute("SELECT course_id FROM assignments WHERE id=?",
                               assignment_id)[0]["course_id"]
        faculty_id = db.execute("SELECT faculty_id FROM courses WHERE course_id=?", course_id)[
            0]["faculty_id"]
        if "file" not in request.files:
            return apology("No File Uploaded")
        due_date = db.execute(
            "SELECT due_date FROM assignments WHERE id=? AND course_id=?", assignment_id, course_id)[0]["due_date"]
        due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
        if due_date < date.today():
            return apology("Due Date for Assignment has passed!", 400)
        file = request.files["file"]
        enrollments = db.execute(
            "SELECT * FROM enrollments WHERE student_id=? AND course_id=?", student_id, course_id)
        if not enrollments:
            return apology("You aren't enrolled in this course!", 400)
        # Check if filename is empty
        if file.filename == "":
            return apology("No selected file", 400)
        # Get file extension
        extension = os.path.splitext(file.filename)[1].lower()

        # Validate extension
        if extension not in ALLOWED_EXTENSIONS:
            return apology("File type not allowed", 400)

        try:
            # Generate unique filename
            unique_filename = f"{uuid.uuid4()}{extension}"

            # Secure filename
            filename = secure_filename(unique_filename)

            # Save file
            file.save(
                os.path.join(
                    app.config["UPLOAD_DIRECTORY"],
                    filename
                )
            )
            file_path = os.path.join("uploads", filename)
            submitted = db.execute(
                "SELECT * FROM submissions WHERE assignment_id=? AND student_id=?", assignment_id, student_id)
            assignment_title = db.execute(
                "SELECT title FROM assignments WHERE id=?", assignment_id)[0]["title"]
            formatted = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if submitted:
                db.execute(
                    "UPDATE submissions SET file_path = ?, submitted_at = CURRENT_TIMESTAMP WHERE assignment_id = ? AND student_id = ?", file_path, assignment_id, student_id)
                db.execute(
                    "INSERT INTO notifications(user_id, message) VALUES(?, ?)",
                    faculty_id, f"USN {student_usn} has resubmitted the assignment '{assignment_title}' on {formatted}."
                )

            else:
                db.execute("INSERT INTO submissions(assignment_id, student_id, file_path, submitted_at) VALUES(?,?,?,CURRENT_TIMESTAMP)",
                           assignment_id, student_id, file_path)
                db.execute(
                    "INSERT INTO notifications(user_id, message) VALUES(?, ?)",
                    faculty_id, f"USN {student_usn} has submitted the assignment '{assignment_title}' on {formatted}."
                )

        except RequestEntityTooLarge:
            return apology("File is larger than 50MB", 400)

        return redirect("/assignments")

    else:
        student_id = session["user_id"]
        course_id = db.execute("SELECT course_id FROM assignments WHERE id=?",
                               assignment_id)[0]["course_id"]
        due_date = db.execute(
            "SELECT due_date FROM assignments WHERE id=? AND course_id=?", assignment_id, course_id)[0]["due_date"]
        due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
        if due_date < date.today():
            return apology("Due Date for Assignment has passed!", 400)
        details = db.execute(
            "SELECT assignments.id AS assignment_id, title, description, due_date, assignments.course_id, course_code, course_name FROM assignments JOIN courses ON courses.course_id=assignments.course_id WHERE assignments.id=?", assignment_id)[0]
        return render_template("submit.html", details=details)


@app.route("/submissions")
@login_required
@role_required("faculty")
def submissions():
    faculty_id = session["user_id"]
    detail_faculty=db.execute("SELECT * FROM users WHERE id=?",faculty_id)
    courses = db.execute("SELECT * FROM courses WHERE faculty_id=?", faculty_id)
    return render_template("submissions.html", courses=courses, detail_faculty=detail_faculty)


@app.route("/manage_assignments/<int:course_id>")
@login_required
@role_required("faculty")
def manage_assignments(course_id):
    faculty_id = session["user_id"]
    course = db.execute(
        "SELECT * FROM courses WHERE course_id=? AND faculty_id=?", course_id, faculty_id)
    if not course:
        return apology("You don't have access to grade this course!", 400)
    assignments = db.execute("SELECT * FROM assignments WHERE course_id=?", course_id)
    if not assignments:
        return apology("No assignments have been assigned to students for this course!", 400)
    return render_template("manage_assignments.html", assignments=assignments)


@app.route("/view_submissions/<int:assignment_id>")
@login_required
@role_required("faculty")
def view_submissions(assignment_id):
    submissions = db.execute(
        "SELECT submissions.*, users.full_name, users.usn FROM submissions JOIN users ON submissions.student_id=users.id WHERE assignment_id=?", assignment_id)
    if not submissions:
        return apology("Assignment dosen't exist!", 400)
    assignment = db.execute("SELECT * FROM assignments WHERE id=?", assignment_id)[0]
    return render_template("view_submissions.html", submissions=submissions, assignment=assignment)


@app.route("/download/<int:submission_id>")
@login_required
@role_required("faculty")
def downloads(submission_id):
    file_path = db.execute("SELECT file_path FROM submissions WHERE id=?",
                           submission_id)[0]["file_path"]
    filename = os.path.basename(file_path)
    return send_from_directory(
        app.config["UPLOAD_DIRECTORY"],
        filename
    )


@app.route("/add_marks/<int:submission_id>", methods=["GET", "POST"])
@login_required
@role_required("faculty")
def add_marks(submission_id):
    if request.method == "POST":
        marks = request.form.get("marks")
        if not marks:
            return apology("Enter the Marks!", 400)
        try:
            marks = int(marks)
        except:
            return apology("Marks must be a number!", 400)
        if marks > 100 or marks < 0:
            return apology("Marks should be between 0 and 100!", 400)
        student_id = db.execute("SELECT student_id FROM submissions WHERE id=?", submission_id)[
            0]["student_id"]
        assignment_title = db.execute(
            "SELECT title FROM assignments WHERE assignments.id=(SELECT assignment_id FROM submissions WHERE submissions.id=?)", submission_id)[0]["title"]
        formatted = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        db.execute("UPDATE submissions SET marks=? WHERE id=?", marks, submission_id)
        db.execute(
            "INSERT INTO notifications(user_id, message) VALUES(?, ?)",
            student_id, f"Marks have been updated for assignment '{assignment_title}' on {formatted}."
        )
        assignment_id = db.execute("SELECT assignment_id FROM submissions WHERE id=?", submission_id)[
            0]["assignment_id"]
        return redirect(f"/view_submissions/{assignment_id}")
    else:
        student_details = db.execute(
            "SELECT full_name, usn FROM users WHERE id=(SELECT student_id FROM submissions WHERE id=?)", submission_id)[0]
        assignment_details = db.execute(
            "SELECT title FROM assignments WHERE assignments.id=(SELECT assignment_id FROM submissions WHERE submissions.id=?)", submission_id)[0]
        return render_template("add_marks.html", student_details=student_details, assignment_details=assignment_details, submission_id=submission_id)


@app.route("/view_marks")
@login_required
@role_required("student")
def view_marks():
    student_id = session["user_id"]
    graded = db.execute("SELECT * FROM submissions JOIN assignments ON assignments.id=submissions.assignment_id JOIN courses ON courses.course_id= assignments.course_id WHERE student_id=? AND marks IS NOT NULL", student_id)
    not_graded = db.execute(
        "SELECT * FROM submissions JOIN assignments ON assignments.id=submissions.assignment_id JOIN courses ON courses.course_id= assignments.course_id WHERE student_id=? AND marks IS NULL", student_id)
    return render_template("view_marks.html", graded=graded, not_graded=not_graded)


@app.context_processor
def inject_notifications():

    if "user_id" in session:

        notification_count = db.execute(
            "SELECT COUNT(*) AS count FROM notifications WHERE user_id=? AND is_read=0",
            session["user_id"]
        )[0]["count"]

    else:
        notification_count = 0

    return dict(notification_count=notification_count)


@app.route("/notifications")
@login_required
def notifications():
    user_id = session["user_id"]
    unread = db.execute(
        "SELECT * FROM notifications WHERE user_id=? AND is_read=0 ORDER BY created_at DESC", user_id)
    read = db.execute(
        "SELECT * FROM notifications WHERE user_id=? AND is_read=1 ORDER BY created_at DESC", user_id)
    db.execute("UPDATE notifications SET is_read=1 WHERE user_id=?", user_id)
    return render_template("notifications.html", read=read, unread=unread)
