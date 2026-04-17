"""
Anomaly Detection using Isolation Forest
Reads processed sensor data, trains an Isolation Forest model,
and flags each row as 'normal' or 'anomaly'.
"""

import os
import pandas as pd
from sklearn.ensemble import IsolationForest


# --- Paths ---
BASE_DIR = os.path.join(os.path.dirname(__file__), "..")
PROCESSED_DATA = os.path.join(BASE_DIR, "data", "processed_sensor_data.csv")
ANOMALY_OUTPUT = os.path.join(BASE_DIR, "data", "anomaly_results.csv")

# Features used by the model
FEATURE_COLS = ["temperature", "humidity", "vibration", "temp_deviation", "vib_deviation"]


def load_data(path=PROCESSED_DATA):
    """Load processed CSV into a Pandas DataFrame."""
    df = pd.read_csv(path)
    print(f"[Model] Loaded {len(df)} rows from {path}")
    return df


def train_and_predict(df, contamination=0.05):
    """
    Train an Isolation Forest and add an 'anomaly' column.
    contamination: expected proportion of anomalies (matches our 5 % injection rate).
    Returns the DataFrame with a new 'anomaly' column ('normal' / 'anomaly').
    """
    model = IsolationForest(
        n_estimators=100,
        contamination=contamination,
        random_state=42,
    )

    X = df[FEATURE_COLS]
    df = df.copy()
    predictions = model.fit_predict(X)  # 1 = normal, -1 = anomaly
    df["anomaly"] = ["anomaly" if p == -1 else "normal" for p in predictions]

    n_anomalies = (df["anomaly"] == "anomaly").sum()
    print(f"[Model] Detected {n_anomalies} anomalies out of {len(df)} rows")
    return df


def save_results(df, path=ANOMALY_OUTPUT):
    """Save the results (with anomaly flags) to CSV."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"[Model] Saved anomaly results -> {path}")
    return path


def run_anomaly_detection():
    """Full anomaly-detection pipeline."""
    df = load_data()
    df = train_and_predict(df)
    save_results(df)
    return df


# --- Run directly ---
if __name__ == "__main__":
    run_anomaly_detection()
