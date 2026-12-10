import csv
import numpy as np

with open("retail_orders.csv", "r") as file:
    records = list(csv.DictReader(file))

amounts = []

for row in records:
    try:
        qty = float(row["quantity"])
        price = float(row["unit_price"])
        disc = float(row["discount"])

        if qty > 0 and price > 0 and 0 <= disc <= 100:
            total = qty * price
            final = total - (total * disc / 100)
            amounts.append(final)
    except ValueError:
        continue

arr = np.array(amounts)

# a. Mean, maximum and minimum
print("Mean:", np.mean(arr))
print("Maximum:", np.max(arr))
print("Minimum:", np.min(arr))

# b. Boolean masking
print("Orders above 3000:", arr[arr > 3000])

# c. Descending sort and top five
sorted_arr = np.sort(arr)[::-1]
print("Top five:", sorted_arr[:5])
