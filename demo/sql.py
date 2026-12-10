import sqlite3

# Task 1: Database connectivity
conn = sqlite3.connect("wildcare.db")
cur = conn.cursor()

print("Database connected successfully")

# Task 2: Create table
cur.execute("""
CREATE TABLE IF NOT EXISTS rescued_animals (
    id INTEGER PRIMARY KEY,
    name TEXT,
    species TEXT,
    health TEXT,
    release_status TEXT
)
""")

# Task 3: Insert initial records
animals = [
    (101, "Leo", "Lion", "Injured", "Under Care"),
    (102, "Max", "Tiger", "Recovering", "Under Care"),
    (103, "Bella", "Deer", "Healthy", "Under Care"),
    (104, "Rocky", "Bear", "Injured", "Under Care"),
    (105, "Milo", "Monkey", "Recovering", "Under Care"),
    (106, "Coco", "Parrot", "Healthy", "Under Care"),
    (107, "Ruby", "Deer", "Healthy", "Released"),
    (108, "Jack", "Eagle", "Injured", "Under Care")
]

cur.executemany("""
INSERT OR IGNORE INTO rescued_animals
VALUES (?, ?, ?, ?, ?)
""", animals)

conn.commit()


# Function to display records
def display(records):
    if records:
        for row in records:
            print(row)
    else:
        print("No matching records found")


while True:
    print("\n--- Wildcare Management ---")
    print("1. View all animals")
    print("2. Search by ID")
    print("3. Search by species")
    print("4. Filter by health condition")
    print("5. Update health status")
    print("6. Release animal")
    print("7. Delete animal")
    print("8. Exit")

    choice = input("Enter choice: ")

    # Task 4: View all records
    if choice == "1":
        cur.execute("SELECT * FROM rescued_animals")
        display(cur.fetchall())

    # Task 5(a): Search by ID
    elif choice == "2":
        aid = int(input("Enter animal ID: "))

        cur.execute(
            "SELECT * FROM rescued_animals WHERE id = ?",
            (aid,)
        )

        record = cur.fetchone()

        if record:
            print(record)
        else:
            print("Animal not found")

    # Task 5(b): Search by species
    elif choice == "3":
        species = input("Enter species: ").title()

        cur.execute(
            "SELECT * FROM rescued_animals WHERE species = ?",
            (species,)
        )

        display(cur.fetchall())

    # Task 6: Filter by health condition
    elif choice == "4":
        health = input("Enter health condition: ").title()

        cur.execute(
            "SELECT * FROM rescued_animals WHERE health = ?",
            (health,)
        )

        records = cur.fetchall()
        display(records)

        print("Total matching animals:", len(records))

    # Task 7: Update health status
    elif choice == "5":
        aid = int(input("Enter animal ID: "))
        health = input("Enter new health status: ").title()

        if health not in ["Injured", "Recovering", "Healthy"]:
            print("Invalid health status")
            continue

        cur.execute(
            "UPDATE rescued_animals SET health = ? WHERE id = ?",
            (health, aid)
        )

        conn.commit()

        if cur.rowcount > 0:
            print("Health status updated")

            cur.execute(
                "SELECT * FROM rescued_animals WHERE id = ?",
                (aid,)
            )

            print(cur.fetchone())
        else:
            print("Animal not found")

    # Task 8: Release animal
    elif choice == "6":
        aid = int(input("Enter animal ID: "))

        cur.execute(
            "SELECT health FROM rescued_animals WHERE id = ?",
            (aid,)
        )

        record = cur.fetchone()

        if record is None:
            print("Animal not found")

        elif record[0] == "Healthy":
            cur.execute("""
                UPDATE rescued_animals
                SET release_status = 'Released'
                WHERE id = ?
            """, (aid,))

            conn.commit()
            print("Animal released successfully")

        else:
            print("Animal must be Healthy before release")

    # Task 9: Delete animal
    elif choice == "7":
        aid = int(input("Enter animal ID: "))

        confirm = input("Confirm deletion (yes/no): ")

        if confirm.lower() == "yes":
            cur.execute(
                "DELETE FROM rescued_animals WHERE id = ?",
                (aid,)
            )

            conn.commit()

            if cur.rowcount > 0:
                print("Animal deleted successfully")
            else:
                print("Animal not found")
        else:
            print("Deletion cancelled")

    elif choice == "8":
        conn.close()
        print("Database connection closed")
        break

    else:
        print("Invalid choice")
        