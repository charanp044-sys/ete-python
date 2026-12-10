import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3

# 1. CONFIGURATION & CONSTANTS
CSV = "StudentPerformanceFactors.csv"
DB = "student_performance.db"

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="S",
    layout="wide"
)


# 2. MODULE 2: DATABASE & CRUD OPERATIONS
def connect():
    return sqlite3.connect(DB)


def create_table():
    con = connect()
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        student_id INTEGER PRIMARY KEY AUTOINCREMENT,
        Gender TEXT,
        Hours_Studied INTEGER,
        Attendance INTEGER,
        Parental_Involvement TEXT,
        Access_to_Resources TEXT,
        Extracurricular_Activities TEXT,
        Sleep_Hours REAL,
        Previous_Scores INTEGER,
        Motivation_Level TEXT,
        Internet_Access TEXT,
        Tutoring_Sessions INTEGER,
        Family_Income TEXT,
        Teacher_Quality TEXT,
        School_Type TEXT,
        Peer_Influence TEXT,
        Physical_Activity INTEGER,
        Learning_Disabilities TEXT,
        Parental_Education_Level TEXT,
        Distance_from_Home TEXT,
        Exam_Score INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS import_log (
        filename TEXT PRIMARY KEY
    )
    """)

    con.commit()
    con.close()


def import_data():
    con = connect()
    cur = con.cursor()

    cur.execute("SELECT * FROM import_log WHERE filename=?", (CSV,))
    if cur.fetchone():
        con.close()
        return

    df_csv = pd.read_csv(CSV)
    df_csv = df_csv.astype(object).where(pd.notna(df_csv), None)

    columns = list(df_csv.columns)
    col_names = ",".join(columns)
    placeholders = ",".join(["?"] * len(columns))

    query = f"INSERT INTO students ({col_names}) VALUES ({placeholders})"
    cur.executemany(query, df_csv.values.tolist())

    cur.execute("INSERT INTO import_log VALUES (?)", (CSV,))
    con.commit()
    con.close()


def read_data():
    con = connect()
    data = pd.read_sql_query("SELECT * FROM students", con)
    con.close()
    return data


def search_student(sid):
    con = connect()
    data = pd.read_sql_query(
        "SELECT * FROM students WHERE student_id=?",
        con, params=(sid,)
    )
    con.close()
    return data


def add_student(gender, hours, attendance, parental, resources, motivation, score):
    con = connect()
    cur = con.cursor()

    cur.execute("""
    INSERT INTO students
    (Gender, Hours_Studied, Attendance, Parental_Involvement,
     Access_to_Resources, Motivation_Level, Exam_Score)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (gender, hours, attendance, parental, resources, motivation, score))

    con.commit()
    con.close()


def update_student(sid, gender, hours, attendance, parental, resources, motivation, score):
    con = connect()
    cur = con.cursor()

    cur.execute("""
    UPDATE students
    SET Gender=?, Hours_Studied=?, Attendance=?, Parental_Involvement=?,
        Access_to_Resources=?, Motivation_Level=?, Exam_Score=?
    WHERE student_id=?
    """, (gender, hours, attendance, parental, resources, motivation, score, sid))

    count = cur.rowcount
    con.commit()
    con.close()
    return count


def delete_student(sid):
    con = connect()
    cur = con.cursor()

    cur.execute("DELETE FROM students WHERE student_id=?", (sid,))
    count = cur.rowcount

    con.commit()
    con.close()
    return count


# INITIALIZE DATABASE & VERIFY CONNECTION
create_table()
import_data()

try:
    con = connect()
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM students")
    total_rows = cur.fetchone()[0]
    con.close()
    st.sidebar.success(f"DB Connected ({DB}) | {total_rows} records")
except Exception as e:
    st.sidebar.error(f"DB Connection Failed: {e}")


# 3. MODULE 1: DATA PREPROCESSING & FEATURE ENGINEERING
def preprocess_data(raw_df):
    df_clean = raw_df.copy()

    for col in df_clean.select_dtypes(include=np.number).columns:
        if col != "student_id":
            df_clean[col] = df_clean[col].fillna(df_clean[col].median())

    for col in df_clean.select_dtypes(include="object").columns:
        if not df_clean[col].dropna().empty:
            df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0])

    def performance(score):
        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        return "Needs Improvement"

    df_clean["Performance_Category"] = df_clean["Exam_Score"].apply(performance)
    return df_clean


