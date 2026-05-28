import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
import sys
import os
from datetime import datetime, timedelta

# -------------------------------------------------
# PATH SETUP
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR  = os.path.join(BASE_DIR, "src")
sys.path.append(SRC_DIR)

from config import TEMP_THRESHOLD, PRESSURE_THRESHOLD, VIB_THRESHOLD
from data_logger.db_logger import SensorLogger
from test_sequence import run_test_sequence
from report_generator import generate_pdf_report

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="Zaftekx | IoT Sensor Monitor",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header { font-size:2.6rem; font-weight:700; color:#1E3A8A;
                   text-align:center; margin-bottom:0.3rem; }
    .sub-header  { text-align:center; color:#64748B; font-size:1rem;
                   margin-bottom:1.5rem; }
    .stTabs [data-baseweb="tab-list"] { gap:24px; }
    .stTabs [data-baseweb="tab"]      { font-size:1.05rem; font-weight:600; }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# SESSION STATE DEFAULTS
# -------------------------------------------------
if "temp_threshold"     not in st.session_state: st.session_state.temp_threshold     = TEMP_THRESHOLD
if "pressure_threshold" not in st.session_state: st.session_state.pressure_threshold = PRESSURE_THRESHOLD
if "vib_threshold"      not in st.session_state: st.session_state.vib_threshold      = VIB_THRESHOLD
if "sample_n"           not in st.session_state: st.session_state.sample_n           = 500
if "fft_n_samples"      not in st.session_state: st.session_state.fft_n_samples      = 256
if "fft_sample_rate"    not in st.session_state: st.session_state.fft_sample_rate    = 1.0

# -------------------------------------------------
# LOGGER
# -------------------------------------------------
@st.cache_resource
def get_logger():
    return SensorLogger()

logger = get_logger()

REFRESH_INTERVAL = 3

@st.cache_data(ttl=REFRESH_INTERVAL, show_spinner=False)
def load_data(limit=1000, start_dt=None, end_dt=None):
    df = logger.get_recent_data(limit=limit)
    if df.empty:
        return df
    if start_dt and end_dt:
        df = df[(df['timestamp'] >= pd.Timestamp(start_dt)) &
                (df['timestamp'] <= pd.Timestamp(end_dt))]
    return df

# =================================================================
# STATIC SECTION — rendered once on page load, never re-executed.
# Rule: NO widgets here that depend on live data.
# Sidebar controls are fine here — they trigger a full page rerun
# anyway when changed, so they don't need to be in the fragment.
# =================================================================

# ── SIDEBAR ────────────────────────────────────────────────────────────────
import base64

# Search for logo file robustly across all likely locations
def _find_logo(filename="zaftekx_logo.jpg"):
    import pathlib
    # Build a comprehensive list of candidate directories
    candidates = set()

    # 1. Absolute path of this script file and its parents
    try:
        script_path = pathlib.Path(__file__).resolve()
        for parent in [script_path.parent] + list(script_path.parents)[:4]:
            candidates.add(str(parent))
    except Exception:
        pass

    # 2. Current working directory and its parents
    try:
        cwd = pathlib.Path.cwd()
        for parent in [cwd] + list(cwd.parents)[:4]:
            candidates.add(str(parent))
    except Exception:
        pass

    # 3. BASE_DIR from module-level variable
    candidates.add(BASE_DIR)

    # Try every candidate directory
    for d in candidates:
        full = os.path.join(d, filename)
        if os.path.isfile(full):
            return full

    # Last resort — recursive search from cwd up to 3 levels deep
    try:
        for root, dirs, files in os.walk(str(pathlib.Path.cwd())):
            # Don't descend into venv or hidden folders
            dirs[:] = [d for d in dirs if d not in ('venv', '.git', '__pycache__', 'node_modules')]
            if filename in files:
                return os.path.join(root, filename)
    except Exception:
        pass

    return None

