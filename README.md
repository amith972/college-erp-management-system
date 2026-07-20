# College ERP Management System

#### Video Demo: https://youtu.be/S2VXZ_AOFzo

#### Description:

The College ERP Management System is a web-based application developed as my final project for Harvard University's CS50x: Introduction to Computer Science. The purpose of this project is to provide a centralized platform that allows administrators, faculty members, and students to efficiently manage academic information within a college.

The application is built using Flask as the backend framework, SQLite as the database, and HTML, CSS, Bootstrap, and Jinja templates for the frontend. The system implements authentication, role-based access control, and multiple dashboards, providing different functionalities depending on the user's role.

## Features

### User Authentication
- User registration and login
- Secure password hashing
- Session management
- Logout functionality

### Role-Based Access
The system supports three different user roles:

#### Student
- View personal dashboard
- View enrolled courses
- Access course information

#### Faculty
- View faculty dashboard
- View courses assigned to them
- Manage course-related information

#### Administrator
- View administrative dashboard
- Add new courses
- Assign faculty to courses
- View overall college statistics
- Manage users and academic information

## Database

The project uses SQLite to store all application data.

Some of the main tables include:
- Users
- Courses
- Enrollments
- Attendance
- Notifications

Relationships between these tables allow students to enroll in courses while faculty members are assigned to teach them.

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- Bootstrap
- Jinja2

## Project Structure

```
project/
│
├── app.py
├── helpers.py
├── school.db
├── templates/
├── static/
├── requirements.txt
└── README.md
```

## Design Decisions

One of the main goals of this project was to create a realistic web application instead of a simple CRUD application.

I decided to implement role-based authentication so that students, faculty, and administrators each have separate dashboards and permissions. This better reflects how real ERP systems operate.

SQLite was chosen because it integrates well with Flask and is lightweight enough for a project of this scale while still allowing the use of relational database concepts learned throughout CS50.

Flask was selected because it provides a clean structure for routing, templates, sessions, and database integration, making it an ideal framework for building this application.

## Challenges

Some of the challenges encountered while developing this project included:

- Designing the relational database schema.
- Implementing secure authentication.
- Creating separate dashboards for different user roles.
- Managing relationships between users, faculty, courses, and enrollments.
- Maintaining clean routing while supporting multiple user types.

These challenges helped strengthen my understanding of Flask, SQL, authentication, and full-stack web development.

## What I Learned

Through this project I gained practical experience with:

- Flask web development
- SQL database design
- Authentication and authorization
- Session management
- Role-based access control
- CRUD operations
- HTML templating with Jinja
- Building a complete full-stack web application

This project allowed me to combine nearly every major concept taught throughout CS50 into a single practical application while giving me experience designing and developing a real-world web system.
