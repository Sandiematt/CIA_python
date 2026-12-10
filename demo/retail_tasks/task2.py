import csv
import re

# a. OOP and method overriding
class Order:
    def __init__(self, order_id, quantity, unit_price):
        if quantity <= 0 or unit_price <= 0:
            raise ValueError("Invalid quantity or price")

        self.order_id = order_id
        self.quantity = quantity
        self.unit_price = unit_price

    def total_amount(self):
        return self.quantity * self.unit_price


class DiscountedOrder(Order):
    def __init__(self, order_id, quantity, unit_price, discount):
        super().__init__(order_id, quantity, unit_price)
        if discount < 0 or discount > 100:
            raise ValueError("Invalid discount")
        self.discount = discount

    def total_amount(self):
        amount = super().total_amount()
        return amount - (amount * self.discount / 100)


with open("retail_orders.csv", "r") as file:
    records = list(csv.DictReader(file))

# b. Exception handling
for row in records:
    try:
        qty = float(row["quantity"])
        price = float(row["unit_price"])
        disc = float(row["discount"])
        order = DiscountedOrder(row["order_id"], qty, price, disc)
        print(order.order_id, order.total_amount())
    except ValueError:
        print("Invalid order:", row["order_id"])

# c. Identify invalid emails
pattern = r"^[\w.-]+@[\w.-]+\.\w+$"

for row in records:
    email = row["customer_email"]
    if not re.match(pattern, email):
        print("Invalid email:", email)
