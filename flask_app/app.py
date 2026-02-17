from flask import Flask, render_template, request, flash
import pandas as pd
import sqlite3
import pickle
from datetime import datetime, timedelta
import os
import numpy as np

app = Flask(__name__)
app.secret_key = "weather_secret"

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "../database/weather.db")
MODELS_PATH = os.path.join(BASE_DIR, "../models")

# Load models
models = {}
for name in ["linear_regression", "random_forest", "decision_tree"]:
    with open(os.path.join(MODELS_PATH, f"{name}.pkl"), "rb") as f:
        models[name] = pickle.load(f)

# Load data
conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query("SELECT * FROM weather_data", conn)
conn.close()

# Keep numeric columns + datetime; drop bad rows
expected_cols = ['datetime', 'temperature', 'humidity', 'pressure', 'wind_speed', 'rainfall']
for c in expected_cols:
    if c not in df.columns:
        raise ValueError(f"Expected column '{c}' not found in weather_data table.")

df = df[expected_cols].dropna()
df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
df = df.dropna(subset=['datetime']).reset_index(drop=True)

# Feature & target columns
feature_cols = ['humidity', 'pressure', 'wind_speed', 'rainfall']
target_col = 'temperature'

# Prepare arrays for modeling / plotting
X_all = df[feature_cols]
y_all = df[target_col]

# For comparison plot: use only the last N rows (keeps chart responsive)
PLOT_LAST_N = 300
plot_df = df.tail(PLOT_LAST_N).reset_index(drop=True)
plot_labels = plot_df['datetime'].dt.strftime('%Y-%m-%d %H:%M').tolist()
comparison_data = {}
for name, model in models.items():
    # pass DataFrame with column names to avoid sklearn warnings
    preds = model.predict(plot_df[feature_cols])
    comparison_data[name] = preds.tolist()

# actual data (for comparison)
actuals = plot_df[target_col].tolist()

# Compute average daily change for features using recent rows
def compute_avg_daily_change(n=7):
    if len(df) < 2:
        return np.zeros(len(feature_cols))
    recent = df.tail(max(2, n+1)).copy()
    # Sort by datetime ascending to compute diffs
    recent = recent.sort_values('datetime')
    diffs = recent[feature_cols].diff().dropna()
    if len(diffs) == 0:
        return np.zeros(len(feature_cols))
    avg_change = diffs.mean().values  # average change per record (assumes roughly daily or periodic sampling)
    return avg_change

avg_feature_change = compute_avg_daily_change(n=7)  # vector of length 4

# Predict next 3 days using Decision Tree with feature trend applied.
def predict_next3days_from_row(start_row, start_date=None):
    """
    start_row: a pandas Series with feature_cols
    start_date: datetime.date (if None, use today)
    returns list of dicts with date & predicted_temperature
    """
    best_model = models['decision_tree']

    # Use start_date if provided, otherwise today
    if start_date is None:
        current_date = datetime.today()
    else:
        # make it a datetime at midnight
        current_date = datetime.combine(start_date, datetime.min.time())

    # start features as float numpy array
    base_features = start_row[feature_cols].astype(float).values.reshape(1, -1)
    predictions = []

    # We will apply avg_feature_change as per-day increments.
    for i in range(1, 4):
        # feature adjustment: base + avg_change * i
        adj_features = base_features + (avg_feature_change.reshape(1, -1) * i)
        # create DataFrame with proper column names (avoids sklearn warnings)
        X_next_df = pd.DataFrame(adj_features, columns=feature_cols)
        temp_pred = best_model.predict(X_next_df)[0]
        next_day = current_date + timedelta(days=i)
        predictions.append({
            "date": str(next_day.date()),
            "predicted_temperature": round(float(temp_pred), 2)
        })
    return predictions

# Helper: find the row closest to a given date (by absolute time difference)
def find_closest_row_by_date(query_date):
    """
    query_date: datetime.date
    returns: pandas Series (row)
    """
    if len(df) == 0:
        raise RuntimeError("No data available in DB.")
    # compute date difference in absolute seconds
    diffs = (df['datetime'].dt.date - query_date).apply(lambda x: abs(x.days))
    idx = diffs.idxmin()
    return df.loc[idx]

@app.route("/", methods=["GET", "POST"])
def index():
    next3days = None
    next3days_dates = []
    next3days_temps = []
    input_date = None

    if request.method == "POST":
        input_date_str = request.form.get("date", "").strip()
        try:
            input_date = pd.to_datetime(input_date_str).date()
            today = datetime.today().date()
            if input_date > today:
                flash("Invalid date! Please enter today or a past date.", "danger")
            else:
                # find closest row to input_date and use it as start
                start_row = find_closest_row_by_date(input_date)
                next3days = predict_next3days_from_row(start_row, start_date=input_date)
                next3days_dates = [r['date'] for r in next3days]
                next3days_temps = [r['predicted_temperature'] for r in next3days]
        except Exception as e:
            flash("Invalid date format or data error! Use YYYY-MM-DD.", "danger")

    # default: render page, comparison_data prepared earlier
    return render_template(
        "index.html",
        comparison_data=comparison_data,
        comparison_labels=plot_labels,
        actuals=actuals,
        next3days=next3days,
        next3days_dates=next3days_dates,
        next3days_temps=next3days_temps,
        input_date=input_date
    )

if __name__ == "__main__":
    app.run(debug=True)