df = preprocess_data(read_data())

# 4. UI HEADER & NAVIGATION
st.title("Student Performance Analysis Dashboard")
st.write("Integrated Data Analytics, SQLite Database Management & Interactive Visualization")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Student Records", "Add Student", "Update Student", "Delete Student"]
)

# PAGE 1: DASHBOARD (MODULE 1 + MODULE 3)
if page == "Dashboard":
    st.sidebar.header("Student Filters")

    gender = st.sidebar.selectbox(
        "Select Gender",
        ["All"] + sorted(df["Gender"].dropna().unique().tolist())
    )
    parental = st.sidebar.selectbox(
        "Parental Involvement",
        ["All"] + sorted(df["Parental_Involvement"].dropna().unique().tolist())
    )
    resources = st.sidebar.selectbox(
        "Access to Resources",
        ["All"] + sorted(df["Access_to_Resources"].dropna().unique().tolist())
    )
    motivation = st.sidebar.selectbox(
        "Motivation Level",
        ["All"] + sorted(df["Motivation_Level"].dropna().unique().tolist())
    )

    filtered_df = df.copy()

    if gender != "All":
        filtered_df = filtered_df[filtered_df["Gender"] == gender]
    if parental != "All":
        filtered_df = filtered_df[filtered_df["Parental_Involvement"] == parental]
    if resources != "All":
        filtered_df = filtered_df[filtered_df["Access_to_Resources"] == resources]
    if motivation != "All":
        filtered_df = filtered_df[filtered_df["Motivation_Level"] == motivation]

    st.subheader("Overall Student Statistics")

    if len(filtered_df) > 0:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Students", len(filtered_df))
        col2.metric("Average Exam Score", round(filtered_df["Exam_Score"].mean(), 2))
        col3.metric("Average Attendance", f"{round(filtered_df['Attendance'].mean(), 2)}%")
        col4.metric("Average Study Hours", round(filtered_df["Hours_Studied"].mean(), 2))

        st.divider()

        # CHART 1: BAR CHART
        st.subheader("1. Average Exam Score Based on Gender")
        gender_score = filtered_df.groupby("Gender")["Exam_Score"].mean()
        fig1, ax1 = plt.subplots()
        ax1.bar(gender_score.index, gender_score.values)
        ax1.set_xlabel("Gender")
        ax1.set_ylabel("Average Exam Score")
        ax1.set_title("Average Exam Score by Gender")
        st.pyplot(fig1)
        plt.close(fig1)

        # CHART 2: PIE CHART
        st.subheader("2. Student Performance Distribution")
        performance_count = filtered_df["Performance_Category"].value_counts()
        fig2, ax2 = plt.subplots()
        ax2.pie(
            performance_count.values,
            labels=performance_count.index,
            autopct="%1.1f%%",
            startangle=90
        )
        ax2.set_title("Performance Categories")
        st.pyplot(fig2)
        plt.close(fig2)

        # CHART 3: HISTOGRAM
        st.subheader("3. Distribution of Examination Scores")
        fig3, ax3 = plt.subplots()
        ax3.hist(filtered_df["Exam_Score"], bins=15, edgecolor="black")
        ax3.set_xlabel("Exam Score")
        ax3.set_ylabel("Number of Students")
        ax3.set_title("Distribution of Exam Scores")
        st.pyplot(fig3)
        plt.close(fig3)

        # CHART 4: SCATTER PLOT
        st.subheader("4. Study Hours vs Exam Scores")
        fig4, ax4 = plt.subplots()
        ax4.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"], alpha=0.5)
        ax4.set_xlabel("Hours Studied")
        ax4.set_ylabel("Exam Score")
        ax4.set_title("Relationship Between Study Hours and Exam Scores")
        st.pyplot(fig4)
        plt.close(fig4)

        # COMPARATIVE SUMMARY TABLE
        st.subheader("5. Average Exam Score by Parental Involvement")
        summary = filtered_df.groupby("Parental_Involvement").agg(
            Average_Exam_Score=("Exam_Score", "mean"),
            Total_Students=("Exam_Score", "count")
        ).reset_index()
        summary["Average_Exam_Score"] = summary["Average_Exam_Score"].round(2)
        summary = summary.rename(columns={
            "Parental_Involvement": "Parental Involvement",
            "Average_Exam_Score": "Average Exam Score",
            "Total_Students": "Total Students"
        })
        st.dataframe(summary, use_container_width=True)

        with st.expander("View Filtered Student Dataset"):
            st.dataframe(filtered_df, use_container_width=True)
    else:
        st.warning("No students found for the selected filters.")

