import streamlit as st
import numpy as np
import pandas as pd
import joblib
import json
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
from datetime import datetime

# ── Paths ────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "best_model.pkl"
SCALER_PATH = ROOT / "models" / "scaler.pkl"
DATA_PATH = ROOT / "data" / "processed" / "final_ready_data.csv"
SENSOR_LOG = ROOT / "data" / "sensor_log.json"
CSS_PATH = Path(__file__).resolve().parent / "style.css"

# ── Page Config ──────────────────────────────────────────
st.set_page_config(page_title="Smart Irrigation", page_icon="🌾", layout="wide", initial_sidebar_state="collapsed")

# ── Load Fonts (non-blocking) ─────────────────────────────
st.markdown(
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800'
    '&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">',
    unsafe_allow_html=True
)

# ── Load CSS ─────────────────────────────────────────────
with open(CSS_PATH) as f:
    st.markdown("<style>" + f.read() + "</style>", unsafe_allow_html=True)

# ── Colors ───────────────────────────────────────────────
GREEN, BLUE, AMBER, PURPLE, RED, CYAN = "#10b981", "#3b82f6", "#f59e0b", "#8b5cf6", "#ef4444", "#06b6d4"

# ── Plotly defaults ──────────────────────────────────────
PL = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#94a3b8"),
    margin=dict(l=20, r=20, t=40, b=20),
    xaxis=dict(gridcolor="rgba(255,255,255,0.04)", zerolinecolor="rgba(255,255,255,0.06)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.04)", zerolinecolor="rgba(255,255,255,0.06)"),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
    hoverlabel=dict(bgcolor="#1e293b", font_size=12, font_family="Inter"),
)

def pl(**kw):
    m = {**PL}; m.update(kw); return m


# ── Load resources ───────────────────────────────────────
@st.cache_resource
def load_model():
    return joblib.load(str(MODEL_PATH))

@st.cache_resource
def load_scaler():
    return joblib.load(str(SCALER_PATH))

@st.cache_data
def load_data():
    return pd.read_csv(str(DATA_PATH), parse_dates=["Date"])

@st.cache_data
def get_weekly_data(_df):
    """Resample to weekly averages for faster chart rendering."""
    d = _df.set_index("Date")[['Avg_Temperature','Avg_Humidity','Avg_Rainfall','Avg_Soil_Moisture','Irrigation']]
    return d.resample('W').mean().reset_index()

model = load_model()
scaler = load_scaler()
data = load_data()
data_weekly = get_weekly_data(data)

FEATURES = ['Avg_Temperature', 'Avg_Humidity', 'Avg_Rainfall', 'Avg_Soil_Moisture']


