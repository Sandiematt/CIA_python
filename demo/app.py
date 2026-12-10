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
CREATE TABLE IF NOT EXISTS sales (
    Product TEXT PRIMARY KEY,
    Sales INTEGER,
    Profit INTEGER
)
""")

# Import CSV only once
if not st.session_state.get("imported", False):
    df = pd.read_csv("sales.csv")

    for row in df.itertuples(index=False):
        cur.execute(
            "INSERT OR IGNORE INTO sales VALUES (?, ?, ?)",
            (row.Product, row.Sales, row.Profit)
        )

    conn.commit()
    st.session_state["imported"] = True

# Select operation
operation = st.radio(
    "Select Operation",
    ["Read", "Insert", "Update", "Delete"],
    horizontal=True
)

# INSERT
if operation == "Insert":
    with st.form("insert_form"):
        product = st.text_input("Product")
        sales = st.number_input("Sales", min_value=0)
        profit = st.number_input("Profit", min_value=0)

        if st.form_submit_button("Insert"):
            cur.execute("INSERT INTO sales VALUES (?, ?, ?)",
                (product, sales, profit))
            conn.commit()
            st.success("Record inserted")

# UPDATE
elif operation == "Update":
    with st.form("update_form"):
        product = st.text_input("Product to update")
        sales = st.number_input("New Sales")
        profit = st.number_input("New Profit")

        if st.form_submit_button("Update"):
            cur.execute("UPDATE sales SET Sales=?, Profit=? WHERE Product=?",
                        (sales, profit, product))
            conn.commit()
            st.success("Update executed")

# DELETE
elif operation == "Delete":
    product = st.text_input("Product to delete")

    if st.button("Delete"):
        cur.execute("DELETE FROM sales WHERE Product=?", (product,))
        conn.commit()
        st.success("Delete executed")

# READ
data = pd.read_sql_query("SELECT * FROM sales", conn)

st.subheader("Sales Records")
st.dataframe(data)

# GRAPHS
st.subheader("Data Visualization")

graph = st.selectbox(
    "Select Graph",
    ["Bar", "Line", "Pie", "Scatter", "Histogram","HeatMap"]
)

fig, ax = plt.subplots()

if data.empty:
    st.warning("No records available")

elif graph == "Bar":
    data.plot(x="Product", y="Sales", kind="bar", ax=ax)

elif graph == "Line":
    data.plot(x="Product", y="Profit", kind="line", ax=ax)

elif graph == "Pie":
    if data["Sales"].sum() > 0:
        data.set_index("Product")["Sales"].plot(
            kind="pie", autopct="%1.1f%%", ax=ax
        )
    else:
        st.warning("Sales must be greater than zero")

elif graph == "Scatter":
    data.plot(x="Sales", y="Profit", kind="scatter", ax=ax)

elif graph == "Histogram":
    data["Sales"].plot(kind="hist", bins=5, ax=ax)

elif graph == "HeatMap":
    sns.heatmap(data.corr(numeric_only=True),
                annot=True, cmap="viridis", ax=ax)


if not data.empty:
    st.pyplot(fig)

plt.close(fig)
conn.close()