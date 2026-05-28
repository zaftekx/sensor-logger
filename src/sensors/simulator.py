# src/sensors/simulator.py
import numpy as np
import time
from .base import Sensor
from config import SENSOR_CONFIG


# -------------------------------------------------
# TEMPERATURE SENSOR
# Stable baseline with Gaussian noise.
# Slow upward drift simulates ambient heat build-up.
# -------------------------------------------------
class TemperatureSensor(Sensor):
    def __init__(self):
        cfg = SENSOR_CONFIG["temperature"]
        self.base      = cfg["base"]
        self.noise_std = cfg["noise_std"]
        self._start    = time.time()

    def read(self) -> float:
        elapsed    = time.time() - self._start
        drift      = elapsed * 0.005          # +0.005 °C per second (~18 °C/hour)
        noise      = np.random.normal(0, self.noise_std)
        return round(self.base + drift + noise, 3)


# -------------------------------------------------
# PRESSURE SENSOR
# Sinusoidal variation around a baseline.
# Occasional random spikes simulate valve events.
# -------------------------------------------------
class PressureSensor(Sensor):
    def __init__(self):
        cfg = SENSOR_CONFIG["pressure"]
        self.base      = cfg["base"]
        self.amplitude = cfg["amplitude"]
        self.freq      = cfg["freq"]

    def read(self) -> float:
        t         = time.time()
        variation = np.sin(t * self.freq) * self.amplitude
        spike     = np.random.choice([0.0, 0.25], p=[0.97, 0.03])  # 3% spike chance
        return round(self.base + variation + spike, 3)


# -------------------------------------------------
# VIBRATION SENSOR  —  FAULT SCENARIO
#
# The vibration sensor simulates a bearing that
# progressively degrades over `fault_duration_sec`.
#
#   Phase 0  (  0% –  33%) : Healthy   ~2 mm/s RMS
#   Phase 1  ( 33% –  66%) : Early fault, increased amplitude & noise
#   Phase 2  ( 66% – 100%) : Critical degradation, erratic spikes
#   Phase 3  (100%+       ) : Sensor locked at critical level (failed)
#
# This makes the dashboard tell a visible story over ~5 minutes
# (default fault_duration_sec = 300).
# -------------------------------------------------
class VibrationSensor(Sensor):
    def __init__(self):
        cfg = SENSOR_CONFIG["vibration"]
        self.base             = cfg["base"]
        self.freq             = cfg["freq"]
        self.noise_std        = cfg["noise_std"]
        self.fault_duration   = cfg["fault_duration_sec"]
        self._start           = time.time()

    def _fault_phase(self, elapsed: float) -> int:
        """Returns current fault phase (0, 1, 2, or 3)."""
        progress = elapsed / self.fault_duration
        if progress < 0.33:
            return 0
        elif progress < 0.66:
            return 1
        elif progress < 1.0:
            return 2
        else:
            return 3

    def read(self) -> float:
        t       = time.time()
        elapsed = t - self._start
        phase   = self._fault_phase(elapsed)

        # Base sinusoidal signal
        sine = np.sin(2 * np.pi * self.freq * t)

        if phase == 0:
            # Healthy: low amplitude, low noise
            value = self.base + sine * 0.5 + np.random.normal(0, self.noise_std)

        elif phase == 1:
            # Early fault: amplitude grows, noise increases
            progress   = (elapsed / self.fault_duration - 0.33) / 0.33
            amplitude  = 0.5 + progress * 1.5        # 0.5 → 2.0
            noise_mult = 1.0 + progress * 2.0        # noise increases 3×
            value = self.base + sine * amplitude + np.random.normal(0, self.noise_std * noise_mult)

        elif phase == 2:
            # Critical: high amplitude, erratic spikes
            spike = np.random.choice([0.0, 2.5, -1.5], p=[0.80, 0.12, 0.08])
            value = self.base + sine * 2.5 + np.random.normal(0, self.noise_std * 4) + spike

        else:
            # Failed: locked at critical level with heavy noise
            value = self.base + 5.0 + np.random.normal(0, 1.0)

        return round(max(0.0, value), 3)    # vibration cannot be negative

    @property
    def phase_label(self) -> str:
        elapsed = time.time() - self._start
        labels  = {0: "Healthy", 1: "Early Fault", 2: "Critical", 3: "FAILED"}
        return labels[self._fault_phase(elapsed)]


# -------------------------------------------------
# FACTORY FUNCTION
# -------------------------------------------------
def get_all_sensors() -> dict:
    return {
        "temperature": TemperatureSensor(),
        "pressure":    PressureSensor(),
        "vibration":   VibrationSensor(),
    }
