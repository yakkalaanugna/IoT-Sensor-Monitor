"""
Data Processing with PySpark
Reads raw sensor CSV, cleans data, and adds feature-engineering columns
(rolling average, deviation from mean).
"""

import os
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window


# --- Paths ---
BASE_DIR = os.path.join(os.path.dirname(__file__), "..")
RAW_DATA = os.path.join(BASE_DIR, "data", "raw_sensor_data.csv")
PROCESSED_DATA = os.path.join(BASE_DIR, "data", "processed_sensor_data.csv")


def get_spark():
    """Create a local SparkSession."""
    return (
        SparkSession.builder
        .appName("SensorDataProcessing")
        .master("local[*]")
        .getOrCreate()
    )


def read_raw_data(spark, path=RAW_DATA):
    """Read the raw CSV into a Spark DataFrame."""
    df = spark.read.csv(path, header=True, inferSchema=True)
    print(f"[Processing] Loaded {df.count()} rows from {path}")
    return df


def clean_data(df):
    """Drop rows with nulls and remove duplicates."""
    before = df.count()
    df = df.dropna().dropDuplicates()
    after = df.count()
    print(f"[Processing] Cleaned: {before} -> {after} rows")
    return df


def add_features(df):
    """
    Add rolling averages and deviation columns.
    - rolling_avg_temp   : 10-row rolling mean of temperature
    - temp_deviation     : |temperature - rolling_avg_temp|
    - rolling_avg_vib    : 10-row rolling mean of vibration
    - vib_deviation      : |vibration - rolling_avg_vib|
    """
    window = Window.orderBy("timestamp").rowsBetween(-9, 0)

    df = df.withColumn("rolling_avg_temp", F.round(F.avg("temperature").over(window), 2))
    df = df.withColumn("temp_deviation", F.round(F.abs(F.col("temperature") - F.col("rolling_avg_temp")), 2))

    df = df.withColumn("rolling_avg_vib", F.round(F.avg("vibration").over(window), 2))
    df = df.withColumn("vib_deviation", F.round(F.abs(F.col("vibration") - F.col("rolling_avg_vib")), 2))

    print("[Processing] Added rolling average and deviation features")
    return df


def save_processed(df, path=PROCESSED_DATA):
    """Write processed DataFrame to a single CSV file."""
    # Collect to Pandas for a clean single-file CSV (dataset is small)
    pdf = df.toPandas()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pdf.to_csv(path, index=False)
    print(f"[Processing] Saved processed data -> {path}")
    return path


def run_processing():
    """Full processing pipeline."""
    spark = get_spark()
    try:
        df = read_raw_data(spark)
        df = clean_data(df)
        df = add_features(df)
        save_processed(df)
    finally:
        spark.stop()


# --- Run directly ---
if __name__ == "__main__":
    run_processing()
