# FILE: scraper/weather_scraper.py
# FOLDER: scraper/
# PURPOSE: Scrape Karachi weather from OpenWeatherMap API and store into SQLite database using .env config

import requests
import sqlite3
from datetime import datetime
from dotenv import load_dotenv
import os

# ---------------- LOAD .ENV ----------------
load_dotenv()
API_KEY = os.getenv("API_KEY")
CITY = os.getenv("CITY")

# Absolute DB path to avoid path issues
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "weather.db")

# ---------------- API URL ----------------
URL = f"https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"

# ---------------- API CALL ----------------
response = requests.get(URL)
data = response.json()

# ---------------- CHECK API RESPONSE ----------------
if "main" not in data:
    print("❌ API call failed. Response:")
    print(data)
    exit()

# ---------------- DATA EXTRACT ----------------
now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
temperature = data["main"]["temp"]
humidity = data["main"]["humidity"]
pressure = data["main"]["pressure"]
wind_speed = data["wind"]["speed"]
weather = data["weather"][0]["main"]
rainfall = data.get("rain", {}).get("1h", 0)

# ---------------- DB CONNECT ----------------
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ---------------- CREATE TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS weather_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    datetime TEXT,
    temperature REAL,
    humidity INTEGER,
    pressure INTEGER,
    wind_speed REAL,
    rainfall REAL,
    weather TEXT,
    city TEXT,
    source TEXT
)
""")
conn.commit()

# ---------------- INSERT DATA ----------------
cursor.execute("""
INSERT INTO weather_data
(datetime, temperature, humidity, pressure, wind_speed, rainfall, weather, city, source)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    now,
    temperature,
    humidity,
    pressure,
    wind_speed,
    rainfall,
    weather,
    CITY,
    "api"
))

conn.commit()
conn.close()

print(f"✅ Weather data for {CITY} scraped and stored at {now}")
