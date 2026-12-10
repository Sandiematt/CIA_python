import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Student Performance Dashboard", layout="wide")

DB_NAME = "student_performance.db"
CSV_FILE = "StudentPerformanceFactors.csv"

CSV_COLUMNS = [
    "Hours_Studied",
    "Attendance",
    "Parental_Involvement",
    "Access_to_Resources",
    "Extracurricular_Activities",
    "Sleep_Hours",
    "Previous_Scores",
    "Motivation_Level",
    "Internet_Access",
    "Tutoring_Sessions",
    "Family_Income",
    "Teacher_Quality",
    "School_Type",
    "Peer_Influence",
    "Physical_Activity",
    "Learning_Disabilities",
    "Parental_Education_Level",
    "Distance_from_Home",
    "Gender",
    "Exam_Score",
]


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS student (
            Student_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Hours_Studied INTEGER,
            Attendance INTEGER,
            Parental_Involvement TEXT,
            Access_to_Resources TEXT,
            Extracurricular_Activities TEXT,
            Sleep_Hours INTEGER,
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
            Gender TEXT,
            Age INTEGER,
            Exam_Score INTEGER
        )
        """
    )

    cur.execute("SELECT COUNT(*) FROM student")
    if cur.fetchone()[0] == 0:
        csv_df = pd.read_csv(CSV_FILE)
        csv_df = csv_df.dropna()
        csv_df = csv_df.drop_duplicates()

        cols = ", ".join(CSV_COLUMNS)
        placeholders = ", ".join(["?"] * len(CSV_COLUMNS))
        query = f"INSERT INTO student ({cols}) VALUES ({placeholders})"
        rows = csv_df[CSV_COLUMNS].values.tolist()
        cur.executemany(query, rows)
        conn.commit()

    conn.close()


def get_category(score):
    if score > 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    else:
        return "Need Improvement"


def add_extra_columns(df):
    df["Score_Hours_Ratio"] = (df["Exam_Score"] / df["Hours_Studied"].replace(0, np.nan)).round(2)
    df["Performance_Category"] = df["Exam_Score"].apply(get_category)
    return df


def load_data():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM student ORDER BY Student_ID", conn)
    conn.close()
    return add_extra_columns(df)


def add_student(gender, age, hours, attendance, score, parental, resources, motivation):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO student (
            Gender, Age, Hours_Studied, Attendance, Exam_Score,
            Parental_Involvement, Access_to_Resources, Motivation_Level
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (gender, age, hours, attendance, score, parental, resources, motivation),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def get_student(student_id):
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM student WHERE Student_ID = ?",
        conn,
        params=(student_id,),
    )
    conn.close()
    return add_extra_columns(df)


def update_student(student_id, gender, age, hours, attendance, score, parental, resources, motivation):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE student
        SET Gender = ?, Age = ?, Hours_Studied = ?, Attendance = ?, Exam_Score = ?,
            Parental_Involvement = ?, Access_to_Resources = ?, Motivation_Level = ?
        WHERE Student_ID = ?
        """,
        (gender, age, hours, attendance, score, parental, resources, motivation, student_id),
    )
    conn.commit()
    updated = cur.rowcount
    conn.close()
    return updated


