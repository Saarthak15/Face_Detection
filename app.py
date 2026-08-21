# app.py
"""
Streamlit frontend for Smart Attendance
- Auto-refreshes to show latest Attendance_DD-MM-YYYY.csv
- Safe handling when file is missing
- Shows full table, unique attendees, last-updated time and download button
"""

import streamlit as st
import pandas as pd
import time
from datetime import datetime
from pathlib import Path
from io import StringIO

# Optional: pip install streamlit-autorefresh
try:
    from streamlit_autorefresh import st_autorefresh
    AUTOREFRESH_AVAILABLE = True
except Exception:
    AUTOREFRESH_AVAILABLE = False

st.set_page_config(page_title="Smart Attendance", layout="wide")

st.title("📋 Smart Attendance Dashboard")

# Sidebar controls
st.sidebar.header("Settings")
refresh_interval_ms = st.sidebar.number_input(
    "Auto-refresh interval (milliseconds)", min_value=500, max_value=60000, value=2000, step=500
)
limit = st.sidebar.number_input("Auto-refresh limit (calls)", min_value=1, max_value=100000, value=100, step=1)
show_unique_only = st.sidebar.checkbox("Show only unique attendees (no duplicates)", value=False)

if AUTOREFRESH_AVAILABLE:
    count = st_autorefresh(interval=refresh_interval_ms, limit=limit, key="attendance_autorefresh")
else:
    # fallback: small client-side timer using time-based key to force rerun
    count = int(time.time() // (refresh_interval_ms / 1000 + 0.001))

# Compute today's CSV path
now = datetime.now()
date_str = now.strftime("%d-%m-%Y")
csv_path = Path(f"Attendance/Attendance_{date_str}.csv")

st.markdown(f"**Date:** {date_str}")
st.write("Auto-refresh tick:", count)

if not csv_path.exists():
    st.warning(f"No attendance file found for today: `{csv_path}`.")
    st.info("Run the attendance script and press 'o' to mark attendance, then refresh (or wait for auto-refresh).")
    st.stop()

# Read CSV safely
@st.cache_data(ttl=5)
def load_attendance(path: Path):
    try:
        df = pd.read_csv(path)
        # ensure expected columns exist
        if "NAME" not in df.columns or "TIME" not in df.columns:
            # Try to handle different headers or extra index column
            df = pd.read_csv(path, header=0)
        # Normalize TIME column (if possible)
        if "TIME" in df.columns:
            # Replace stray '-' in time formatting like "HH:MM-SS" -> "HH:MM:SS"
            df["TIME"] = df["TIME"].astype(str).str.replace("-", ":", regex=False)
        return df
    except Exception as e:
        raise RuntimeError(f"Failed to read {path}: {e}")

try:
    df = load_attendance(csv_path)
except Exception as e:
    st.error(str(e))
    st.stop()

# UI: left column table, right column stats
left, right = st.columns([3, 1])

with left:
    st.subheader("Attendance Table")
    if show_unique_only:
        # keep first occurrence for each name
        df_display = df.drop_duplicates(subset=["NAME"], keep="first").reset_index(drop=True)
    else:
        df_display = df.copy().reset_index(drop=True)

    # Make TIME values show nicely
    if "TIME" in df_display.columns:
        st.dataframe(df_display.style.highlight_max(subset=["TIME"], axis=0), use_container_width=True)
    else:
        st.dataframe(df_display, use_container_width=True)

    # Download button
    csv_buf = df.to_csv(index=False)
    st.download_button(
        label="Download CSV (today)",
        data=csv_buf,
        file_name=f"Attendance_{date_str}.csv",
        mime="text/csv"
    )

with right:
    st.subheader("Summary")
    total_marks = len(df)
    unique_people = df["NAME"].nunique() if "NAME" in df.columns else 0
    last_time = df["TIME"].iloc[-1] if ("TIME" in df.columns and len(df["TIME"]) > 0) else "N/A"

    st.metric("Total Marks Today", total_marks)
    st.metric("Unique People", unique_people)
    st.markdown(f"**Last recorded:** `{last_time}`")

    st.write("---")
    st.subheader("Quick Actions")
    if st.button("Refresh now"):
        st.experimental_rerun()

# Optional small preview of uniques
st.write("")
st.subheader("Unique Attendees (first mark)")
if "NAME" in df.columns:
    uniques = df.drop_duplicates(subset=["NAME"], keep="first")[["NAME", "TIME"]].reset_index(drop=True)
    st.table(uniques)
else:
    st.info("No NAME column found in CSV.")

# Footer
st.write("")
st.caption("Tip: Press 'o' in your recognition window to mark attendance. This dashboard auto-refreshes to show the latest file.")