LOGO_PATH = _find_logo()

# Sidebar CSS — logo container + branding styles
st.sidebar.markdown(
    """
    <style>
    [data-testid="stSidebar"] .brand-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 16px 8px 8px 8px;
        background: linear-gradient(180deg, #0f1f3d 0%, #1a3a6e22 100%);
        border-radius: 12px;
        margin-bottom: 4px;
    }
    [data-testid="stSidebar"] .brand-logo {
        border-radius: 50%;
        width: 150px;
        height: 150px;
        object-fit: cover;
        border: 3px solid #2563eb;
        box-shadow: 0 0 18px #2563eb88;
    }
    [data-testid="stSidebar"] .brand-name {
        margin-top: 10px;
        font-size: 1.7rem;
        font-weight: 900;
        font-family: 'Trebuchet MS', 'Arial Black', sans-serif;
        letter-spacing: 2px;
        color: #ffffff;
        text-shadow: 0 0 12px #2563ebaa;
    }
    [data-testid="stSidebar"] .brand-name span {
        color: #f97316;
        text-shadow: 0 0 10px #f9731688;
    }
    [data-testid="stSidebar"] .brand-tagline {
        margin-top: 4px;
        font-size: 0.68rem;
        font-weight: 500;
        color: #93c5fd;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        text-align: center;
    }
    [data-testid="stSidebar"] .brand-divider {
        width: 100%;
        height: 1px;
        background: linear-gradient(90deg, transparent, #2563eb, transparent);
        margin: 10px 0 0 0;
    }
    </style>
    """,
    unsafe_allow_html=True
)

if LOGO_PATH:
    with open(LOGO_PATH, "rb") as f:
        logo_b64 = base64.b64encode(f.read()).decode()
    st.sidebar.markdown(
        f'<div class="brand-container">'
        f'<img class="brand-logo" src="data:image/jpeg;base64,{logo_b64}"/>'
        f'<div class="brand-name">zaftek<span>x</span></div>'
        
        f'<div class="brand-divider"></div>'
        f'</div>',
        unsafe_allow_html=True
    )
else:
    # Fallback if logo file not found — still looks branded
    st.sidebar.markdown(
        '<div class="brand-container">'
        '<div class="brand-name" style="font-size:2rem; margin-top:8px;">zaftek<span>x</span></div>'
        
        '<div class="brand-divider"></div>'
        '</div>',
        unsafe_allow_html=True
    )

st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Control Panel")
st.sidebar.markdown("---")

view_mode = st.sidebar.radio("View Mode", ["Last N Samples", "Date Range"],
                              horizontal=True)
if view_mode == "Last N Samples":
    st.session_state.sample_n = st.sidebar.selectbox(
        "Samples to display", [100, 500, 1000, 5000], index=1)
else:
    c1, c2 = st.sidebar.columns(2)
    st.session_state.start_date = c1.date_input("From", datetime.now() - timedelta(hours=1))
    st.session_state.end_date   = c2.date_input("To",   datetime.now())

st.sidebar.markdown("### 🎚️ Thresholds")
st.session_state.temp_threshold     = st.sidebar.slider(
    "Temperature (°C)", 20.0, 80.0, float(st.session_state.temp_threshold), 0.5)
st.session_state.pressure_threshold = st.sidebar.slider(
    "Pressure (bar)", 0.5, 2.5, float(st.session_state.pressure_threshold), 0.05)
st.session_state.vib_threshold      = st.sidebar.slider(
    "Vibration (mm/s)", 1.0, 15.0, float(st.session_state.vib_threshold), 0.5)

st.sidebar.markdown("---")

# FFT controls in sidebar — static widgets whose values are read by the fragment
st.sidebar.markdown("### 🔬 FFT Settings")
st.session_state.fft_n_samples   = st.sidebar.select_slider(
    "FFT Window (samples)", options=[64, 128, 256, 512],
    value=st.session_state.fft_n_samples)
