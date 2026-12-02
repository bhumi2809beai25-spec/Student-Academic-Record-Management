
import streamlit as st
import sqlite3
import pandas as pd

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="EduTrack | Student Management",
    page_icon="🎓",
    layout="wide"
)

# --------------------------------
# DATABASE CONNECTION
# --------------------------------

def connect():
    conn = sqlite3.connect("students.db")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_info(
        student_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT,
        age INTEGER,
        course TEXT,
        semester INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_marks(
        marks_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        subject TEXT,
        marks REAL,
        total REAL,
        FOREIGN KEY(student_id)
        REFERENCES student_info(student_id)
        ON DELETE CASCADE
    )
    """)

    conn.commit()
    conn.close()


create_tables()


# --------------------------------
# DARK / LIGHT MODE
# --------------------------------

st.sidebar.markdown("## 🎨 Appearance")

theme = st.sidebar.radio(
    "Choose Theme",
    ["Light", "Dark"],
    horizontal=True
)

if theme == "Dark":

    background = "#0E1117"
    card = "#1C2333"
    text = "#F1F5F9"
    muted = "#A1A1AA"
    border = "#30394B"

else:

    background = "#F5F7FB"
    card = "#FFFFFF"
    text = "#172033"
    muted = "#64748B"
    border = "#E2E8F0"


st.markdown(f"""
<style>

.stApp {{
    background-color: {background};
    color: {text};
}}

[data-testid="stSidebar"] {{
    background-color: {card};
}}

[data-testid="stHeader"] {{
    background-color: {background};
}}

h1, h2, h3, p, label {{
    color: {text};
}}

[data-testid="stMetric"] {{
    background-color: {card};
    padding: 20px;
    border: 1px solid {border};
    border-radius: 12px;
}}

.stButton > button {{
    border-radius: 9px;
    font-weight: 600;
    border: 1px solid {border};
}}

div[data-testid="stForm"] {{
    background-color: {card};
    padding: 20px;
    border-radius: 12px;
    border: 1px solid {border};
}}

input, textarea {{
    border-radius: 8px !important;
}}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# HEADER
# --------------------------------

st.sidebar.markdown("# 🎓 EduTrack")
st.sidebar.caption("Student Academic Management")

st.title("🎓 EduTrack")
st.caption("Student Academic Record Management System")

st.divider()


# --------------------------------
# SIDEBAR NAVIGATION
# --------------------------------

menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Create Student",
        "View Records",
        "Update Records",
        "Delete Student"
    ]
)

st.sidebar.divider()
st.sidebar.caption("EduTrack | Academic Management System")


# --------------------------------
# FETCH DATABASE DATA
# --------------------------------

def get_students():
    conn = connect()
    df = pd.read_sql_query(
        "SELECT * FROM student_info", conn
    )
    conn.close()
    return df


def get_marks():
    conn = connect()

    df = pd.read_sql_query("""
        SELECT m.marks_id, s.student_id, s.name,
        m.subject, m.marks, m.total
        FROM student_marks m
        JOIN student_info s
        ON m.student_id = s.student_id
    """, conn)

    conn.close()
    return df


# --------------------------------
# GRADE CALCULATION
# --------------------------------

def calculate_grade(per):

    if per >= 90:
        return "A+"
    elif per >= 80:
        return "A"
    elif per >= 70:
        return "B"
    elif per >= 60:
        return "C"
    elif per >= 50:
        return "D"
    else:
        return "F"


def prepare_marks(df):

    if not df.empty:
        df = df.copy()

        df["Percentage"] = (
            df["marks"] / df["total"] * 100
        ).round(2)

        df["Grade"] = df["Percentage"].apply(
            calculate_grade
        )

    return df


# --------------------------------
# DASHBOARD
# --------------------------------

