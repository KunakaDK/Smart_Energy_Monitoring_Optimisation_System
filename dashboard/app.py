import contextlib
import os
import sqlite3
from pathlib import Path

import bcrypt
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_autorefresh import st_autorefresh

# ==========================================================
# CONFIG
# ==========================================================
st.set_page_config(page_title="SEMOS IoT Dashboard", page_icon="⚡", layout="wide")
# One SQLite database holds both the users table and the pipeline's sensor_data table.
DB_PATH = os.getenv(
    "SEMOS_DB_PATH",
    str(Path(__file__).resolve().parent.parent / "pipeline" / "data" / "energy.db"),
)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password_hash TEXT
)
""")

# Create the admin account from the environment on first run (no default password).
admin_password = os.getenv("SEMOS_ADMIN_PASSWORD")
if admin_password:
    with contextlib.suppress(sqlite3.IntegrityError):  # admin already exists
        cursor.execute(
            "INSERT INTO users(username, password_hash) VALUES (?, ?)",
            ("admin", bcrypt.hashpw(admin_password.encode(), bcrypt.gensalt()).decode()),
        )

conn.commit()
conn.close()


# ==========================================================
# LOAD SENSOR DATA
# ==========================================================
def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM sensor_data ORDER BY timestamp DESC LIMIT 300", conn)
    conn.close()

    if df.empty:
        return df

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["time_str"] = df["timestamp"].dt.strftime("%H:%M:%S")
    df["time_full"] = df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df["power"] = df["voltage"] * df["current"]
    return df


# ==========================================================
# USER LOGIN USING DATABASE
# ==========================================================
def check_login(username, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return False

    stored_hash = row[0].encode()
    return bcrypt.checkpw(password.encode(), stored_hash)


def login_page():
    st.markdown("<h1 style='text-align:center;'>🔐 Login</h1>", unsafe_allow_html=True)

    _, col2, _ = st.columns([1, 2, 1])
    with col2:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login_btn = st.button("Login")

        if login_btn:
            if check_login(username, password):
                st.session_state.logged = True
                st.session_state.username = username
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("❌ Invalid username or password")


# ==========================================================
# MAIN DASHBOARD
# ==========================================================
def dashboard():
    st_autorefresh(interval=4000, key="refresh")

    st.markdown(
        "<h1 style='text-align:center;'>⚡ SEMOS — IoT Dashboard</h1>", unsafe_allow_html=True
    )
    st.sidebar.success(f"Logged in as {st.session_state.username}")

    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

    df = load_data()
    if df.empty:
        st.warning("⚠ No sensor data found.")
        return

    latest = df.iloc[0]

    # METRICS
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Voltage", f"{latest['voltage']:.2f} V")
    c2.metric("Current", f"{latest['current']:.2f} A")
    c3.metric("Power", f"{latest['power']:.2f} W")
    c4.metric("Temp", f"{latest['temperature']:.1f} °C")
    c5.metric("Humidity", f"{latest['humidity']:.1f} %")

    st.markdown("---")

    # TABS
    tab1, tab2 = st.tabs(["📊 Graphs", "⚠ Anomalies"])

    # GRAPHS
    with tab1:
        g1, g2 = st.columns(2)

        with g1:
            st.subheader("Voltage")
            st.plotly_chart(px.line(df, x="time_str", y="voltage"), use_container_width=True)

            st.subheader("Current")
            st.plotly_chart(px.line(df, x="time_str", y="current"), use_container_width=True)

        with g2:
            st.subheader("Power")
            st.plotly_chart(px.line(df, x="time_str", y="power"), use_container_width=True)

            st.subheader("Temperature")
            st.plotly_chart(px.line(df, x="time_str", y="temperature"), use_container_width=True)

            st.subheader("Humidity")
            st.plotly_chart(px.line(df, x="time_str", y="humidity"), use_container_width=True)

    # ANOMALIES
    with tab2:
        anomalies = []

        for _, r in df.iterrows():
            if r["voltage"] < 2.9 or r["voltage"] > 5.5:
                anomalies.append(("Voltage out of range", r["time_full"], r["voltage"]))
            if r["current"] > 2:
                anomalies.append(("High current", r["time_full"], r["current"]))
            if r["temperature"] > 50:
                anomalies.append(("High temperature", r["time_full"], r["temperature"]))
            if r["humidity"] < 10 or r["humidity"] > 90:
                anomalies.append(("Humidity abnormal", r["time_full"], r["humidity"]))

        if anomalies:
            st.error(f"⚠ {len(anomalies)} anomalies found")
            st.dataframe(pd.DataFrame(anomalies, columns=["Issue", "Timestamp", "Value"]))
        else:
            st.success("✅ No anomalies detected")

    st.markdown("### 📄 Raw Data (Clean Format)")
    st.dataframe(
        df[["time_full", "voltage", "current", "power", "temperature", "humidity"]],
        use_container_width=True,
    )


# ==========================================================
# ROUTING
# ==========================================================
if "logged" not in st.session_state:
    st.session_state.logged = False

if st.session_state.logged:
    dashboard()
else:
    login_page()
