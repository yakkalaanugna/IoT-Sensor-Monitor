"""
run_pipeline.py
Master script that runs all pipeline stages in order:
  1. Generate sensor data
  2. Process with PySpark
  3. Detect anomalies
  4. Save to SQLite

After this, launch the dashboard with:
    streamlit run dashboard/app.py
"""

import os
import sys

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_generator.generate_sensor_data import generate_data
from processing.spark_processing import run_processing
from model.anomaly_detector import run_anomaly_detection
from storage.db_storage import run_storage


def main():
    print("=" * 60)
    print("  IoT Sensor Pipeline – Starting")
    print("=" * 60)

    # Step 1 – Generate raw data
    print("\n>>> Step 1: Generating sensor data ...")
    generate_data()

    # Step 2 – Process with PySpark
    print("\n>>> Step 2: Processing data with PySpark ...")
    run_processing()

    # Step 3 – Anomaly detection
    print("\n>>> Step 3: Running anomaly detection ...")
    run_anomaly_detection()

    # Step 4 – Persist to SQLite
    print("\n>>> Step 4: Saving results to SQLite ...")
    run_storage()

    print("\n" + "=" * 60)
    print("  Pipeline complete!")
    print("  Run the dashboard with:")
    print("    streamlit run dashboard/app.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