def delete_student(student_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM student WHERE Student_ID = ?", (student_id,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    return deleted


def search_students(student_id, gender, parental, min_score, max_score):
    query = "SELECT * FROM student WHERE Exam_Score BETWEEN ? AND ?"
    params = [min_score, max_score]

    if student_id != "":
        query += " AND Student_ID = ?"
        params.append(int(student_id))

    if gender != "All":
        query += " AND Gender = ?"
        params.append(gender)

    if parental != "All":
        query += " AND Parental_Involvement = ?"
        params.append(parental)

    query += " ORDER BY Student_ID DESC"

    conn = get_connection()
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return add_extra_columns(df)


init_db()
df = load_data()

st.sidebar.header("Filters")

gender_list = sorted(df["Gender"].dropna().unique())
selected_gender = st.sidebar.multiselect("Gender", gender_list, default=gender_list)

levels = ["Low", "Medium", "High"]
selected_parental = st.sidebar.multiselect("Parental Involvement", levels, default=levels)
selected_resources = st.sidebar.multiselect("Access to Resources", levels, default=levels)
selected_motivation = st.sidebar.multiselect("Motivation Level", levels, default=levels)

filtered_df = df[
    df["Gender"].isin(selected_gender)
    & df["Parental_Involvement"].isin(selected_parental)
    & df["Access_to_Resources"].isin(selected_resources)
    & df["Motivation_Level"].isin(selected_motivation)
]

st.title("Student Performance Dashboard")

tab1, tab2 = st.tabs(["Dashboard", "Manage Students (CRUD)"])

with tab1:
    if filtered_df.empty:
        st.warning("No matching records found. Please change the filters.")
    else:
        st.subheader("Student Statistics")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Students", len(filtered_df))
        c2.metric("Average Exam Score", round(filtered_df["Exam_Score"].mean(), 2))
        c3.metric("Average Attendance", f"{round(filtered_df['Attendance'].mean(), 2)}%")
        c4.metric("Average Study Hours", round(filtered_df["Hours_Studied"].mean(), 2))

        with st.expander("More Statistics"):
            m1, m2, m3, m4, m5, m6 = st.columns(6)
            m1.metric("Median Score", round(filtered_df["Exam_Score"].median(), 2))
            m2.metric("Std Deviation", round(filtered_df["Exam_Score"].std(), 2))
            m3.metric("Score > 80", int((filtered_df["Exam_Score"] > 80).sum()))
            m4.metric("Avg Score/Hour", round(filtered_df["Score_Hours_Ratio"].mean(), 2))
            m5.metric("Min Hours", int(filtered_df["Hours_Studied"].min()))
            m6.metric("Max Hours", int(filtered_df["Hours_Studied"].max()))

        st.subheader("Charts")
        col1, col2 = st.columns(2)
        col3, col4 = st.columns(2)

        with col1:
            st.write("Average Exam Score by Parental Involvement")
            bar_data = filtered_df.groupby("Parental_Involvement")["Exam_Score"].mean()
            fig, ax = plt.subplots()
            ax.bar(bar_data.index, bar_data.values, color=["skyblue", "steelblue", "navy"])
            ax.set_xlabel("Parental Involvement")
            ax.set_ylabel("Average Exam Score")
            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.write("Performance Category Distribution")
            pie_data = filtered_df["Performance_Category"].value_counts()
            fig, ax = plt.subplots()
            ax.pie(pie_data.values, labels=pie_data.index, autopct="%1.1f%%", startangle=90)
            st.pyplot(fig)
            plt.close(fig)

        with col3:
            st.write("Exam Score Histogram")
            fig, ax = plt.subplots()
            ax.hist(filtered_df["Exam_Score"], bins=20, color="steelblue", edgecolor="white")
            ax.set_xlabel("Exam Score")
            ax.set_ylabel("Number of Students")
            st.pyplot(fig)
            plt.close(fig)

        with col4:
            st.write("Hours Studied vs Exam Score")
            fig, ax = plt.subplots()
            ax.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"], alpha=0.5, color="teal")
            ax.set_xlabel("Hours Studied")
            ax.set_ylabel("Exam Score")
            st.pyplot(fig)
            plt.close(fig)

        st.subheader("Summary Table: Average Exam Score by Parental Involvement")
        summary_df = (
            filtered_df.groupby("Parental_Involvement", as_index=False)
            .agg(
                Total_Students=("Exam_Score", "count"),
                Avg_Exam_Score=("Exam_Score", "mean"),
                Avg_Attendance=("Attendance", "mean"),
                Avg_Hours_Studied=("Hours_Studied", "mean"),
            )
            .round(2)
        )
        st.dataframe(summary_df, use_container_width=True, hide_index=True)

        p1, p2 = st.columns([1, 2])
        with p1:
            st.subheader("Category Counts")
            counts_df = filtered_df["Performance_Category"].value_counts().reset_index()
            counts_df.columns = ["Performance_Category", "Count"]
            st.dataframe(counts_df, use_container_width=True, hide_index=True)

        with p2:
            st.subheader("Top 10 Students Preview")
            preview_cols = [
                "Student_ID",
                "Gender",
                "Age",
                "Hours_Studied",
                "Attendance",
                "Exam_Score",
                "Score_Hours_Ratio",
                "Performance_Category",
            ]
            st.dataframe(filtered_df[preview_cols].head(10), use_container_width=True, hide_index=True)

        st.subheader("Download CSV")
        st.download_button(
            label="Download Filtered Data (CSV)",
            data=filtered_df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_students.csv",
            mime="text/csv",
        )

with tab2:
    show_cols = [
        "Student_ID",
        "Gender",
        "Age",
        "Hours_Studied",
        "Attendance",
        "Exam_Score",
        "Parental_Involvement",
        "Access_to_Resources",
        "Motivation_Level",
        "Score_Hours_Ratio",
        "Performance_Category",
    ]

    t_search, t_add, t_update, t_delete = st.tabs(["Search", "Add", "Update", "Delete"])

    with t_search:
        st.subheader("Search Students")
        s1, s2, s3, s4 = st.columns(4)
        search_id = s1.text_input("Student ID")
        search_gender = s2.selectbox("Gender", ["All", "Male", "Female"])
        search_parental = s3.selectbox("Parental Involvement", ["All", "Low", "Medium", "High"])
        score_range = s4.slider("Exam Score Range", 0, 100, (0, 100))

        if search_id != "" and not search_id.isdigit():
            st.error("Please enter a valid number for Student ID.")
        else:
            result_df = search_students(search_id, search_gender, search_parental, score_range[0], score_range[1])
            st.write("Total records found:", len(result_df))
            st.dataframe(result_df[show_cols], use_container_width=True, hide_index=True)

    with t_add:
        st.subheader("Add New Student")
        with st.form("add_form"):
            gender = st.selectbox("Gender", ["Male", "Female"])
            age = st.number_input("Age", min_value=10, max_value=60, value=18)
            hours = st.number_input("Hours Studied", min_value=0, max_value=100, value=20)
            attendance = st.number_input("Attendance", min_value=0, max_value=100, value=80)
            score = st.number_input("Exam Score", min_value=0, max_value=100, value=70)
            parental = st.selectbox("Parental Involvement", levels, index=1)
            resources = st.selectbox("Access to Resources", levels, index=1)
            motivation = st.selectbox("Motivation Level", levels, index=1)
            submit_add = st.form_submit_button("Add Student")

        if submit_add:
            new_id = add_student(gender, int(age), int(hours), int(attendance), int(score), parental, resources, motivation)
            st.success(f"Student added with Student ID: {new_id}")
            st.dataframe(get_student(new_id)[show_cols], use_container_width=True, hide_index=True)

    with t_update:
        st.subheader("Update Student")
        upd_id = st.number_input("Enter Student ID to Update", min_value=1, step=1)
        student_df = get_student(int(upd_id))

        if student_df.empty:
            st.info("Student not found.")
        else:
            row = student_df.iloc[0]
            default_age = int(row["Age"]) if pd.notna(row["Age"]) else 18
            gender_idx = 0 if row["Gender"] == "Male" else 1
            parental_idx = levels.index(row["Parental_Involvement"]) if row["Parental_Involvement"] in levels else 1
            resources_idx = levels.index(row["Access_to_Resources"]) if row["Access_to_Resources"] in levels else 1
            motivation_idx = levels.index(row["Motivation_Level"]) if row["Motivation_Level"] in levels else 1

            with st.form("update_form"):
                u_gender = st.selectbox("Gender", ["Male", "Female"], index=gender_idx)
                u_age = st.number_input("Age", min_value=10, max_value=60, value=default_age)
                u_hours = st.number_input("Hours Studied", min_value=0, max_value=100, value=int(row["Hours_Studied"]))
                u_attendance = st.number_input("Attendance", min_value=0, max_value=100, value=int(row["Attendance"]))
                u_score = st.number_input("Exam Score", min_value=0, max_value=100, value=int(row["Exam_Score"]))
                u_parental = st.selectbox("Parental Involvement", levels, index=parental_idx)
                u_resources = st.selectbox("Access to Resources", levels, index=resources_idx)
                u_motivation = st.selectbox("Motivation Level", levels, index=motivation_idx)
                submit_update = st.form_submit_button("Update Student")

            if submit_update:
                update_student(
                    int(upd_id),
                    u_gender,
                    int(u_age),
                    int(u_hours),
                    int(u_attendance),
                    int(u_score),
                    u_parental,
                    u_resources,
                    u_motivation,
                )
                st.success(f"Student ID {int(upd_id)} updated.")
                st.write("Updated Student Details:")
                st.dataframe(get_student(int(upd_id))[show_cols], use_container_width=True, hide_index=True)

    with t_delete:
        st.subheader("Delete Student")
        del_id = st.number_input("Enter Student ID to Delete", min_value=1, step=1)
        del_df = get_student(int(del_id))

        if del_df.empty:
            st.info("Student not found.")
        else:
            st.dataframe(del_df[show_cols], use_container_width=True, hide_index=True)
            if st.button("Delete Student"):
                delete_student(int(del_id))
                st.success(f"Student ID {int(del_id)} deleted.")
