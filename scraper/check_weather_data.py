import sqlite3
import pandas as pd

# DB ka path
db_path = r"C:\Users\Mega Point\Desktop\weather project\database\weather.db"

# DB connection
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 1️⃣ DB me available tables check karo
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
tables = [t[0] for t in tables]  # tuple se string nikalna
print("Tables in DB:", tables)

# 2️⃣ Har table ka data pandas DataFrame me print karo
for table in tables:
    print(f"\n--- Data in table: {table} ---")
    df = pd.read_sql(f"SELECT * FROM {table}", conn)
    print(df.head())  # sirf pehle 5 rows print kare
    print(f"Total rows: {len(df)}")

# DB connection close karo
conn.close()
