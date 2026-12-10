import pandas as pd

# Load and clean dataset
df = pd.read_csv("retail_orders.csv")

df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
df["discount"] = pd.to_numeric(df["discount"], errors="coerce")

df = df.dropna()
df = df.drop_duplicates()

df = df[df["quantity"] > 0]
df = df[df["unit_price"] > 0]
df = df[(df["discount"] >= 0) & (df["discount"] <= 100)]
df = df[df["customer_email"].str.match(r"^[\w.-]+@[\w.-]+\.\w+$")]

df["final_amount"] = df["quantity"] * df["unit_price"] * (1 - df["discount"] / 100)
completed = df[df["status"].str.lower() == "completed"]

print("---------- SALES REPORT ----------")

# a. Unique orders
print("Unique orders:", df["order_id"].nunique())

# b. Completed sales revenue
print("Total revenue:", completed["final_amount"].sum())

# c. Highest sales category
category_sales = completed.groupby("product_category")["final_amount"].sum()
print("Highest sales category:", category_sales.idxmax())

# d. Highest sales region
region_sales = completed.groupby("region")["final_amount"].sum()
print("Highest sales region:", region_sales.idxmax())

# e. Export cleaned dataset
df.to_csv("cleaned_retail_orders.csv", index=False)
print("Dataset exported successfully")
