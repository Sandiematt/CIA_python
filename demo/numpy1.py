import numpy as np

# 1. Array Creation and Manipulation
a = np.array([10, 20, 30, 40, 50, 60])
b = np.array([[1, 2, 3], [4, 5, 6]])
c = np.array([[[1, 2], [3, 4]], [[5, 6], [7, 8]]])

print("1D Array:", a)
print("2D Array:", b)
print("3D Array:", c)

print("Reshaped:", a.reshape(2, 3))
print("Shape:", b.shape)
print("Dimensions:", b.ndim)
print("Size:", b.size)
print("Data Type:", b.dtype)


# 2. Indexing and Slicing
print("Element:", a[0])
print("Range:", a[1:4])
print("First Row:", b[0])
print("First Column:", b[:, 0])
print("Specific Element:", b[1, 2])


# 3. NumPy Computations
x = np.array([10, 20, 30])
y = np.array([2, 4, 5])

print("Addition:", x + y)
print("Subtraction:", x - y)
print("Multiplication:", x * y)
print("Division:", x / y)

# Universal functions
print("Square Root:", np.sqrt(x))
print("Square:", np.square(x))

# Broadcasting
print("Broadcasting:", x + 5)


# 4. Aggregations
print("Sum:", np.sum(a))
print("Mean:", np.mean(a))
print("Median:", np.median(a))
print("Minimum:", np.min(a))
print("Maximum:", np.max(a))
print("Standard Deviation:", np.std(a))
print("Variance:", np.var(a))


# 5. Comparisons and Boolean Masks
print("Comparison:", a > 30)
print("Filtered Array:", a[a > 30])
print("Even Numbers:", a[a % 2 == 0])


# 6. Fancy Indexing
indices = [0, 2, 4]
print("Selected Elements:", a[indices])


# 7. Sorting
d = np.array([40, 10, 50, 20, 30])

print("Ascending:", np.sort(d))
print("Descending:", np.sort(d)[::-1])


# 8. Structured Arrays
students = np.array(
    [("Ram", 20, 85), ("Sam", 21, 90), ("John", 22, 75)],
    dtype=[("name", "U20"), ("age", "i4"), ("marks", "i4")]
)

print("Students:", students)
print("Names:", students["name"])
print("Marks:", students["marks"])

students["marks"][0] = 95
print("Updated Records:", students)


# 9. Array Operations
print("Combine:", np.concatenate((x, y)))
print("Vertical Stack:", np.vstack((x, y)))
print("Horizontal Stack:", np.hstack((x, y)))
print("Split:", np.split(a, 3))


# 10. Conditional Operations
print("Conditional:", np.where(a > 30, "High", "Low"))
print("Replace:", np.where(a > 30, 100, a))