# ── Gauge helper ─────────────────────────────────────────
def gauge(value, title, lo, hi, color, suffix=""):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value,
        number=dict(suffix=suffix, font=dict(size=32, color="#f1f5f9", family="JetBrains Mono")),
        title=dict(text=title, font=dict(size=12, color="#94a3b8")),
        gauge=dict(
            axis=dict(range=[lo, hi], tickcolor="#475569"),
            bar=dict(color=color, thickness=0.75), bgcolor="rgba(255,255,255,0.03)", borderwidth=0,
            steps=[
                dict(range=[lo, lo+(hi-lo)*0.33], color="rgba(255,255,255,0.02)"),
                dict(range=[lo+(hi-lo)*0.33, lo+(hi-lo)*0.66], color="rgba(255,255,255,0.04)"),
                dict(range=[lo+(hi-lo)*0.66, hi], color="rgba(255,255,255,0.06)"),
            ],
        ),
    ))
    fig.update_layout(height=190, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter", color="#94a3b8"), margin=dict(l=20,r=20,t=40,b=10))
    return fig


# ══════════════════════════════════════════════════════════
# NAVBAR
# ══════════════════════════════════════════════════════════
if "page" not in st.session_state:
    st.session_state.page = "🏠 Dashboard"

PAGES = ["🏠 Dashboard", "📡 Live Data", "🔮 Predict", "📊 Explorer", "🧠 Insights"]

st.markdown(f"""
<div class="navbar">
    <div class="navbar-brand">
        <span class="navbar-brand-icon">🌾</span>
        <div>
            <div class="navbar-brand-text">Smart Agriculture</div>
            <div class="navbar-brand-sub">Irrigation Intelligence System</div>
        </div>
    </div>
    <div>
        <span class="chip" style="background:rgba(16,185,129,0.08); border-color:rgba(16,185,129,0.2); color:#10b981;">
            {len(data):,} observations
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

def nav_click(selected):
    st.session_state.page = selected

cols = st.columns(len(PAGES))
for i, p in enumerate(PAGES):
    with cols[i]:
        active = st.session_state.page == p
        st.button(p, key=f"n{i}", use_container_width=True,
                  type="primary" if active else "secondary",
                  on_click=nav_click, args=(p,))

page = st.session_state.page


# ══════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════
if page == "🏠 Dashboard":
    st.markdown("""
    <div class="hero">
        <h1>Smart Irrigation Dashboard</h1>
        <p>AI-powered irrigation decisions for small-scale farming in Nepal.
           Monitor environmental conditions and get real-time predictions.</p>
    </div>""", unsafe_allow_html=True)

    # KPIs
    avg_t, avg_h, avg_r, avg_s = [data[c].mean() for c in FEATURES]
    irr_rate = data["Irrigation"].mean() * 100

    c1, c2, c3, c4, c5 = st.columns(5)
    for col, cls, icon, val, fmt, lbl in [
        (c1, "g", "🌡️", avg_t,   f"{avg_t:.1f}°",       "Avg Temperature"),
        (c2, "b", "💧", avg_h,   f"{avg_h:.1f}%",       "Avg Humidity"),
        (c3, "a", "🌧️", avg_r,   f"{avg_r:.1f}",        "Avg Rainfall (mm)"),
        (c4, "p", "🌱", avg_s,   f"{avg_s:.1f}%",       "Avg Soil Moisture"),
        (c5, "g", "💦", irr_rate, f"{irr_rate:.0f}%",    "Irrigation Rate"),
    ]:
        with col:
            st.markdown(f'<div class="mc {cls}"><div class="icon">{icon}</div><div class="val">{fmt}</div><div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# PAGE: LIVE DATA
# ══════════════════════════════════════════════════════════
elif page == "📡 Live Data":
    st.markdown("""
    <div class="hero" style="padding:32px 40px;">
        <h1 style="font-size:1.8rem;">📡 Live Sensor Data</h1>
        <p>Real-time sensor readings from ESP32 via Flask API. Data updates automatically when ESP32 sends new readings.</p>
    </div>""", unsafe_allow_html=True)

    if SENSOR_LOG.exists():
        try:
            with open(SENSOR_LOG, "r") as f:
                readings = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            readings = []
    else:
        readings = []

    if readings:
        latest = readings[-1]
        sd = latest.get("sensor_data", latest)
        irr = latest["irrigation"]

        # Latest reading cards
        st.markdown('<div class="sh">📊 Latest Reading</div>', unsafe_allow_html=True)
        lc1, lc2, lc3, lc4 = st.columns(4)
        with lc1:
            st.markdown(f'<div class="mc g"><div class="icon">🌡️</div><div class="val">{sd.get("temperature", 0):.1f}°</div><div class="lbl">Temperature</div></div>', unsafe_allow_html=True)
        with lc2:
            st.markdown(f'<div class="mc b"><div class="icon">💧</div><div class="val">{sd.get("humidity", 0):.1f}%</div><div class="lbl">Humidity</div></div>', unsafe_allow_html=True)
        with lc3:
            st.markdown(f'<div class="mc a"><div class="icon">🌧️</div><div class="val">{sd.get("rainfall", 0):.1f}</div><div class="lbl">Rainfall (mm)</div></div>', unsafe_allow_html=True)
        with lc4:
            st.markdown(f'<div class="mc p"><div class="icon">🌱</div><div class="val">{sd.get("soil_moisture", 0):.1f}%</div><div class="lbl">Soil Moisture</div></div>', unsafe_allow_html=True)

        # Prediction result
        if irr == 1:
            st.markdown('<div class="res yes" style="margin-top:16px; padding:20px;"><div class="rt">💧 Irrigation Needed</div><div class="rs">ESP32 sensor data indicates irrigation is required.</div></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="res no" style="margin-top:16px; padding:20px;"><div class="rt">✅ No Irrigation Needed</div><div class="rs">ESP32 sensor data indicates conditions are sufficient.</div></div>', unsafe_allow_html=True)

        conf = latest.get("confidence")
        conf_txt = f" &nbsp;·&nbsp; Confidence: {conf:.1f}%" if conf else ""
        st.markdown(f'<p style="color:#64748b; font-size:0.8rem; margin-top:8px;">Last reading: {latest["timestamp"]}{conf_txt} &nbsp;·&nbsp; {len(readings)} total readings</p>', unsafe_allow_html=True)

        # Recent readings table
        if len(readings) > 1:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="sh">📋 Recent Readings</div>', unsafe_allow_html=True)
            recent = readings[-15:][::-1]
            table_data = []
            for r in recent:
                s = r.get("sensor_data", r)
                table_data.append({
                    "Time": r["timestamp"],
                    "Temp (°C)": s.get("temperature", "—"),
                    "Humidity (%)": s.get("humidity", "—"),
                    "Rain (mm)": s.get("rainfall", "—"),
                    "Soil (%)": s.get("soil_moisture", "—"),
                    "Prediction": "💧 YES" if r["irrigation"] == 1 else "✅ NO",
                    "Confidence": f"{r['confidence']:.1f}%" if r.get('confidence') else "—",
                })
            st.dataframe(pd.DataFrame(table_data), use_container_width=True, hide_index=True)
    else:
        st.markdown("""
        <div class="gc" style="text-align:center; padding:40px;">
            <div style="font-size:2.5rem; margin-bottom:12px;">📡</div>
            <div style="color:#f1f5f9; font-size:1.1rem; font-weight:600;">No Sensor Data Yet</div>
            <div style="color:#94a3b8; font-size:0.85rem; margin-top:6px;">
                Start the Flask API server and ESP32 simulation to see live data here.
            </div>
            <div style="color:#64748b; font-size:0.75rem; margin-top:12px; font-family:'JetBrains Mono',monospace;">
                python api/server.py
            </div>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE: PREDICT
# ══════════════════════════════════════════════════════════
elif page == "🔮 Predict":
    st.markdown("""
    <div class="hero" style="padding:32px 40px;">
        <h1 style="font-size:1.8rem;">🔮 Irrigation Prediction Engine</h1>
        <p>Adjust the environmental parameters below. The AI model predicts in real-time whether irrigation is needed.</p>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="sh">⚙️ Environmental Parameters</div>', unsafe_allow_html=True)

    p1, p2, p3, p4 = st.columns(4, gap="medium")
    with p1:
        st.markdown('<div class="mc g" style="padding:14px 12px 8px;"><div class="icon">🌡️</div><div class="lbl" style="margin-top:0;">Temperature</div></div>', unsafe_allow_html=True)
        temperature = st.slider("Temperature (°C)", 0.0, 50.0, 25.0, 0.5, key="t", label_visibility="collapsed")
        temperature = st.number_input("Enter exact °C", min_value=0.0, max_value=50.0, value=temperature, step=0.5, key="t_input")
    with p2:
        st.markdown('<div class="mc b" style="padding:14px 12px 8px;"><div class="icon">💧</div><div class="lbl" style="margin-top:0;">Humidity</div></div>', unsafe_allow_html=True)
        humidity = st.slider("Humidity (%)", 0.0, 100.0, 65.0, 0.5, key="h", label_visibility="collapsed")
        humidity = st.number_input("Enter exact %", min_value=0.0, max_value=100.0, value=humidity, step=0.5, key="h_input")
    with p3:
        st.markdown('<div class="mc a" style="padding:14px 12px 8px;"><div class="icon">🌧️</div><div class="lbl" style="margin-top:0;">Rainfall</div></div>', unsafe_allow_html=True)
        rainfall = st.slider("Rainfall (mm)", 0.0, 100.0, 0.0, 0.1, key="r", label_visibility="collapsed")
        rainfall = st.number_input("Enter exact mm", min_value=0.0, max_value=100.0, value=rainfall, step=0.1, key="r_input")
    with p4:
        st.markdown('<div class="mc p" style="padding:14px 12px 8px;"><div class="icon">🌱</div><div class="lbl" style="margin-top:0;">Soil Moisture</div></div>', unsafe_allow_html=True)
        soil_moisture = st.slider("Soil Moisture (%)", 0.0, 50.0, 20.0, 0.5, key="s", label_visibility="collapsed")
        soil_moisture = st.number_input("Enter exact %", min_value=0.0, max_value=50.0, value=soil_moisture, step=0.5, key="s_input")

    st.markdown("<br>", unsafe_allow_html=True)

    # Predict — exact feature order as training: [Avg_Temperature, Avg_Humidity, Avg_Rainfall, Avg_Soil_Moisture]
    input_df = pd.DataFrame([[temperature, humidity, rainfall, soil_moisture]], columns=FEATURES)
    prediction = model.predict(input_df)[0]
    try:
        proba = model.predict_proba(input_df)[0]
        confidence = proba[prediction] * 100
    except Exception:
        confidence = None

    # Result card
    if prediction == 1:
        icon, title, sub, cls = "💧", "Irrigation Needed", "Conditions suggest your field needs irrigation for optimal crop health.", "yes"
        conf_color = GREEN
    else:
        icon, title, sub, cls = "✅", "No Irrigation Needed", "Current moisture and weather conditions are sufficient.", "no"
        conf_color = AMBER

    conf_html = f'<div style="margin-top:10px;font-size:0.85rem;color:{conf_color};font-weight:600;">Confidence: {confidence:.1f}%</div>' if confidence else ""

    st.markdown(f"""
    <div class="res {cls}" style="display:flex; align-items:center; gap:28px; text-align:left; padding:28px 36px;">
        <div style="font-size:3rem; flex-shrink:0; width:70px; height:70px; border-radius:50%;
             background:rgba(255,255,255,0.05); display:flex; align-items:center; justify-content:center;">{icon}</div>
        <div style="flex:1;">
            <div class="rt">{title}</div>
            <div class="rs">{sub}</div>
            {conf_html}
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; flex-shrink:0;">
            <div style="background:rgba(16,185,129,0.1); border-radius:8px; padding:8px 14px; text-align:center;">
                <div style="font-size:1rem; font-weight:700; color:{GREEN}; font-family:'JetBrains Mono',monospace;">{temperature}°</div>
                <div style="font-size:0.6rem; color:#64748b;">TEMP</div>
            </div>
            <div style="background:rgba(59,130,246,0.1); border-radius:8px; padding:8px 14px; text-align:center;">
                <div style="font-size:1rem; font-weight:700; color:{BLUE}; font-family:'JetBrains Mono',monospace;">{humidity}%</div>
                <div style="font-size:0.6rem; color:#64748b;">HUM</div>
            </div>
            <div style="background:rgba(245,158,11,0.1); border-radius:8px; padding:8px 14px; text-align:center;">
                <div style="font-size:1rem; font-weight:700; color:{AMBER}; font-family:'JetBrains Mono',monospace;">{rainfall}mm</div>
                <div style="font-size:0.6rem; color:#64748b;">RAIN</div>
            </div>
            <div style="background:rgba(139,92,246,0.1); border-radius:8px; padding:8px 14px; text-align:center;">
                <div style="font-size:1rem; font-weight:700; color:{PURPLE}; font-family:'JetBrains Mono',monospace;">{soil_moisture}%</div>
                <div style="font-size:0.6rem; color:#64748b;">SOIL</div>
            </div>
        </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Gauges
    st.markdown('<div class="sh">📊 Parameter Gauges</div>', unsafe_allow_html=True)
    g1, g2, g3, g4 = st.columns(4)
    with g1: st.plotly_chart(gauge(temperature, "Temperature", 0, 50, GREEN, "°C"), use_container_width=True)
    with g2: st.plotly_chart(gauge(humidity, "Humidity", 0, 100, BLUE, "%"), use_container_width=True)
    with g3: st.plotly_chart(gauge(rainfall, "Rainfall", 0, 100, AMBER, "mm"), use_container_width=True)
    with g4: st.plotly_chart(gauge(soil_moisture, "Soil Moisture", 0, 50, PURPLE, "%"), use_container_width=True)


# ══════════════════════════════════════════════════════════
# PAGE: EXPLORER
# ══════════════════════════════════════════════════════════
elif page == "📊 Explorer":
    st.markdown("""
    <div class="hero" style="padding:32px 40px;">
        <h1 style="font-size:1.8rem;">📊 Data Explorer</h1>
        <p>Explore the historical sensor data. Filter by date and visualize relationships.</p>
    </div>""", unsafe_allow_html=True)

    fc1, fc2 = st.columns(2)
    with fc1: start = st.date_input("📅 Start", data["Date"].min())
    with fc2: end = st.date_input("📅 End", data["Date"].max())

    filt = data[(data["Date"] >= pd.Timestamp(start)) & (data["Date"] <= pd.Timestamp(end))]

    st.markdown(f"""
    <div style="display:flex; gap:10px; flex-wrap:wrap; margin:14px 0;">
        <span class="chip">📋 {len(filt):,} records</span>
        <span class="chip">🌡️ Temp: {filt['Avg_Temperature'].min():.1f}° – {filt['Avg_Temperature'].max():.1f}°</span>
        <span class="chip">💧 Irrigation Rate: {filt['Irrigation'].mean()*100:.1f}%</span>
    </div>""", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📈 Time Series", "🔥 Correlation", "📋 Raw Data"])

    with tab1:
        y_col = st.selectbox("Variable", FEATURES)
        cmap = {"Avg_Temperature": GREEN, "Avg_Humidity": BLUE, "Avg_Rainfall": CYAN, "Avg_Soil_Moisture": PURPLE}
        c = cmap[y_col]; r,g,b = int(c[1:3],16), int(c[3:5],16), int(c[5:7],16)
        fig = go.Figure(go.Scatter(x=filt["Date"], y=filt[y_col], line=dict(color=c, width=2),
                                   fill="tozeroy", fillcolor=f"rgba({r},{g},{b},0.08)"))
        fig.update_layout(**pl(height=400, title=dict(text=y_col.replace("_"," "), font=dict(size=15, color="#f1f5f9"))))
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        corr = filt[FEATURES + ["Irrigation"]].corr()
        fig_c = go.Figure(go.Heatmap(
            z=corr.values, x=[c.replace("Avg_","") for c in corr.columns], y=[c.replace("Avg_","") for c in corr.columns],
            colorscale=[[0,"#1e1b4b"],[0.5,"#0f172a"],[1,"#10b981"]],
            text=np.round(corr.values,2), texttemplate="%{text}", textfont=dict(size=13, color="#f1f5f9"), zmin=-1, zmax=1))
        fig_c.update_layout(height=420, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(family="Inter", color="#94a3b8"),
                            xaxis=dict(tickfont=dict(color="#94a3b8")), yaxis=dict(tickfont=dict(color="#94a3b8"), autorange="reversed"))
        st.plotly_chart(fig_c, use_container_width=True)

    with tab3:
        st.dataframe(filt.style.format({f: "{:.2f}" for f in FEATURES}), use_container_width=True, height=500)


# ══════════════════════════════════════════════════════════
# PAGE: INSIGHTS
# ══════════════════════════════════════════════════════════
elif page == "🧠 Insights":
    st.markdown("""
    <div class="hero" style="padding:32px 40px;">
        <h1 style="font-size:1.8rem;">🧠 Model Insights</h1>
        <p>Understand the machine learning model powering irrigation predictions.</p>
    </div>""", unsafe_allow_html=True)

    ci, cf = st.columns([1, 1], gap="large")

    with ci:
        st.markdown('<div class="sh">🏗️ Model Architecture</div>', unsafe_allow_html=True)
        mtype = type(model).__name__
        nf = model.n_features_in_ if hasattr(model, "n_features_in_") else "N/A"
        md = model.max_depth if hasattr(model, "max_depth") else "N/A"
        ne = model.n_estimators if hasattr(model, "n_estimators") else "N/A"

        st.markdown(f"""
        <div class="gc">
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:18px;">
                <div><div style="color:#64748b; font-size:0.7rem; text-transform:uppercase; letter-spacing:1px;">Algorithm</div>
                     <div style="color:#10b981; font-size:1.15rem; font-weight:700; margin-top:4px;">{mtype}</div></div>
                <div><div style="color:#64748b; font-size:0.7rem; text-transform:uppercase; letter-spacing:1px;">Estimators</div>
                     <div style="color:#3b82f6; font-size:1.15rem; font-weight:700; margin-top:4px;">{ne}</div></div>
                <div><div style="color:#64748b; font-size:0.7rem; text-transform:uppercase; letter-spacing:1px;">Features</div>
                     <div style="color:#f59e0b; font-size:1.15rem; font-weight:700; margin-top:4px;">{nf}</div></div>
                <div><div style="color:#64748b; font-size:0.7rem; text-transform:uppercase; letter-spacing:1px;">Max Depth</div>
                     <div style="color:#8b5cf6; font-size:1.15rem; font-weight:700; margin-top:4px;">{md}</div></div>
                <div><div style="color:#64748b; font-size:0.7rem; text-transform:uppercase; letter-spacing:1px;">Task</div>
                     <div style="color:#ef4444; font-size:1.15rem; font-weight:700; margin-top:4px;">Classification</div></div>
                <div><div style="color:#64748b; font-size:0.7rem; text-transform:uppercase; letter-spacing:1px;">Classes</div>
                     <div style="color:#06b6d4; font-size:1.15rem; font-weight:700; margin-top:4px;">2 (Binary)</div></div>
            </div>
        </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="sh">💡 Key Observations</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="gc" style="padding:20px;">
            <ul style="color:#94a3b8; line-height:2; padding-left:18px; margin:0;">
                <li><b style="color:#f1f5f9;">Soil Moisture</b> & <b style="color:#f1f5f9;">Rainfall</b> are the strongest predictors</li>
                <li>Low rainfall + low soil moisture → <span style="color:#10b981;">irrigation needed</span></li>
                <li>High humidity <span style="color:#f59e0b;">reduces</span> irrigation probability</li>
                <li>Temperature has a <span style="color:#94a3b8;">secondary</span> effect</li>
            </ul>
        </div>""", unsafe_allow_html=True)

    with cf:
        st.markdown('<div class="sh">📊 Feature Importance</div>', unsafe_allow_html=True)

        names = ["Temperature", "Humidity", "Rainfall", "Soil Moisture"]
        if hasattr(model, "feature_importances_"):
            imp = model.feature_importances_
        elif hasattr(model, "coef_"):
            imp = np.abs(model.coef_[0])
        else:
            imp = np.array([0.25]*4)

        idx = np.argsort(imp)
        sn, sv = [names[i] for i in idx], imp[idx]
        colors = [f"rgba(16,185,129,{0.3+0.7*(i/len(idx))})" for i in range(len(idx))]

        fig_i = go.Figure(go.Bar(y=sn, x=sv, orientation="h",
                                  marker=dict(color=colors, line=dict(width=0)),
                                  text=[f"{v:.3f}" for v in sv], textposition="outside",
                                  textfont=dict(color="#94a3b8", size=12, family="JetBrains Mono")))
        fig_i.update_layout(**pl(height=300, xaxis_title="Importance",
                                 yaxis=dict(tickfont=dict(size=12, color="#f1f5f9"),
                                            gridcolor="rgba(255,255,255,0.04)")))
        st.plotly_chart(fig_i, use_container_width=True)

        st.markdown('<div class="sh">📈 Feature Distributions</div>', unsafe_allow_html=True)
        dist_col = st.selectbox("Feature", FEATURES)
        fig_d = go.Figure()
        for val, label, color in [(0, "No Irrigation", AMBER), (1, "Irrigation", GREEN)]:
            sub = data[data["Irrigation"] == val]
            fig_d.add_trace(go.Histogram(x=sub[dist_col], name=label, marker=dict(color=color, line=dict(width=0)),
                                         opacity=0.7, nbinsx=40))
        fig_d.update_layout(**pl(height=300, barmode="overlay",
                                 title=dict(text=dist_col.replace("_"," "), font=dict(size=14, color="#f1f5f9"))))
        st.plotly_chart(fig_d, use_container_width=True)


# ── Footer ───────────────────────────────────────────────
st.markdown("""
<div class="foot">
    <span class="chip" style="background:rgba(16,185,129,0.06); border-color:rgba(16,185,129,0.15); color:#10b981;">
        🌾 Smart Agriculture Project
    </span>
    <div style="margin-top:6px;">Built with ❤️ for Nepal's Farming Community · Powered by Machine Learning</div>
</div>""", unsafe_allow_html=True)