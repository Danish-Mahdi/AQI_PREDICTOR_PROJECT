import pandas as pd
import sqlite3
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(BASE_DIR, "database", "weather.db")

csv_files = ["kaggle_file1.csv", "kaggle_file2.csv"]

dfs = []
for file in csv_files:
    path = os.path.join(DATA_DIR, file)
    df = pd.read_csv(path)

    # Filter Karachi
    df = df[df["city"] == "Karachi"]

    # Rename columns
    df = df.rename(columns={
        "date": "datetime",
        "tavg": "temperature",
        "humidity": "humidity",
        "pressure": "pressure",
        "wspd": "wind_speed",
        "prcp": "rainfall",
        "city": "city",
        "rainfall_intensity": "weather"
    })

    # Select needed columns
    df = df[["datetime","temperature","humidity","pressure","wind_speed","rainfall","weather","city"]]

    # Add source
    df["source"] = "kaggle"

    dfs.append(df)

# Combine CSVs
combined_df = pd.concat(dfs, ignore_index=True)

# Insert into SQLite
conn = sqlite3.connect(DB_PATH)
combined_df.to_sql("weather_data", con=conn, if_exists="append", index=False)
conn.close()

print(f"✅ Kaggle data inserted into DB ({len(combined_df)} rows).")
