import sqlite3
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.tree import DecisionTreeRegressor
import pickle
import os

# Paths
db_path = r"C:\Users\Mega Point\Desktop\weather project\database\weather.db"
models_path = r"C:\Users\Mega Point\Desktop\weather project\models"
os.makedirs(models_path, exist_ok=True)

# 1️⃣ Load data from SQLite
conn = sqlite3.connect(db_path)
df = pd.read_sql_query("SELECT * FROM weather_data", conn)
conn.close()

# 2️⃣ Preprocess data
# Keep only numeric features and drop rows with missing values
df = df[['temperature', 'humidity', 'pressure', 'wind_speed', 'rainfall']].dropna()

# Features & target
X = df[['humidity', 'pressure', 'wind_speed', 'rainfall']]  # input features
y = df['temperature']  # target

# Split into train/test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 3️⃣ Train models
models = {
    "linear_regression": LinearRegression(),
    "random_forest": RandomForestRegressor(n_estimators=100, random_state=42),
    "decision_tree": DecisionTreeRegressor(random_state=42)
}

for name, model in models.items():
    model.fit(X_train, y_train)
    # Save model
    model_file = os.path.join(models_path, f"{name}.pkl")
    with open(model_file, "wb") as f:
        pickle.dump(model, f)
    print(f"{name} trained and saved at {model_file}")

print("All models trained successfully!")

# 4️⃣ Evaluate models (optional, print scores)
for name, model in models.items():
    score = model.score(X_test, y_test)
    print(f"{name} R^2 score: {score:.4f}")
