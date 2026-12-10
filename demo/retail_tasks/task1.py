import csv

# a. Read CSV as a list of dictionaries
with open("retail_orders.csv", "r") as file:
    records = list(csv.DictReader(file))

print(records[:5])

# b. Unique product categories
categories = set()
for row in records:
    if row["product_category"] != "":
        categories.add(row["product_category"])

print("Unique categories:", categories)

# c. Final bill calculation (discount is a percentage)
def final_bill(quantity, unit_price, discount):
    total = quantity * unit_price
    discount_amount = total * discount / 100
    return total - discount_amount

print("Sample final bill:", final_bill(5, 1000, 10))
