import streamlit as st
import pandas as pd
import plotly.express as px
import bcrypt
from datetime import datetime, timedelta

# ==========================================================
# PAGE CONFIG
# ==========================================================
st.set_page_config(
    page_title="SEMOS Test Dashboard",
    page_icon="⚡",
    layout="wide"
)

# ==========================================================
# USERS DATABASE (you can modify)
# ==========================================================
USERS = {
    "admin": bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()),
    "moustapha": bcrypt.hashpw("semos2024".encode(), bcrypt.gensalt()),
}

# ==========================================================
# LOGIN FUNCTION
# ==========================================================
def check_login(username, password):
    if username in USERS:
        return bcrypt.checkpw(password.encode(), USERS[username])
    return False


# ==========================================================
# CUSTOM CSS
# ==========================================================
st.markdown("""
<style>
.main {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
}

.login-box {
    background: rgba(255,255,255,0.1);
    padding: 35px;
    border-radius: 15px;
    box-shadow: 0 4px 25px rgba(0,0,0,0.4);
    color: white;
}

.input-label {
    color: white;
    font-size: 18px;
    font-weight: bold;
}

.login-title {
    text-align:center;
    font-size: 36px;
    color: white;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ==========================================================
# LOGIN PAGE UI
# ==========================================================
def login_page():
    st.markdown("<h1 class='login-title'>🔐 SEMOS — Login</h1>", unsafe_allow_html=True)
    st.write("")
    st.write("")

    # Centered login
    col1, col2, col3 = st.columns([1,2,1])

    with col2:
        st.markdown("<div class='login-box'>", unsafe_allow_html=True)

        username = st.text_input("👤 Username", key="login_user")
        password = st.text_input("🔑 Password", type="password", key="login_pass")

        login_btn = st.button("Login")

        st.markdown("</div>", unsafe_allow_html=True)

        if login_btn:
            if check_login(username, password):
                st.session_state.logged = True
                st.session_state.username = username
                st.success("Login successful ✔ Redirecting...")
                st.rerun()
            else:
                st.error("❌ Invalid username or password")


# ==========================================================
# DASHBOARD PAGE
# ==========================================================
def dashboard():

    # --------------------------- TITLE ---------------------------
    st.markdown("<h1 style='text-align:center; color:white;'>🔌 SEMOS — Test Dashboard</h1>", unsafe_allow_html=True)
    st.write("")
    st.sidebar.markdown(f"👤 Logged as **{st.session_state.username}**")
    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

    # --------------------------- DATA ---------------------------
    base_time = datetime.now()
    timestamps = [base_time - timedelta(minutes=5*i) for i in range(20)]
    timestamps = list(reversed(timestamps))

    data = {
        "timestamp": timestamps,
        "voltage":  [4.8, 4.9, 5.0, 5.1, 5.0, 5.2, 5.3, 5.1, 4.9, 5.0, 4.8, 4.7, 4.9, 5.0, 5.1, 5.0, 5.2, 5.1, 5.0, 4.9],
        "current":  [0.5, 0.52, 0.49, 0.51, 0.50, 0.55, 0.60, 0.58, 0.53, 0.52, 0.50, 0.48, 0.47, 0.49, 0.51, 0.52, 0.54, 0.53, 0.52, 0.50],
        "temperature": [25, 25.2, 25.5, 25.7, 26, 26.2, 26.5, 26.7, 27, 27.2, 27.5, 27.8, 28, 28.3, 28.5, 28.7, 29, 29.2, 29.5, 29.7],
        "humidity":    [45, 46, 44, 47, 48, 49, 50, 51, 50, 49, 48, 47, 46, 45, 44, 46, 47, 48, 49, 50],
    }

    data["power"] = [v * i for v, i in zip(data["voltage"], data["current"])]
    df = pd.DataFrame(data)

    latest = df.iloc[-1]

    # --------------------------- CARDS ---------------------------
    col1, col2, col3, col4, col5 = st.columns(5)

    def metric_card(col, label, value):
        col.markdown(f"""
            <div class="metric-card" style="background:rgba(255,255,255,0.1); padding:20px; 
                border-radius:15px; text-align:center; color:white; box-shadow:0 4px 20px rgba(0,0,0,0.3);">
                <div style="font-size:28px; font-weight:bold;">{value}</div>
                <div style="opacity:0.8; font-size:14px;">{label}</div>
            </div>
        """, unsafe_allow_html=True)

    metric_card(col1, "Voltage (V)", f"{latest['voltage']:.2f}")
    metric_card(col2, "Current (A)", f"{latest['current']:.2f}")
    metric_card(col3, "Power (W)", f"{latest['power']:.2f}")
    metric_card(col4, "Temperature (°C)", f"{latest['temperature']:.1f}")
    metric_card(col5, "Humidity (%)", f"{latest['humidity']:.1f}")

    st.markdown("---")

    # --------------------------- TABS ---------------------------
    tab1, tab2 = st.tabs(["📊 Graphiques", "⚠️ Anomalies"])

    with tab1:
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("Voltage (V)")
            fig_v = px.line(df, x="timestamp", y="voltage", markers=True)
            st.plotly_chart(fig_v, use_container_width=True)

            st.subheader("Current (A)")
            fig_i = px.line(df, x="timestamp", y="current", markers=True)
            st.plotly_chart(fig_i, use_container_width=True)

        with c2:
            st.subheader("Power (W)")
            fig_p = px.line(df, x="timestamp", y="power", markers=True)
            st.plotly_chart(fig_p, use_container_width=True)

            st.subheader("Temperature (°C)")
            fig_t = px.line(df, x="timestamp", y="temperature", markers=True)
            st.plotly_chart(fig_t, use_container_width=True)

            st.subheader("Humidity (%)")
            fig_h = px.line(df, x="timestamp", y="humidity", markers=True)
            st.plotly_chart(fig_h, use_container_width=True)

    # --------------------------- ANOMALIES ---------------------------
    def detect_anomalies(df):
        anomalies = []
        for _, row in df.iterrows():
            if row["voltage"] < 3.0 or row["voltage"] > 5.5:
                anomalies.append(("Voltage hors plage", row["timestamp"], row["voltage"]))

            if row["current"] > 2.0:
                anomalies.append(("Courant trop élevé", row["timestamp"], row["current"]))

            if row["temperature"] > 50:
                anomalies.append(("Température élevée", row["timestamp"], row["temperature"]))

            if row["humidity"] < 10 or row["humidity"] > 90:
                anomalies.append(("Humidité anormale", row["timestamp"], row["humidity"]))

        return pd.DataFrame(anomalies, columns=["Problème", "Timestamp", "Valeur"])

    with tab2:
        st.subheader("Liste des anomalies détectées")
        anomalies_df = detect_anomalies(df)

        if anomalies_df.empty:
            st.success("✅ Aucune anomalie détectée.")
        else:
            st.error(f"{len(anomalies_df)} anomalies détectées")
            st.dataframe(anomalies_df, use_container_width=True)


# ==========================================================
# APP ROUTING
# ==========================================================
if "logged" not in st.session_state:
    st.session_state.logged = False

if st.session_state.logged:
    dashboard()
else:
    login_page()
