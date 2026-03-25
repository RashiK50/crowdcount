import time

import streamlit as st
import sqlite3
import pandas as pd
from database import get_threshold, update_threshold

DB_NAME = "crowd_data.db"

st.set_page_config(layout="wide")
st.title("Crowd Analytics Dashboard")

conn = sqlite3.connect(DB_NAME)
df = pd.read_sql_query("SELECT * FROM crowd_log", conn)
conn.close()

if df.empty:
    st.warning("No data available yet. Run main.py first.")
    st.stop()

latest = df.iloc[-1]

st.subheader("Live System Status")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Live Count", latest["total_count"])
col2.metric("Zone 1", latest["zone1"])
col3.metric("Zone 2", latest["zone2"])
col4.metric("Zone 3", latest["zone3"])
col5.metric("Outside Zones", latest["outside_count"])

st.markdown("---")

st.subheader("⚙ System Configuration")

current_threshold = get_threshold()

new_threshold = st.slider(
    "Zone Overcrowding Threshold",
    min_value=1,
    max_value=20,
    value=current_threshold
)

if new_threshold != current_threshold:
    update_threshold(new_threshold)
    st.success("Threshold updated successfully.")

ZONE_THRESHOLD = get_threshold()

st.markdown("---")

st.subheader("Alert Console")

alerts = []

if latest["zone1"] > ZONE_THRESHOLD:
    alerts.append("Zone 1 is OVERCROWDED!")

if latest["zone2"] > ZONE_THRESHOLD:
    alerts.append("Zone 2 is OVERCROWDED!")

if latest["zone3"] > ZONE_THRESHOLD:
    alerts.append("Zone 3 is OVERCROWDED!")

if alerts:
    for alert in alerts:
        st.error(alert)
else:
    st.success("All zones operating within safe limits.")

st.markdown(f"Last Updated: {latest['timestamp']}")

st.markdown("---")

st.subheader("Total Count Over Time")
st.line_chart(df.set_index("timestamp")["total_count"])

st.subheader("Zone Trends")
st.line_chart(df.set_index("timestamp")[["zone1", "zone2", "zone3"]])

st.subheader("Outside Zone Trend")
st.line_chart(df.set_index("timestamp")["outside_count"])

st.markdown("---")

st.download_button(
    label="Download CSV Report",
    data=df.to_csv(index=False),
    file_name="crowd_data.csv",
    mime="text/csv"
)