"""
Sensor Data Generator
Generates simulated IoT sensor data (temperature, humidity, vibration)
with occasional anomalies (sudden spikes).
"""

import csv
import os
import random
from datetime import datetime, timedelta


# --- Configuration ---
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "raw_sensor_data.csv")
NUM_RECORDS = 1000           # total rows to generate
ANOMALY_CHANCE = 0.05        # 5 % of rows will be anomalies


def generate_normal_reading(timestamp):
    """Return a normal sensor reading as a dict."""
    return {
        "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "temperature": round(random.uniform(20.0, 35.0), 2),
        "humidity": round(random.uniform(30.0, 70.0), 2),
        "vibration": round(random.uniform(0.0, 5.0), 2),
    }


def generate_anomaly_reading(timestamp):
    """Return an anomalous sensor reading (spiked values)."""
    return {
        "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "temperature": round(random.uniform(60.0, 100.0), 2),   # spike
        "humidity": round(random.uniform(80.0, 100.0), 2),
        "vibration": round(random.uniform(10.0, 20.0), 2),      # spike
    }


def generate_data(num_records=NUM_RECORDS, output_file=OUTPUT_FILE):
    """Generate sensor data and write to CSV."""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    start_time = datetime.now() - timedelta(hours=num_records // 60)
    fieldnames = ["timestamp", "temperature", "humidity", "vibration"]

    with open(output_file, mode="w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for i in range(num_records):
            ts = start_time + timedelta(minutes=i)
            if random.random() < ANOMALY_CHANCE:
                row = generate_anomaly_reading(ts)
            else:
                row = generate_normal_reading(ts)
            writer.writerow(row)

    print(f"[DataGenerator] Generated {num_records} records -> {output_file}")
    return output_file


# --- Run directly ---
if __name__ == "__main__":
    generate_data()
