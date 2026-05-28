# src/config.py
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

# -------------------------------------------------
# PATHS
# -------------------------------------------------
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

CSV_FILE = os.getenv("CSV_FILE", str(DATA_DIR / "sensor_data.csv"))
DB_FILE  = os.getenv("DB_FILE",  str(DATA_DIR / "sensor_data.db"))

# -------------------------------------------------
# RUNTIME SETTINGS
# -------------------------------------------------
SAMPLING_INTERVAL = int(os.getenv("SAMPLING_INTERVAL", 1))

# -------------------------------------------------
# SENSOR CONFIGURATIONS
# Values are used directly by simulator.py
# -------------------------------------------------
SENSOR_CONFIG = {
    "temperature": {
        "base":      float(os.getenv("TEMP_BASE",      25.0)),
        "noise_std": float(os.getenv("TEMP_NOISE",      0.5)),
        "threshold": float(os.getenv("TEMP_THRESHOLD", 30.0)),
    },
    "pressure": {
        "base":      float(os.getenv("PRESSURE_BASE",   1.0)),
        "amplitude": float(os.getenv("PRESSURE_AMP",    0.2)),
        "freq":      float(os.getenv("PRESSURE_FREQ",   0.1)),
        "threshold": float(os.getenv("PRESSURE_THRESHOLD", 1.35)),
    },
    "vibration": {
        "base":      float(os.getenv("VIB_BASE",        2.0)),
        "freq":      float(os.getenv("VIB_FREQ",        5.0)),
        "noise_std": float(os.getenv("VIB_NOISE",       0.2)),
        "threshold": float(os.getenv("VIB_THRESHOLD",   6.0)),
        # Fault scenario: vibration degrades over this many seconds
        "fault_duration_sec": int(os.getenv("VIB_FAULT_DURATION", 300)),
    },
}

# Convenience aliases used by dashboard.py
TEMP_THRESHOLD     = SENSOR_CONFIG["temperature"]["threshold"]
PRESSURE_THRESHOLD = SENSOR_CONFIG["pressure"]["threshold"]
VIB_THRESHOLD      = SENSOR_CONFIG["vibration"]["threshold"]
