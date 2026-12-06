import sqlite3
import pandas as pd
import streamlit as st

# -----------------------------
# DATABASE CONNECTION
# -----------------------------
DB_NAME = "students.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


# -----------------------------
# CREATE DATABASE TABLE
# -----------------------------
def create_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                course TEXT NOT NULL
            )
        """)


# -----------------------------
# CRUD OPERATIONS
# -----------------------------
def add_student(name, email, course):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO students (name, email, course) VALUES (?, ?, ?)",
            (name, email, course),
        )


def get_students():
    with get_connection() as conn:
        cursor = conn.execute("SELECT id, name, email, course FROM students")
        return cursor.fetchall()


def update_student(student_id, name, email, course):
    with get_connection() as conn:
        conn.execute(
            "UPDATE students SET name = ?, email = ?, course = ? WHERE id = ?",
            (name, email, course, student_id),
        )


def delete_student(student_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))


# -----------------------------
# STREAMLIT UI
# -----------------------------
st.set_page_config(page_title="Student Management System", layout="centered")
create_table()

st.title("🎓 Student Management System")
st.write("A simple CRUD application built with Python, Streamlit, and SQLite.")

menu = [
    "Create (Add Student)",
    "Read (View Students)",
    "Update (Edit Student)",
    "Delete (Remove Student)",
]
choice = st.sidebar.selectbox("Select Operation", menu)

# --- CREATE ---
if choice == "Create (Add Student)":
    st.subheader("Add a New Student")
    with st.form("add_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        course = st.selectbox(
            "Course",
            [
                "Computer Engineering",
                "Software Engineering",
                "AI & Machine Learning",
                "Data Science",
            ],
        )
        submitted = st.form_submit_button("Add Student")

        if submitted:
            if name.strip() and email.strip():
                add_student(name.strip(), email.strip(), course)
                st.success(f"Added *{name}* to the database!")
            else:
                st.warning("Please fill in both Name and Email.")

# --- READ ---
elif choice == "Read (View Students)":
    st.subheader("All Student Records")
    records = get_students()
    if records:
        df = pd.DataFrame(records, columns=["ID", "Name", "Email", "Course"])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No student records found. Add a student from the sidebar!")

# --- UPDATE ---
elif choice == "Update (Edit Student)":
    st.subheader("Edit Existing Student")
    records = get_students()
    if records:
        student_dict = {f"{row[0]} - {row[1]}": row for row in records}
        selected_label = st.selectbox(
            "Select Student to Edit", list(student_dict.keys())
        )
        selected_student = student_dict[selected_label]

        courses = [
            "Computer Engineering",
            "Software Engineering",
            "AI & Machine Learning",
            "Data Science",
        ]
        current_course_index = (
            courses.index(selected_student[3])
            if selected_student[3] in courses
            else 0
        )

        with st.form("update_form"):
            new_name = st.text_input("Full Name", value=selected_student[1])
            new_email = st.text_input("Email Address", value=selected_student[2])
            new_course = st.selectbox(
                "Course", courses, index=current_course_index
            )
            updated = st.form_submit_button("Update Student")

            if updated:
                if new_name.strip() and new_email.strip():
                    update_student(
                        selected_student[0],
                        new_name.strip(),
                        new_email.strip(),
                        new_course,
                    )
                    st.success(f"Updated record for *{new_name}*!")
                    st.rerun()
                else:
                    st.warning("Name and Email cannot be empty.")
    else:
        st.info("No student records available to update.")

# --- DELETE ---
elif choice == "Delete (Remove Student)":
    st.subheader("Remove a Student Record")
    records = get_students()
    if records:
        student_dict = {
            f"{row[0]} - {row[1]} ({row[3]})": row[0] for row in records
        }
        selected_label = st.selectbox(
            "Select Student to Delete", list(student_dict.keys())
        )
        student_id = student_dict[selected_label]

        if st.button("Delete Student", type="primary"):
            delete_student(student_id)
            st.success("Student record deleted.")
            st.rerun()
    else:
        st.info("No student records available to delete.")