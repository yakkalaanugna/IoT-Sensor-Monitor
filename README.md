# 📡 Real-Time Sensor Monitoring & Anomaly Detection System

A beginner-friendly, end-to-end IoT data pipeline built with Python.  
It simulates sensor data, processes it with PySpark, detects anomalies with
Isolation Forest, stores results in SQLite, and visualizes everything on a
Streamlit dashboard.

---

## Project Structure

```
iot data pipeline/
│
├── data_generator/
│   └── generate_sensor_data.py   # Simulates temperature, humidity, vibration
│
├── processing/
│   └── spark_processing.py       # PySpark cleaning & feature engineering
│
├── model/
│   └── anomaly_detector.py       # Isolation Forest anomaly detection
│
├── storage/
│   └── db_storage.py             # SQLite persistence
│
├── dashboard/
│   └── app.py                    # Streamlit real-time dashboard
│
├── data/                         # Generated at runtime (CSV + SQLite)
├── run_pipeline.py               # One-click master script
├── requirements.txt
└── README.md
```

---

## Prerequisites

| Tool   | Version |
|--------|---------|
| Python | 3.9+    |
| Java   | 8 or 11 (required by PySpark) |

> **Tip:** Check Java with `java -version`. If missing, install [Adoptium JDK 11](https://adoptium.net/).

---

## Setup

```bash
# 1. Create a virtual environment (recommended)
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt
```

---

## How to Run

### Option A – Run the full pipeline in one command

```bash
python run_pipeline.py
```

This will:
1. Generate 1 000 simulated sensor readings (`data/raw_sensor_data.csv`)
2. Process & add features with PySpark (`data/processed_sensor_data.csv`)
3. Run Isolation Forest anomaly detection (`data/anomaly_results.csv`)
4. Save everything to SQLite (`data/sensor_data.db`)

### Option B – Run each step individually

```bash
# Step 1: Generate data
python -m data_generator.generate_sensor_data

# Step 2: Process with PySpark
python -m processing.spark_processing

# Step 3: Detect anomalies
python -m model.anomaly_detector

# Step 4: Save to SQLite
python -m storage.db_storage
```

### Launch the Dashboard

```bash
streamlit run dashboard/app.py
```

Open **http://localhost:8501** in your browser.

---

## What Each Module Does

### 1. Data Generator (`data_generator/generate_sensor_data.py`)
- Generates CSV with columns: `timestamp`, `temperature`, `humidity`, `vibration`
- **5 %** of rows are injected anomalies (temperature 60-100 °C, vibration 10-20)
- Normal range: temperature 20-35 °C, humidity 30-70 %, vibration 0-5

### 2. Processing (`processing/spark_processing.py`)
- Reads raw CSV using PySpark
- Drops nulls and duplicates
- Adds **rolling 10-row averages** for temperature and vibration
- Adds **deviation** columns (distance from rolling average)

### 3. Anomaly Detection (`model/anomaly_detector.py`)
- Uses **scikit-learn Isolation Forest**
- Features: temperature, humidity, vibration, temp_deviation, vib_deviation
- Outputs an `anomaly` column: `"normal"` or `"anomaly"`

### 4. Storage (`storage/db_storage.py`)
- Persists results to a SQLite database (`sensor_data.db`)
- Also keeps CSV exports in the `data/` folder

### 5. Dashboard (`dashboard/app.py`)
- **KPI cards**: total readings, normal/anomaly counts
- **Temperature vs Time** scatter plot (anomalies in red)
- **Vibration vs Time** scatter plot
- **Humidity vs Time** line chart
- **Data table** with highlighted anomaly rows
- **Auto-refresh** toggle for simulated live monitoring

---

## Simulating Real-Time Updates

To simulate live data arriving:

1. Open a terminal and start the dashboard: `streamlit run dashboard/app.py`
2. Enable the **Auto-refresh every 15 s** checkbox in the sidebar.
3. In another terminal, re-run `python run_pipeline.py` — the dashboard
   will pick up the new data on the next refresh cycle.

---

## Technologies Used

| Component        | Technology            |
|------------------|-----------------------|
| Data Generation  | Python `csv`, `random`|
| Processing       | PySpark               |
| Anomaly Detection| scikit-learn (Isolation Forest) |
| Storage          | SQLite, CSV           |
| Dashboard        | Streamlit, Plotly     |

---

## License

This project is for educational purposes. Feel free to use and modify it.
