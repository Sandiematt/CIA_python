import pandas as pd
import matplotlib.pyplot as plt

# Q3. Read CSV and display records
df = pd.read_csv("tourism.csv")

print(df.head())
print("Total destinations:", len(df))

# Extract monthly visitor data
months = ["January", "February", "March",
          "April", "May", "June"]

visitors = df[months].values

# Q4. Display visitors using imshow()
plt.figure()
plt.imshow(visitors, aspect="auto")
plt.xticks(range(6), months)
plt.yticks(range(len(df)), df["Destination"])
plt.xlabel("Months")
plt.ylabel("Destinations")
plt.title("Monthly Visitor Counts")
plt.show()

# Q5. Heatmap using hot colour map
plt.figure()
plt.imshow(visitors, cmap="hot", aspect="auto")
plt.xticks(range(6), months)
plt.yticks(range(len(df)), df["Destination"])
plt.colorbar(label="Visitor Count")
plt.title("Visitor Heatmap")
plt.show()

# Q6. Subplots using viridis and gray
plt.figure()

plt.subplot(1, 2, 1)
plt.imshow(visitors, cmap="viridis", aspect="auto")
plt.title("Viridis Colour Map")

plt.subplot(1, 2, 2)
plt.imshow(visitors, cmap="gray", aspect="auto")
plt.title("Gray Colour Map")

plt.tight_layout()
plt.show()

# Q7. Geographical scatter plot
plt.figure()
plt.scatter(df["Longitude"], df["Latitude"])
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("Tourist Locations")
plt.show()

# Q8. Scatter plot with categories and names
plt.figure()

for category in df["Category"].unique():
    data = df[df["Category"] == category]

    plt.scatter(data["Longitude"],
                data["Latitude"],
                label=category)

for i in range(len(df)):
    plt.text(df["Longitude"].iloc[i],
             df["Latitude"].iloc[i],
             df["Destination"].iloc[i])

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("Tourist Destinations by Category")
plt.legend()
plt.show()