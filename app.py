import streamlit as st
import sqlite3
import pandas as pd

# ---------------- DATABASE ----------------
conn = sqlite3.connect("students.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    dob TEXT,
    city TEXT,
    department TEXT,
    email TEXT
)
""")
conn.commit()

# ---------------- FUNCTIONS ----------------
def add_student(name, age, dob, city, department, email):
    cursor.execute("""
        INSERT INTO students (name, age, dob, city, department, email)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, age, dob, city, department, email))
    conn.commit()

def update_student(student_id, name, age, dob, city, department, email):
    cursor.execute("""
        UPDATE students 
        SET name=?, age=?, dob=?, city=?, department=?, email=?
        WHERE student_id=?
    """, (name, age, dob, city, department, email, student_id))
    conn.commit()

def delete_student(student_id):
    cursor.execute("DELETE FROM students WHERE student_id=?", (student_id,))
    conn.commit()

def fetch_students():
    return pd.read_sql("SELECT * FROM students", conn)

def insert_from_csv(df):
    df.to_sql("students", conn, if_exists="append", index=False)

# ---------------- UI ----------------
st.title("🎓 Advanced Student Management System")

menu = [
    "Add Student",
    "View / Search / Filter",
    "Update Student",
    "Delete Student",
    "Upload Dataset"
]

choice = st.sidebar.selectbox("Menu", menu)

# ---------------- ADD ----------------
if choice == "Add Student":
    st.subheader("Add Student")

    name = st.text_input("Name")
    age = st.number_input("Age", 1, 100)
    dob = st.date_input("Date of Birth")
    city = st.text_input("City")
    department = st.text_input("Department")
    email = st.text_input("Email")

    if st.button("Add"):
        add_student(name, age, str(dob), city, department, email)
        st.success("Student added successfully")

# ---------------- VIEW / SEARCH / FILTER ----------------
elif choice == "View / Search / Filter":
    st.subheader("Student Records")

    df = fetch_students()

    search = st.text_input("Search by Name / City / Department")
    if search:
        df = df[df.apply(lambda row: search.lower() in row.astype(str).str.lower().to_string(), axis=1)]

    city_filter = st.selectbox("Filter by City", ["All"] + sorted(df["city"].unique().tolist()))
    dept_filter = st.selectbox("Filter by Department", ["All"] + sorted(df["department"].unique().tolist()))

    if city_filter != "All":
        df = df[df["city"] == city_filter]
    if dept_filter != "All":
        df = df[df["department"] == dept_filter]

    sort_col = st.selectbox("Sort By", df.columns)
    df = df.sort_values(by=sort_col)

    st.dataframe(df)

# ---------------- UPDATE ----------------
elif choice == "Update Student":
    st.subheader("Update Student")

    df = fetch_students()
    st.dataframe(df)

    student_id = st.number_input("Student ID to Update", min_value=1)

    name = st.text_input("New Name")
    age = st.number_input("New Age", 1, 100)
    dob = st.date_input("New DOB")
    city = st.text_input("New City")
    department = st.text_input("New Department")
    email = st.text_input("New Email")

    if st.button("Update"):
        update_student(student_id, name, age, str(dob), city, department, email)
        st.success("Student updated successfully")

# ---------------- DELETE ----------------
elif choice == "Delete Student":
    st.subheader("Delete Student")

    df = fetch_students()
    st.dataframe(df)

    student_id = st.number_input("Student ID to Delete", min_value=1)

    if st.button("Delete"):
        delete_student(student_id)
        st.success("Student deleted successfully")

# ---------------- UPLOAD DATASET ----------------
elif choice == "Upload Dataset":
    st.subheader("Upload Student Dataset (CSV)")

    file = st.file_uploader("Upload CSV", type=["csv"])

    if file:
        df = pd.read_csv(file)
        st.dataframe(df)

        if st.button("Insert into Database"):
            insert_from_csv(df)
            st.success("Dataset uploaded successfully")
