import pandas as pd

# a. Load and display dataset information
df = pd.read_csv("retail_orders.csv")
print(df.head())
print(df.columns)
df.info()

# b. Missing values and duplicates
print("Missing values:\n", df.isnull().sum())
print("Duplicates:", df.duplicated().sum())

df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
df["discount"] = pd.to_numeric(df["discount"], errors="coerce")

df = df.dropna()
df = df.drop_duplicates()

df = df[df["quantity"] > 0]
df = df[df["unit_price"] > 0]
df = df[(df["discount"] >= 0) & (df["discount"] <= 100)]
df = df[df["customer_email"].str.match(r"^[\w.-]+@[\w.-]+\.\w+$")]

# c. Calculate final amount
df["final_amount"] = df["quantity"] * df["unit_price"] * (1 - df["discount"] / 100)
print(df.head())

# d. Category-wise completed sales
completed = df[df["status"].str.lower() == "completed"]
category_sales = completed.groupby("product_category")["final_amount"].sum()
print("Category-wise completed sales:\n", category_sales)




