st.session_state.fft_sample_rate = st.sidebar.number_input(
    "Sample Rate (Hz)", min_value=0.1, max_value=100.0,
    value=st.session_state.fft_sample_rate, step=0.1)

st.sidebar.markdown("---")
st.sidebar.success("🟢 System ONLINE")
st.sidebar.caption(f"Refreshes every {REFRESH_INTERVAL}s")

# Export button — reads csv_bytes written to session_state by the fragment.
# Shown only after first data load.
if st.session_state.get("csv_bytes"):
    st.sidebar.download_button(
        "📥 Export CSV",
        data=st.session_state["csv_bytes"],
        file_name=f"sensor_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv",
    )
st.sidebar.caption("🗄️ DB records: " +
                   str(st.session_state.get("total_records", "—")))

# ── STATIC HEADER ──────────────────────────────────────────────────────────
st.markdown('<h1 class="main-header">📡 IoT Sensor Monitoring Dashboard</h1>',
            unsafe_allow_html=True)
st.markdown('<p class="sub-header">Real-Time Industrial Sensor Intelligence Platform</p>',
            unsafe_allow_html=True)

# Metrics placeholder — fragment writes display elements here (allowed)
metrics_slot = st.empty()
st.markdown("---")

# =================================================================
# FRAGMENT — re-executes every REFRESH_INTERVAL seconds.
#
# KEY RULE LEARNED: a fragment can only write widgets into containers
# it creates itself. It cannot write into st.empty() slots defined
# outside it, and it cannot touch st.sidebar at all.
#
# SOLUTION: move the tabs entirely inside the fragment so the fragment
# owns those containers. The sidebar and header stay outside —
# they are static and never need live updates anyway.
# The metrics row uses st.empty() but only gets display elements
# (st.metric), not widgets — that is allowed.
# =================================================================
@st.fragment(run_every=REFRESH_INTERVAL)
def live_dashboard():

    # ── LOAD DATA ──────────────────────────────────────────────────────────
    if view_mode == "Last N Samples":
        df = load_data(limit=st.session_state.sample_n)
    else:
        df = load_data(
            limit=50000,
            start_dt=st.session_state.get("start_date"),
            end_dt=st.session_state.get("end_date"),
        )

    # Store for sidebar export button (display element, not widget)
    st.session_state["total_records"] = logger.get_total_count()
    if not df.empty:
        st.session_state["csv_bytes"] = df.to_csv(index=False).encode("utf-8")

    # ── METRICS ROW (display only — allowed in external placeholder) ────────
    if df.empty:
        metrics_slot.warning(
            "⏳ No data yet. Run `python run.py` in a separate terminal.")
        return

    latest = df.iloc[-1]
    prev   = df.iloc[-2] if len(df) > 1 else latest
    T = st.session_state.temp_threshold
    P = st.session_state.pressure_threshold
    V = st.session_state.vib_threshold

    temp_alert = latest["temperature"] > T
    pres_alert = latest["pressure"]    > P
    vib_alert  = latest["vibration"]   > V
    any_alert  = temp_alert or pres_alert or vib_alert
    total_temp_alerts = int((df["temperature"] > T).sum())
    total_pres_alerts = int((df["pressure"]    > P).sum())
    total_vib_alerts  = int((df["vibration"]   > V).sum())
    total_alerts      = total_temp_alerts + total_pres_alerts + total_vib_alerts

    with metrics_slot.container():
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("🌡️ Temperature",  f"{latest['temperature']:.2f} °C",
                  delta=f"{latest['temperature']-prev['temperature']:+.2f} °C",
                  delta_color="inverse")
        m2.metric("🧭 Pressure",     f"{latest['pressure']:.3f} bar",
                  delta=f"{latest['pressure']-prev['pressure']:+.3f}",
                  delta_color="inverse")
        m3.metric("📳 Vibration",    f"{latest['vibration']:.2f} mm/s",
                  delta=f"{latest['vibration']-prev['vibration']:+.2f}",
                  delta_color="inverse")
        m4.metric("⚠️ Active Alerts", str(total_alerts),
                  delta="FAULT" if any_alert else "Normal",
                  delta_color="inverse" if any_alert else "off")

    # ── TABS (owned by fragment — widgets allowed here) ─────────────────────
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📈 Live Trends", "📊 Statistics", "📄 Raw Data",
        "⚠️ Alerts & Diagnostics", "🔬 FFT Diagnostics", "🧪 Test Sequence"
    ])

    # ── CHART HELPER ────────────────────────────────────────────────────────
    def make_chart(title, col, unit, threshold, color):
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["timestamp"], y=df[col], mode="lines",
            line=dict(color=color, width=2), fill="tozeroy",
            fillcolor=f"rgba{tuple(list(int(color.lstrip('#')[i:i+2],16) for i in (0,2,4))+[0.08])}",
        ))
        fig.add_hline(y=threshold, line_dash="dash", line_color="red",
                      annotation_text=f"Threshold: {threshold}",
                      annotation_position="top left")
        fig.update_layout(title=title, xaxis_title="Time", yaxis_title=unit,
                          height=370, template="plotly_white",
                          margin=dict(l=40,r=20,t=50,b=40), showlegend=False)
        return fig

    # ── TAB 1: LIVE TRENDS ──────────────────────────────────────────────────
    with tab1:
        c1, c2, c3 = st.columns(3)
        with c1: st.plotly_chart(make_chart("🌡️ Temperature","temperature","°C",T,"#e74c3c"), use_container_width=True)
        with c2: st.plotly_chart(make_chart("🧭 Pressure","pressure","bar",P,"#2980b9"),       use_container_width=True)
        with c3: st.plotly_chart(make_chart("📳 Vibration","vibration","mm/s",V,"#8e44ad"),    use_container_width=True)

        st.markdown("#### Combined Normalised View")
        fig_c = go.Figure()
        for col, color, label in [("temperature","#e74c3c","Temp (°C)"),
                                   ("pressure","#2980b9","Pressure (bar)"),
                                   ("vibration","#8e44ad","Vibration (mm/s)")]:
            s = df[col]
            n = (s - s.min()) / (s.max() - s.min() + 1e-9)
            fig_c.add_trace(go.Scatter(x=df["timestamp"], y=n, mode="lines",
                                       name=label, line=dict(color=color, width=1.5)))
        fig_c.update_layout(height=300, template="plotly_white",
                             yaxis_title="Normalised (0–1)", xaxis_title="Time",
                             margin=dict(l=40,r=20,t=20,b=40))
        st.plotly_chart(fig_c, use_container_width=True)

    # ── TAB 2: STATISTICS ───────────────────────────────────────────────────
    with tab2:
        st.subheader("Statistical Summary")
        stats = df[["temperature","pressure","vibration"]].agg(
            ["min","max","mean","std","median"]).T.round(4)
        stats.index = ["Temperature (°C)","Pressure (bar)","Vibration (mm/s)"]
        st.dataframe(stats, use_container_width=True)
        st.markdown("---")
        duration = df["timestamp"].iloc[-1] - df["timestamp"].iloc[0]
        total_s  = len(df)
        rate     = total_s / max(duration.total_seconds(), 1)
        s1,s2,s3 = st.columns(3)
        s1.metric("⏱️ Data Duration",   str(duration).split(".")[0])
        s2.metric("📦 Samples in view", f"{total_s:,}")
        s3.metric("📡 Sample Rate",     f"{rate:.2f} Hz")
        st.markdown("#### Threshold Breach Count")
        st.dataframe(pd.DataFrame({
            "Sensor":       ["Temperature","Pressure","Vibration"],
            "Threshold":    [T, P, V],
            "Breach Count": [total_temp_alerts, total_pres_alerts, total_vib_alerts],
            "Breach %":     [f"{100*total_temp_alerts/max(len(df),1):.1f}%",
                             f"{100*total_pres_alerts/max(len(df),1):.1f}%",
                             f"{100*total_vib_alerts/max(len(df),1):.1f}%"],
        }), use_container_width=True, hide_index=True)

    # ── TAB 3: RAW DATA ─────────────────────────────────────────────────────
    with tab3:
        st.subheader(f"Raw Data — {len(df):,} rows")
        d = df.copy()
        d["timestamp"] = d["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
        st.dataframe(d, use_container_width=True, height=600)

    # ── TAB 4: ALERTS ───────────────────────────────────────────────────────
    with tab4:
        st.subheader("System Health")
        for name, val, thr, unit, alert in [
            ("Temperature", latest["temperature"], T, "°C",   temp_alert),
            ("Pressure",    latest["pressure"],    P, "bar",  pres_alert),
            ("Vibration",   latest["vibration"],   V, "mm/s", vib_alert),
        ]:
            msg = f"**{name}** — {'🔴 ALERT' if alert else '🟢 OK'}  |  Current: `{val:.3f} {unit}`  |  Threshold: `{thr} {unit}`"
            if alert:
                st.error(msg)
            else:
                st.success(msg)

        st.markdown("---")
        st.markdown("#### Vibration Fault Timeline")
        st.caption("Progresses through Healthy → Early Fault → Critical → FAILED over ~5 minutes.")
        alert_df = df[(df["temperature"]>T)|(df["pressure"]>P)|(df["vibration"]>V)].copy()
        if not alert_df.empty:
            alert_df["timestamp"] = alert_df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
            st.warning(f"⚠️ {len(alert_df)} breach(es) in current view")
            st.dataframe(alert_df, use_container_width=True, height=400)
        else:
            st.info("No threshold breaches in current view.")
        st.caption(f"Last update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # ── TAB 5: FFT ──────────────────────────────────────────────────────────
    with tab5:
        st.subheader("🔬 Vibration Frequency Analysis (FFT)")
        st.caption("FFT settings are in the sidebar. "
                   "A growing peak at a fault frequency is the earliest indicator of bearing failure.")

        n_samples   = st.session_state.fft_n_samples
        sample_rate = st.session_state.fft_sample_rate

        fft_df = load_data(limit=n_samples * 2)
        if len(fft_df) < 16:
            st.warning("⏳ Not enough data yet. Need at least 16 samples.")
        else:
            sig = fft_df["vibration"].tail(n_samples).values
            N   = len(sig)
            sig = sig - np.mean(sig)
            win = np.hanning(N)
            mag = (np.abs(np.fft.rfft(sig * win)) / N) * 2
            frq = np.fft.rfftfreq(N, d=1.0/sample_rate)
            frq, mag = frq[1:], mag[1:]
            peak_idx  = np.argmax(mag)
            peak_freq = frq[peak_idx]
            peak_amp  = mag[peak_idx]
            rms       = float(np.sqrt(np.mean(sig**2)))

            FUND = sample_rate * 0.4
            fault_freqs = {f"Fundamental ({FUND:.3f} Hz)": FUND}
            if FUND*2 < sample_rate/2: fault_freqs[f"2nd Harmonic ({FUND*2:.3f} Hz)"]    = FUND*2
            if FUND*1.6 < sample_rate/2: fault_freqs[f"BPFO Est. ({FUND*1.6:.3f} Hz)"]  = FUND*1.6

            if rms < 1.5:   sev, icon, show = "Healthy",       "🟢", st.success
            elif rms < 3.0: sev, icon, show = "Early Fault",   "🟡", st.warning
            elif rms < 5.0: sev, icon, show = "Critical",      "🔴", st.error
            else:           sev, icon, show = "FAILED",        "💀", st.error

            recs = {
                "Healthy":      "No action required. Continue routine monitoring.",
                "Early Fault":  "Schedule inspection within 2 weeks.",
                "Critical":     "Schedule immediate maintenance. Risk of failure within days.",
                "FAILED":       "STOP MACHINE. Bearing has failed. Immediate replacement required.",
            }

            d1,d2,d3,d4 = st.columns(4)
            d1.metric("🔑 Dominant Freq",  f"{peak_freq:.4f} Hz")
            d2.metric("📶 Peak Amplitude", f"{peak_amp:.4f} mm/s")
            d3.metric("📐 Signal RMS",     f"{rms:.4f} mm/s")
            d4.metric(f"{icon} Severity",  sev)
            show(f"**Recommendation:** {recs[sev]}")
            st.markdown("---")

            fig_fft = go.Figure()
            fig_fft.add_trace(go.Scatter(x=frq, y=mag, mode="lines",
                name="Spectrum", line=dict(color="#8e44ad", width=2),
                fill="tozeroy", fillcolor="rgba(142,68,173,0.15)"))
            fig_fft.add_trace(go.Scatter(x=[peak_freq], y=[peak_amp],
                mode="markers+text", marker=dict(color="red",size=12,symbol="triangle-up"),
                text=[f"  {peak_freq:.4f} Hz"], textposition="top right",
                textfont=dict(color="red",size=11)))
            for label, f in fault_freqs.items():
                fig_fft.add_vline(x=f, line_dash="dot", line_color="darkorange",
                    line_width=1.5, annotation_text=label, annotation_position="top",
                    annotation_font_size=10, annotation_font_color="darkorange")
            fig_fft.update_layout(title="Vibration Frequency Spectrum",
                xaxis_title="Frequency (Hz)", yaxis_title="Amplitude (mm/s)",
                height=400, template="plotly_white",
                margin=dict(l=50,r=30,t=60,b=50), showlegend=False)
            st.plotly_chart(fig_fft, use_container_width=True)

            fig_t = go.Figure()
            fig_t.add_trace(go.Scatter(x=np.arange(N)/sample_rate,
                y=fft_df["vibration"].tail(N).values, mode="lines",
                line=dict(color="#8e44ad", width=1.5)))
            fig_t.update_layout(xaxis_title="Time (s)", yaxis_title="Vibration (mm/s)",
                height=260, template="plotly_white",
                margin=dict(l=50,r=30,t=20,b=50), showlegend=False)
            st.markdown("#### Time-Domain Signal (FFT Window)")
            st.plotly_chart(fig_t, use_container_width=True)

            with st.expander("📖 How to Read This Chart"):
                st.markdown(f"""
**FFT** decomposes your vibration signal into its frequency components. Instead of seeing a single value at a point in time, you see *which frequencies* are present and how strong each one is.

- **Tall peak** = dominant periodic event at that frequency
- **Flat spectrum** = random noise, healthy baseline
- **Dominant frequency detected:** {peak_freq:.4f} Hz at {peak_amp:.4f} mm/s amplitude
- **Signal RMS:** {rms:.4f} mm/s → Severity: **{sev}**
- **Nyquist limit** at this sample rate: {sample_rate/2:.2f} Hz (max detectable frequency)
                """)

    # ── TAB 6: TEST SEQUENCE ────────────────────────────────────────────────
    with tab6:
        st.subheader("🧪 Automated Test Sequence")
        st.caption("Validates sensor data against specification limits. "
                   "Mirrors a real ATE workflow: Specification → Measurement → Pass/Fail → Report.")

        tc1, tc2 = st.columns([2,1])
        with tc1:
            equipment_id  = st.text_input("Equipment ID / DUT Reference", value="SIM-SENSOR-001")
            operator_name = st.text_input("Operator Name", value="Zafar")
        with tc2:
            st.markdown("&nbsp;", unsafe_allow_html=True)
            st.markdown("&nbsp;", unsafe_allow_html=True)
            run_seq = st.button("▶  Run Test Sequence", use_container_width=True, type="primary")

        st.markdown("---")
        seq_df = load_data(limit=500)

        if len(seq_df) < 10:
            st.warning("⏳ Not enough data yet. Need at least 10 samples.")
        else:
            if run_seq:
                st.cache_data.clear()
                seq_df = load_data(limit=500)

            report = run_test_sequence(seq_df)

            if report.overall_result == "PASS":
                st.success(f"✅ **OVERALL: PASS** — {report.passed_tests}/{report.total_tests} passed ({report.pass_rate:.1f}%)  |  {report.run_timestamp}")
            elif report.overall_result == "FAIL":
                st.error(f"❌ **OVERALL: FAIL** — {report.failed_tests}/{report.total_tests} failed  |  {report.run_timestamp}")
            else:
                st.warning("⚠️ INCONCLUSIVE — Insufficient data.")

            sm1,sm2,sm3,sm4 = st.columns(4)
            sm1.metric("Total Tests", report.total_tests)
            sm2.metric("✅ Passed",   report.passed_tests)
            sm3.metric("❌ Failed",   report.failed_tests)
            sm4.metric("Pass Rate",  f"{report.pass_rate:.1f}%")
            st.markdown("---")

            rows = [{"TC ID":r.tc_id, "Description":r.description,
                     "Parameter":r.parameter,
                     "Min Limit": str(r.limit_min) if r.limit_min is not None else "—",
                     "Max Limit": str(r.limit_max) if r.limit_max is not None else "—",
                     "Actual":str(r.actual), "Unit":r.unit,
                     "Result":"✅ PASS" if r.passed else "❌ FAIL"}
                    for r in report.results]
            results_df = pd.DataFrame(rows)

            def style_result(val):
                if "PASS" in str(val): return "background-color:#f0fdf4;color:#16a34a;font-weight:bold"
                if "FAIL" in str(val): return "background-color:#fef2f2;color:#dc2626;font-weight:bold"
                return ""

            st.dataframe(results_df.style.map(style_result, subset=["Result"]),
                         use_container_width=True, hide_index=True, height=430)

            failed = [r for r in report.results if not r.passed]
            if failed:
                st.markdown("---")
                st.markdown("#### ⚠️ Failed Test Details")
                for r in failed:
                    with st.expander(f"{r.tc_id} — {r.description}  ❌"):
                        fc1,fc2,fc3 = st.columns(3)
                        fc1.metric("Actual",    f"{r.actual} {r.unit}")
                        fc2.metric("Min Limit", str(r.limit_min) if r.limit_min is not None else "—")
                        fc3.metric("Max Limit", str(r.limit_max) if r.limit_max is not None else "—")
                        st.warning(f"**Note:** {r.note}")

            st.markdown("---")
            st.markdown("#### 📄 Generate Test Report")
            if st.button("🖨️  Generate PDF Report"):
                with st.spinner("Generating..."):
                    try:
                        pdf_bytes = generate_pdf_report(
                            report, equipment_id=equipment_id, operator=operator_name)
                        st.download_button(
                            "📥  Download PDF Report",
                            data=pdf_bytes,
                            file_name=f"test_report_{equipment_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True,
                        )
                        if report.overall_result == "PASS":
                            st.success("✅ All tests passed.")
                        else:
                            st.error(f"❌ {report.failed_tests} test(s) failed — review before signing.")
                    except ImportError:
                        st.error("ReportLab not installed. Run: pip install reportlab")
                    except Exception as e:
                        st.error(f"Report generation failed: {e}")

# -------------------------------------------------
# FOOTER (static)
# -------------------------------------------------
st.markdown("---")
st.caption("© Zaftekx | github.com/zaftekx | Built for Industrial Reliability")

# -------------------------------------------------
# CALL THE FRAGMENT
# -------------------------------------------------
live_dashboard()