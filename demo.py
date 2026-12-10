import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns

st.title("Sales Dashboard")

# Database connection
conn = sqlite3.connect("sales.db")
cur = conn.cursor()

# Create table
cur.execute("""
CREATE TABLE IF NOT EXISTS sales (Hours_Studied NUMBER,Attendance NUMBER,Parental_Involvement TEXT,Access_to_Resources TEXT,Extracurricular_Activities TEXT,Sleep_Hours TEXT,Previous_Scores NUMBER,Motivation_Level NUMBER,Internet_Access TEXT,Tutoring_Sessions TEXT,Family_Income NUMBER,Teacher_Quality TEXT,School_Type TEXT,Peer_Influence TEXT,Physical_Activity TEXT,Learning_Disabilities TEXT,Parental_Education_Level TEXT,Distance_from_Home ,Gender,Exam_Score

)
""")

if not st.session_state.get("imported", False):
    df = pd.read_csv("StudentPerformanceFactors.csv")

    for row in df.itertuples(index=False):
        cur.execute(
            "INSERT OR IGNORE INTO sales VALUES (?, ?, ?)",
            (row.Product, row.Sales, row.Profit)
        )
        conn.commit()
        st.session_state["imported"] = True

operations=st.radio("select operation",["Insert","Update","Delete","Select"])

if operations=="Insert":
    with st.form("insert_button"):
        gender=st.text_input("gender")
        age=st.number_input("age")
        hours_studied=st.number_input("hours_studied")
        attendance=st.number_input("attandance")
        exam_score=st.number_input("exam_score")

        if st.form_submit_button("Insert"):
            cur.execute("INSERT INTO student VALUES(?,?,?,?)",(gender,age,hours_studied,attendance,exam_score))
            conn.commit()

    
elif operations=="Update":
    student_name=st.text_input("student_name")
    gender=st.selectbox("Select an Option",["Male","Female"])
    age=st.number_input("number")
    attendance=st.number_input("attendance")
    hours_studied=st.number_input("hours_studied")
    exam_score=st.number_input("enter your exam marks")

    if st.form_submit_button("Update"):
            cur.execute("UPDATE sales SET gender=?,age=?,attendance=?,hours_studied=?,exam_score=? WHERE student_id=?",
                        (gender, age, attendance,hours_studied,exam_score))
            conn.commit()
            st.success("Update executed")

elif operations=="Delete":
    gender=st.text_input("text")
    attendance=st.number_input("number")


data=pd.read_sql_query("student_performance")

graph=st.selectbox("select operation",["Bar","Pie","Histogram","Scatter"])

if graph=="Bar":
    data=plt.plot(x=hours_studied,y=attendance,kind="bar",ax=ax)

elif graph=="Pie":
    data=plt.plot(x=hours_studied,y=attandance,ax=ax)

elif graph=="Histogram":
    data=plt.plot(bins=5,ax=ax)

elif graph=="Scatter":
    data=plt.plot(x=hours_studied,y=attendacne,kind=scatter,ax=ax)


el