# PAGE 2: READ / SEARCH RECORDS
elif page == "Student Records":
    st.subheader("All Student Records")

    sid = st.number_input("Search Student ID", min_value=1, step=1)
    if st.button("Search"):
        result = search_student(sid)
        if not result.empty:
            st.dataframe(result, use_container_width=True)
        else:
            st.warning("Student not found")

    st.dataframe(df, use_container_width=True)

# PAGE 3: CREATE RECORD
elif page == "Add Student":
    st.subheader("Add New Student")

    with st.form("add_form"):
        gender = st.selectbox("Gender", ["Male", "Female"])
        hours = st.number_input("Hours Studied", 0, 44, 15)
        attendance = st.number_input("Attendance (%)", 0, 100, 80)
        parental = st.selectbox("Parental Involvement", ["Low", "Medium", "High"])
        resources = st.selectbox("Access to Resources", ["Low", "Medium", "High"])
        motivation = st.selectbox("Motivation Level", ["Low", "Medium", "High"])
        score = st.number_input("Exam Score", 0, 100, 65)

        if st.form_submit_button("Add Student"):
            add_student(gender, hours, attendance, parental, resources, motivation, score)
            st.success("Student added successfully!")

# PAGE 4: UPDATE RECORD
elif page == "Update Student":
    st.subheader("Update Student Details")

    sid = st.number_input("Enter Student ID", min_value=1, step=1)
    if st.button("Find Student"):
        result = search_student(sid)
        if not result.empty:
            st.session_state.student = result.iloc[0].to_dict()
            st.success(f"Loaded Student ID: {sid}")
        else:
            st.session_state.pop("student", None)
            st.error("Student not found")

    if "student" in st.session_state:
        student = st.session_state.student
        levels = ["Low", "Medium", "High"]

        with st.form("update_form"):
            gender = st.selectbox(
                "Gender", ["Male", "Female"],
                index=0 if student["Gender"] == "Male" else 1
            )
            hours = st.number_input(
                "Hours Studied", 0, 44,
                int(student["Hours_Studied"]) if pd.notna(student["Hours_Studied"]) else 0
            )
            attendance = st.number_input(
                "Attendance (%)", 0, 100,
                int(student["Attendance"]) if pd.notna(student["Attendance"]) else 0
            )
            parental = st.selectbox(
                "Parental Involvement", levels,
                index=levels.index(student["Parental_Involvement"]) if student["Parental_Involvement"] in levels else 1
            )
            resources = st.selectbox(
                "Access to Resources", levels,
                index=levels.index(student["Access_to_Resources"]) if student["Access_to_Resources"] in levels else 1
            )
            motivation = st.selectbox(
                "Motivation Level", levels,
                index=levels.index(student["Motivation_Level"]) if student["Motivation_Level"] in levels else 1
            )
            score = st.number_input(
                "Exam Score", 0, 100,
                int(student["Exam_Score"]) if pd.notna(student["Exam_Score"]) else 0
            )

            if st.form_submit_button("Update Student"):
                count = update_student(
                    int(student["student_id"]), gender, hours, attendance,
                    parental, resources, motivation, score
                )
                if count:
                    st.success("Student updated successfully!")
                    st.session_state.pop("student", None)
                else:
                    st.warning("No student updated")

# PAGE 5: DELETE RECORD
elif page == "Delete Student":
    st.subheader("Delete Student Record")

    sid = st.number_input("Enter Student ID", min_value=1, step=1)
    if st.button("Find Student"):
        result = search_student(sid)
        if not result.empty:
            st.session_state.delete_id = sid
            st.dataframe(result, use_container_width=True)
        else:
            st.session_state.pop("delete_id", None)
            st.error("Student not found")

    if "delete_id" in st.session_state:
        confirm = st.checkbox("I confirm that I want to delete this student")
        if st.button("Delete Record"):
            if confirm:
                count = delete_student(st.session_state.delete_id)
                if count:
                    st.success("Student deleted successfully!")
                    st.session_state.pop("delete_id", None)
                else:
                    st.error("Student not found")
            else:
                st.warning("Please confirm before deleting")

# 5. FOOTER
st.markdown("---")
st.caption("Student Performance Analysis | Python | Streamlit | Pandas | NumPy | Matplotlib | SQLite")