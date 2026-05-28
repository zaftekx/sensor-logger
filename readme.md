# 📡 IoT Sensor Monitoring & ATE Validation System

A real-time industrial sensor monitoring platform built in Python — demonstrating the complete software stack of an Automated Test Equipment (ATE) system: signal acquisition, data logging, live visualization, frequency-domain diagnostics, formal test sequencing, and professional test report generation.

Built by **Zafar Abbas**.

🔗 **GitHub:** [github.com/zaftekx](https://github.com/zaftekx)

![Dashboard](screenshot.png)
---

## What This Project Demonstrates

Most sensor dashboards display data. This one **validates it against a specification** and produces a signed test report — which is what industrial test systems actually do.

| ATE Stage | This Project |
|---|---|
| Signal Acquisition | Multi-sensor simulation with realistic physics |
| Real-Time Monitoring | Live Streamlit dashboard, zero-flicker refresh |
| Frequency Diagnostics | FFT vibration analysis with fault frequency markers |
| Specification Validation | 11-test formal test sequence per ISO 10816 |
| Test Reporting | PDF report with limits, actuals, pass/fail, signature block |

---

## The Fault Scenario

The vibration sensor simulates a **progressive bearing degradation** — the most common failure mode in rotating machinery. Over ~5 minutes, it passes through four distinct phases:

```
Phase 0 (0–2 min)    Healthy       ~2 mm/s RMS    Low amplitude, clean signal
Phase 1 (2–4 min)    Early Fault   ~4 mm/s RMS    Amplitude grows, noise increases
Phase 2 (4–5 min)    Critical      ~7 mm/s RMS    Erratic spikes, high variance
Phase 3 (5 min+)     FAILED        ~7+ mm/s RMS   Locked at critical level
```

This makes the dashboard tell a story — not just display numbers. Watch the FFT spectrum: a peak emerges at the fault frequency and grows taller as the bearing degrades. This is how real bearing faults are detected in industry, weeks before catastrophic failure.

---

## Features

**Live Dashboard**
- Real-time metrics with delta indicators
- Time-series charts with threshold lines for all three sensors
- Combined normalised view for cross-sensor correlation
- Zero-flicker background refresh every 3 seconds

**FFT Vibration Analysis**
- Hanning-windowed Fast Fourier Transform
- Dominant frequency detection
- Fault frequency markers (Fundamental, 2nd Harmonic, BPFO estimate)
- RMS-based severity classification per ISO 10816
- Maintenance recommendation engine

**Formal Test Sequence**
- 11 test cases across temperature, pressure, and vibration
- Each TC has defined min/max limits, actual measurement, and pass/fail result
- Engineering diagnostic notes per test case
- Overall PASS/FAIL with pass rate

**PDF Test Report**
- Professional A4 layout
- Document information block with equipment ID, operator, date, standard referenced
- Overall result summary with pass/fail counts
- Full test case results table with colour-coded results
- Diagnostic notes section
- Signature block: Tested By / Reviewed By / Approved By

**Data Logging**
- SQLite database with WAL mode (concurrent read/write safe)
- CSV archival for universal compatibility
- Configurable sample window and date range filtering

---

## Project Structure

```
sensor_logger/
├── run.py                      # Data acquisition loop — run this first
├── dashboard.py                # Streamlit dashboard
├── requirements.txt
├── .env.example                # All configurable parameters with defaults
├── .env                        # Your local configuration (not committed)
├── data/
│   ├── sensor_data.csv         # CSV log (auto-created)
│   └── sensor_data.db          # SQLite database (auto-created)
└── src/
    ├── config.py               # Centralised configuration
    ├── sensors/
    │   ├── base.py             # Abstract base class for all sensors
    │   └── simulator.py        # Sensor simulation with fault scenario
    └── data_logger/
        ├── db_logger.py        # SQLite + CSV logging engine
        ├── test_sequence.py    # Formal test case engine
        └── report_generator.py # PDF report generator
```

---

## Quick Start

**1. Clone and set up environment**

```bash
git clone https://github.com/YOUR_USERNAME/sensor-logger.git
cd sensor_logger
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / Mac
source venv/bin/activate

pip install -r requirements.txt
```

**2. Configure (optional)**

```bash
cp .env.example .env
# Edit .env to adjust thresholds, sampling rate, fault duration
```

**3. Start the data logger** (Terminal 1)

```bash
python run.py
```

You will see live telemetry printed every second:
```
[14:32:01] 🌡 Temp: 25.12 °C | 🧭 Pressure: 1.02 bar | 📈 Vibration: 2.14
[14:32:02] 🌡 Temp: 25.13 °C | 🧭 Pressure: 0.98 bar | 📈 Vibration: 2.31
```

**4. Launch the dashboard** (Terminal 2)

```bash
streamlit run dashboard.py
```

Open your browser at `http://localhost:8501`

---

## Requirements

```
streamlit
pandas
plotly
numpy
python-dotenv
reportlab
```

Full pinned list in `requirements.txt`.

Python 3.9 or higher recommended.

---

## Configuration

All parameters are set via `.env`. Defaults work out of the box — no configuration required to run.

| Variable | Default | Description |
|---|---|---|
| `SAMPLING_INTERVAL` | `1` | Seconds between sensor readings |
| `TEMP_BASE` | `25.0` | Temperature baseline (°C) |
| `TEMP_THRESHOLD` | `30.0` | Temperature alarm threshold (°C) |
| `PRESSURE_BASE` | `1.0` | Pressure baseline (bar) |
| `PRESSURE_THRESHOLD` | `1.35` | Pressure alarm threshold (bar) |
| `VIB_BASE` | `2.0` | Vibration baseline (mm/s RMS) |
| `VIB_THRESHOLD` | `6.0` | Vibration alarm threshold (mm/s RMS) |
| `VIB_FAULT_DURATION` | `300` | Fault scenario duration (seconds) |

---


## Extending the Project

**Adding a real sensor**
Replace `TemperatureSensor`, `PressureSensor`, or `VibrationSensor` in `simulator.py` with a class that reads from real hardware (USB DAQ, serial port, MODBUS register). The `read() -> float` interface is all that is required — no other files need to change.

**Adding a new test case**
Add a new `TestResult` entry in `src/data_logger/test_sequence.py` inside `run_test_sequence()`. Define the TC ID, limits, actual measurement, and engineering note. It will automatically appear in the dashboard and PDF report.

**Changing the fault duration**
Set `VIB_FAULT_DURATION=60` in `.env` to run the full fault cycle in 60 seconds — useful for demonstrations.

---

## Roadmap

- [ ] MQTT publish — stream readings to a broker for multi-device monitoring
- [ ] FFT trend over time — watch the fault frequency peak grow session to session
- [ ] Predictive maintenance — linear regression on RMS trend to estimate time-to-failure
- [ ] REST API — expose live sensor data as JSON endpoints
- [ ] Docker deployment — single-command containerised launch

---

## About

**Zafar Abbas** — Electronics Engineer with 10 years of experience designing and building Automated Test Equipment.


This project is the Python expression of that same workflow — sitting at the intersection of test & measurement engineering and data intelligence.


🔗 GitHub: [github.com/zaftekx](https://github.com/zaftekx)

---

