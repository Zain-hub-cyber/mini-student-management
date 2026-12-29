
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "student-management-secret-key"

DATABASE = "students.db"


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number TEXT NOT NULL UNIQUE,
            department TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def index():
    conn = get_db_connection()
    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("index.html", students=students)


# Add student
@app.route("/add", methods=["POST"])
def add_student():
    name = request.form.get("name", "").strip()
    roll_number = request.form.get("roll_number", "").strip()
    department = request.form.get("department", "").strip()

    if not name or not roll_number or not department:
        flash("Please fill in all fields.")
        return redirect(url_for("index"))

    conn = get_db_connection()

    try:
        conn.execute(
            "INSERT INTO students (name, roll_number, department) VALUES (?, ?, ?)",
            (name, roll_number, department)
        )
        conn.commit()
        flash("Student added successfully!")

    except sqlite3.IntegrityError:
        flash("This roll number already exists!")

    finally:
        conn.close()

    return redirect(url_for("index"))


# Delete student
@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db_connection()
    

    conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    flash("Student deleted successfully!")

    return redirect(url_for("index"))


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
