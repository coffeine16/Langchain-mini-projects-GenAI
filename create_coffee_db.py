import sqlite3
import os

DB_FILE = "coffee_shop.db"
SQL_FILE = "data_coffee.sql"

# Delete old DB if it exists
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)

# Connect to the database
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# --- Create Table Schemas (inferred from INSERT statements) ---
try:
    cursor.execute("""
    CREATE TABLE Products (
        ProductID INTEGER PRIMARY KEY AUTOINCREMENT,
        Name TEXT,
        Price REAL,
        CoffeeOrigin TEXT
    );""")

    cursor.execute("""
    CREATE TABLE Customers (
        CustomerID INTEGER PRIMARY KEY AUTOINCREMENT,
        First_Name TEXT,
        Last_Name TEXT,
        Gender TEXT,
        ContactNumber TEXT
    );""")

    cursor.execute("""
    CREATE TABLE Orders (
        OrderID INTEGER PRIMARY KEY AUTOINCREMENT,
        ProductID INTEGER,
        CustomerID INTEGER,
        Date_Time TEXT,
        FOREIGN KEY (ProductID) REFERENCES Products (ProductID),
        FOREIGN KEY (CustomerID) REFERENCES Customers (CustomerID)
    );""")

    print("Tables created successfully.")

    # Read and execute the INSERT statements from the SQL file
    with open(SQL_FILE, 'r') as f:
        sql_script = f.read()
    
    cursor.executescript(sql_script)
    print("Data inserted successfully.")

except Exception as e:
    print(f"An error occurred during table creation or data insertion: {e}")

finally:
    conn.commit()
    conn.close()
    print(f"Database '{DB_FILE}' process finished.")