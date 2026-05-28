import streamlit as st
import pandas as pd
import time
import sys
import os
from datetime import datetime

# ---------------------------------
# ACCESS PARENT DIRECTORY
# ---------------------------------

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), '..')
    )
)

from config import CSV_FILE

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Sensor Logger Dashboard",
    layout="wide"
)

# ---------------------------------
# SIDEBAR
# ---------------------------------

st.sidebar.title("⚙ System Information")

st.sidebar.markdown("### Project")
st.sidebar.write("Simulated Sensor Logger")

st.sidebar.markdown("### Engineer")
st.sidebar.write("Electronics & ATE System")

st.sidebar.markdown("### Status")
status_placeholder = st.sidebar.empty()

st.sidebar.markdown("### Runtime")
runtime_placeholder = st.sidebar.empty()

st.sidebar.markdown("### Total Samples")
sample_placeholder = st.sidebar.empty()

st.sidebar.markdown("### Fault Count")
fault_placeholder = st.sidebar.empty()

# ---------------------------------
# MAIN TITLE
# ---------------------------------

st.title("📡 Sensor Logger Dashboard")

st.markdown("---")

# ---------------------------------
# START TIME
# ---------------------------------

start_time = time.time()

# ---------------------------------
# MAIN PLACEHOLDER
# ---------------------------------

placeholder = st.empty()

# ---------------------------------
# LIVE UPDATE LOOP
# ---------------------------------

while True:

    try:

        # Read CSV file
        df = pd.read_csv(CSV_FILE)

        # Last 100 samples
        recent_data = df.tail(100)

        # Latest sensor values
        latest = df.iloc[-1]

        # Fault count
        fault_count = len(
            df[df["temperature"] > 30]
        )

        # Runtime
        runtime_seconds = int(
            time.time() - start_time
        )

        # ---------------------------------
        # SIDEBAR UPDATES
        # ---------------------------------

        status_placeholder.success("ONLINE")

        runtime_placeholder.info(
            f"{runtime_seconds} sec"
        )

        sample_placeholder.info(
            f"{len(df)}"
        )

        fault_placeholder.warning(
            f"{fault_count}"
        )

        # ---------------------------------
        # MAIN DASHBOARD
        # ---------------------------------

        with placeholder.container():

            # -----------------------------
            # METRICS
            # -----------------------------

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "🌡 Temperature",
                f"{latest['temperature']:.2f} °C"
            )

            col2.metric(
                "🧭 Pressure",
                f"{latest['pressure']:.2f} bar"
            )

            col3.metric(
                "📈 Vibration",
                f"{latest['vibration']:.2f}"
            )

            st.markdown("---")

            # -----------------------------
            # LIVE CHARTS
            # -----------------------------

            st.subheader("📊 Live Sensor Trends")

            chart_col1, chart_col2, chart_col3 = st.columns(3)

            with chart_col1:
                st.markdown("### 🌡 Temperature")

                st.line_chart(
                    recent_data["temperature"]
                )

            with chart_col2:
                st.markdown("### 🧭 Pressure")

                st.line_chart(
                    recent_data["pressure"]
                )

            with chart_col3:
                st.markdown("### 📈 Vibration")

                st.line_chart(
                    recent_data["vibration"]
                )

            st.markdown("---")

            # -----------------------------
            # SYSTEM STATUS
            # -----------------------------

            st.subheader("🖥 System Status")

            status_col1, status_col2 = st.columns(2)

            with status_col1:

                if latest["temperature"] > 30:

                    st.error(
                        "⚠ HIGH TEMPERATURE FAULT"
                    )

                else:

                    st.success(
                        "✅ Temperature Normal"
                    )

            with status_col2:

                st.success(
                    "✅ Data Logger Active"
                )

            st.markdown("---")

            # -----------------------------
            # RAW DATA TABLE
            # -----------------------------

            st.subheader("📄 Latest Sensor Data")

            st.dataframe(
                recent_data.tail(10),
                use_container_width=True
            )

        # Refresh every second
        time.sleep(1)

    # ---------------------------------
    # EXCEPTIONS
    # ---------------------------------

    except FileNotFoundError:

        st.warning(
            "CSV file not found. Run main.py first."
        )

        time.sleep(1)

    except pd.errors.EmptyDataError:

        st.warning(
            "Waiting for sensor data..."
        )

        time.sleep(1)

    except Exception as e:

        st.error(
            f"Error: {e}"
        )

        time.sleep(1)