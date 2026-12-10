import pandas as pd

df=pd.read_csv("retail_orders.csv")

product=df.nunique("product")

product_set=set(df["product"])

def cal_final_bill(df):
    qty=df["quantity"]
    unit_price=df["unit_price"]
    discount=0.10

    amount=qty*unit_price

    discounted_amount=amount*discount

    final_bill=amount-discounted_amount

    return final_bill


class Order:
    def __init__(self, order_id, unit_price, quantity):
        self.order_id = order_id
        self.unit_price = unit_price
        self.quantity = quantity

    def total_amount(self):
        return self.quantity * self.unit_price


class DiscountedOrder(Order):
    def __init__(self, order_id, unit_price, quantity):
        super().__init__(order_id, unit_price, quantity)
        self.discount = 0.10

    def total_amount(self):
        amount = super().total_amount()
        return amount - (amount * self.discount)


o1=Order(1, 10, 5)

o2=DiscountedOrder(2, 10, 5)

print("Total amount for Order 1:", o1.total_amount())
print("Total amount for Discounted Order 2:", o2.total_amount())


