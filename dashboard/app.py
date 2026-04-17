"""
Streamlit Dashboard
Shows sensor values, highlights anomalies, and plots temperature over time.
Supports auto-refresh to simulate live monitoring.
"""

import os
import sys
import time

import pandas as pd
import streamlit as st
import plotly.express as px

# ---------------------------------------------------------------------------
# Path setup – allow running from anywhere
# ---------------------------------------------------------------------------
BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA_DIR = os.path.join(BASE_DIR, "data")
ANOMALY_CSV = os.path.join(DATA_DIR, "anomaly_results.csv")
DB_PATH = os.path.join(DATA_DIR, "sensor_data.db")

# Add project root so we can import sibling packages
sys.path.insert(0, BASE_DIR)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(page_title="IoT Sensor Monitor", page_icon="📡", layout="wide")
st.title("📡 Real-Time Sensor Monitoring & Anomaly Detection")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

@st.cache_data(ttl=10)  # refresh cache every 10 seconds
def load_data():
    """Load anomaly results – prefer SQLite, fall back to CSV."""
    if os.path.exists(DB_PATH):
        import sqlite3
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql("SELECT * FROM sensor_readings", conn)
        conn.close()
    elif os.path.exists(ANOMALY_CSV):
        df = pd.read_csv(ANOMALY_CSV)
    else:
        st.error("No data found. Run the pipeline first (see README).")
        st.stop()

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def color_anomaly(val):
    """Highlight anomaly cells in red."""
    return "background-color: #ff4b4b; color: white" if val == "anomaly" else ""

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
df = load_data()

# ---------------------------------------------------------------------------
# Sidebar – filters
# ---------------------------------------------------------------------------
st.sidebar.header("Filters")
show_anomalies_only = st.sidebar.checkbox("Show anomalies only")
n_rows = st.sidebar.slider("Rows to display", 10, len(df), min(100, len(df)))

if show_anomalies_only:
    filtered = df[df["anomaly"] == "anomaly"].tail(n_rows)
else:
    filtered = df.tail(n_rows)

# ---------------------------------------------------------------------------
# KPI cards
# ---------------------------------------------------------------------------
total = len(df)
anomalies = (df["anomaly"] == "anomaly").sum()
normal = total - anomalies

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Readings", total)
col2.metric("Normal", normal)
col3.metric("Anomalies", anomalies, delta=f"{anomalies/total*100:.1f}%", delta_color="inverse")
col4.metric("Latest Timestamp", df["timestamp"].max().strftime("%Y-%m-%d %H:%M"))

# ---------------------------------------------------------------------------
# Temperature vs Time (with anomaly highlights)
# ---------------------------------------------------------------------------
st.subheader("🌡️ Temperature over Time")
fig_temp = px.scatter(
    filtered,
    x="timestamp",
    y="temperature",
    color="anomaly",
    color_discrete_map={"normal": "#636EFA", "anomaly": "#EF553B"},
    title="Temperature Readings",
    labels={"temperature": "Temperature (°C)", "timestamp": "Time"},
)
fig_temp.update_layout(height=400)
st.plotly_chart(fig_temp, use_container_width=True)

# ---------------------------------------------------------------------------
# Vibration vs Time
# ---------------------------------------------------------------------------
st.subheader("📳 Vibration over Time")
fig_vib = px.scatter(
    filtered,
    x="timestamp",
    y="vibration",
    color="anomaly",
    color_discrete_map={"normal": "#636EFA", "anomaly": "#EF553B"},
    title="Vibration Readings",
    labels={"vibration": "Vibration", "timestamp": "Time"},
)
fig_vib.update_layout(height=400)
st.plotly_chart(fig_vib, use_container_width=True)

# ---------------------------------------------------------------------------
# Humidity over Time
# ---------------------------------------------------------------------------
st.subheader("💧 Humidity over Time")
fig_hum = px.line(
    filtered,
    x="timestamp",
    y="humidity",
    title="Humidity Readings",
    labels={"humidity": "Humidity (%)", "timestamp": "Time"},
)
fig_hum.update_layout(height=350)
st.plotly_chart(fig_hum, use_container_width=True)

# ---------------------------------------------------------------------------
# Data table with highlighted anomalies
# ---------------------------------------------------------------------------
st.subheader("📋 Sensor Data Table")
st.dataframe(
    filtered.style.applymap(color_anomaly, subset=["anomaly"]),
    use_container_width=True,
    height=400,
)

# ---------------------------------------------------------------------------
# Auto-refresh toggle
# ---------------------------------------------------------------------------
st.sidebar.markdown("---")
auto_refresh = st.sidebar.checkbox("Auto-refresh every 15 s")
if auto_refresh:
    time.sleep(15)
    st.rerun()