if menu == "Dashboard":

    st.header("Dashboard Overview")
    st.write("Welcome! Here is your academic summary.")

    students = get_students()
    marks = prepare_marks(get_marks())

    total_students = len(students)
    total_subjects = marks["subject"].nunique() if not marks.empty else 0

    avg_percentage = (
        marks["Percentage"].mean()
        if not marks.empty else 0
    )

    top_grade = (
        marks["Percentage"].max()
        if not marks.empty else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "👨‍🎓 Total Students",
        total_students
    )

    col2.metric(
        "📚 Total Subjects",
        total_subjects
    )

    col3.metric(
        "📊 Average Percentage",
        f"{avg_percentage:.2f}%"
    )

    col4.metric(
        "🏆 Highest Percentage",
        f"{top_grade:.2f}%"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("📋 Recent Students")

        st.dataframe(
            students.tail(5),
            use_container_width=True,
            hide_index=True
        )

    with right:

        st.subheader("📈 Subject-wise Average Marks")

        if not marks.empty:

            subject_avg = marks.groupby(
                "subject"
            )["Percentage"].mean()

            st.bar_chart(subject_avg)

        else:
            st.info("No marks available yet.")

    st.subheader("🎯 Student Performance")

    if not marks.empty:

        st.dataframe(
            marks[
                [
                    "student_id",
                    "name",
                    "subject",
                    "marks",
                    "total",
                    "Percentage",
                    "Grade"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Add student records to see performance.")


# --------------------------------
# CREATE STUDENT
# --------------------------------

elif menu == "Create Student":

    st.header("➕ Add New Student")
    st.caption("Enter student details and academic information.")

    with st.form("create_form"):

        st.subheader("Personal Information")

        c1, c2 = st.columns(2)

        with c1:
            name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            age = st.number_input(
                "Age", min_value=1, max_value=100, value=18
            )

        with c2:
            course = st.selectbox(
                "Course",
                ["B.Tech CSE", "B.Tech AI & ML", "BCA", "Other"]
            )

            semester = st.number_input(
                "Semester", min_value=1, max_value=12, value=1
            )

        st.divider()
        st.subheader("Academic Information")

        subject = st.text_input("Subject Name")

        c3, c4 = st.columns(2)

        with c3:
            marks = st.number_input(
                "Marks Obtained", min_value=0.0, value=0.0
            )

        with c4:
            total = st.number_input(
                "Maximum Marks", min_value=1.0, value=100.0
            )

        submit = st.form_submit_button(
            "➕ Add Student",
            use_container_width=True
        )

        if submit:

            if not name.strip() or not subject.strip():
                st.error("Name and subject are required.")

            elif marks > total:
                st.error("Marks cannot exceed maximum marks.")

            else:

                conn = connect()
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO student_info
                    (name, email, age, course, semester)
                    VALUES (?, ?, ?, ?, ?)
                """, (name, email, age, course, semester))

                student_id = cursor.lastrowid

                cursor.execute("""
                    INSERT INTO student_marks
                    (student_id, subject, marks, total)
                    VALUES (?, ?, ?, ?)
                """, (student_id, subject, marks, total))

                conn.commit()
                conn.close()

                st.success(
                    f"Student {name} added successfully! ID: {student_id}"
                )


# --------------------------------
# VIEW RECORDS
# --------------------------------

elif menu == "View Records":

    st.header("📋 Student Records")

    students = get_students()
    marks = prepare_marks(get_marks())

    search = st.text_input(
        "🔍 Search by Student Name or ID",
        placeholder="Enter student name or ID..."
    )

    if search:

        students = students[
            students["name"].str.contains(
                search, case=False, na=False
            )
            |
            students["student_id"].astype(str).str.contains(
                search, na=False
            )
        ]

    st.subheader("Table 1: Basic Student Information")

    st.dataframe(
        students,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Table 2: Academic Marks")

    if search:

        marks = marks[
            marks["student_id"].isin(students["student_id"])
        ]

    st.dataframe(
        marks,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇ Download Student Records (CSV)",
        students.to_csv(index=False),
        file_name="student_records.csv",
        mime="text/csv"
    )

    st.download_button(
        "⬇ Download Marks Records (CSV)",
        marks.to_csv(index=False),
        file_name="student_marks.csv",
        mime="text/csv"
    )


# --------------------------------
# UPDATE RECORDS
# --------------------------------

elif menu == "Update Records":

    st.header("✏️ Update Student Records")

    students = get_students()

    if not students.empty:

        student_id = st.selectbox(
            "Select Student ID",
            students["student_id"].tolist()
        )

        student = students[
            students["student_id"] == student_id
        ].iloc[0]

        st.subheader("Update Personal Information")

        with st.form("update_form"):

            name = st.text_input(
                "Name", value=student["name"]
            )

            email = st.text_input(
                "Email", value=student["email"] or ""
            )

            age = st.number_input(
                "Age", min_value=1, max_value=100,
                value=int(student["age"])
            )

            course = st.text_input(
                "Course", value=student["course"] or ""
            )

            semester = st.number_input(
                "Semester", min_value=1, max_value=12,
                value=int(student["semester"])
            )

            update = st.form_submit_button(
                "Update Student",
                use_container_width=True
            )

            if update:

                if not name.strip():
                    st.error("Name cannot be empty.")

                else:

                    conn = connect()
                    cursor = conn.cursor()

                    cursor.execute("""
                        UPDATE student_info
                        SET name=?, email=?, age=?,
                        course=?, semester=?
                        WHERE student_id=?
                    """, (
                        name, email, age,
                        course, semester, student_id
                    ))

                    conn.commit()
                    conn.close()

                    st.success("Student information updated!")
                    st.rerun()

        st.divider()
        st.subheader("Update Academic Marks")

        conn = connect()

        marks_df = pd.read_sql_query("""
            SELECT * FROM student_marks
            WHERE student_id=?
        """, conn, params=(student_id,))

        conn.close()

        if not marks_df.empty:

            marks_id = st.selectbox(
                "Select Marks Record",
                marks_df["marks_id"].tolist()
            )

            record = marks_df[
                marks_df["marks_id"] == marks_id
            ].iloc[0]

            with st.form("marks_update_form"):

                subject = st.text_input(
                    "Subject", value=record["subject"]
                )

                marks = st.number_input(
                    "Marks Obtained",
                    min_value=0.0,
                    value=float(record["marks"])
                )

                total = st.number_input(
                    "Total Marks",
                    min_value=1.0,
                    value=float(record["total"])
                )

                update_marks = st.form_submit_button(
                    "Update Marks",
                    use_container_width=True
                )

                if update_marks:

                    if not subject.strip():
                        st.error("Subject cannot be empty.")

                    elif marks > total:
                        st.error("Marks cannot exceed total.")

                    else:

                        conn = connect()
                        cursor = conn.cursor()

                        cursor.execute("""
                            UPDATE student_marks
                            SET subject=?, marks=?, total=?
                            WHERE marks_id=?
                        """, (subject, marks, total, marks_id))

                        conn.commit()
                        conn.close()

                        st.success("Marks updated successfully!")
                        st.rerun()

        else:
            st.info("No marks available for this student.")

        st.divider()
        st.subheader("➕ Add Another Subject")

        with st.form("add_subject_form"):

            new_subject = st.text_input("New Subject Name")

            new_marks = st.number_input(
                "Marks Obtained", min_value=0.0, value=0.0,
                key="new_marks"
            )

            new_total = st.number_input(
                "Maximum Marks", min_value=1.0, value=100.0,
                key="new_total"
            )

            add_subject = st.form_submit_button("Add Subject")

            if add_subject:

                if not new_subject.strip():
                    st.error("Enter a subject name.")

                elif new_marks > new_total:
                    st.error("Marks cannot exceed total marks.")

                else:

                    conn = connect()
                    cursor = conn.cursor()

                    cursor.execute("""
                        INSERT INTO student_marks
                        (student_id, subject, marks, total)
                        VALUES (?, ?, ?, ?)
                    """, (
                        student_id, new_subject,
                        new_marks, new_total
                    ))

                    conn.commit()
                    conn.close()

                    st.success("New subject added!")
                    st.rerun()

    else:
        st.warning("No student records found.")


# --------------------------------
# DELETE STUDENT
# --------------------------------

elif menu == "Delete Student":

    st.header("🗑️ Delete Student Record")

    students = get_students()

    if not students.empty:

        st.dataframe(
            students,
            use_container_width=True,
            hide_index=True
        )

        student_id = st.selectbox(
            "Select Student ID",
            students["student_id"].tolist()
        )

        student = students[
            students["student_id"] == student_id
        ].iloc[0]

        st.warning(
            f"You are about to delete the record of {student['name']}."
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this student and their marks."
        )

        if st.button(
            "🗑️ Delete Student",
            type="primary",
            disabled=not confirm
        ):

            conn = connect()
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM student_info
                WHERE student_id=?
            """, (student_id,))

            conn.commit()
            conn.close()

            st.success("Student and associated marks deleted!")
            st.rerun()

    else:
        st.info("No student records available.")
