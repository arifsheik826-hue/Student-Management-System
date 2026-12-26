# Student Management System (ERP)

A role-based Student Management System built with **Django**, **Tailwind CSS**, and **MySQL**. It supports student and course management, a monthly attendance register, multi-exam marks tracking, and role-based access control (RBAC) for Admins, Faculty, and Students.

## Features

- **Dashboard & Analytics**: Overview of total students, active students, departments, and recent enrollments with department-wise charts.
- **Student & Course Management (CRUD)**: Add, view, update, and delete students (with profile photos, search, department/semester filters, and pagination) and courses.
- **Monthly Attendance Register**: Grid-based bulk attendance marking (`Present` / `Absent`) per department, course, and month with automatic totals and attendance percentages.
- **Marks Module (4 Exams per Course)**: Track scores across **Lab Internal**, **Mid Term 1**, **Lab External**, and **Mid Term 2** with per-course totals and grand totals.
- **Student Profile**: Individual student view displaying personal details, overall and per-course attendance, and a semester marks card.
- **Role-Based Access Control (RBAC)**:
  - **Admin**: Full access to all modules (create, edit, delete students, courses, attendance, and marks).
  - **Faculty**: Can view students/courses, manage the attendance register, and add/edit marks (cannot delete records or create/delete courses).
  - **Student**: Read-only access restricted to their own profile, attendance summary, and marks card.

## Tech Stack

- **Backend**: Python, Django
- **Database**: MySQL
- **Frontend**: HTML, Tailwind CSS, Lucide Icons
- **Version Control**: Git & GitHub

## Local Setup

1. **Clone the repository**
   ```bash
   git clone [https://github.com/arifsheik826-hue/Student-Management-System.git](https://github.com/arifsheik826-hue/Student-Management-System.git)
   cd Student-Management-System