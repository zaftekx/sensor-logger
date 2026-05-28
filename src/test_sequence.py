# src/test_sequence.py
"""
test_sequence.py
----------------
Formal test sequence engine for the sensor monitoring system.

This module defines a set of Test Cases (TCs) — each with:
  - A unique ID (TC-001, TC-002 ...)
  - A description
  - A measurement (what value is being tested)
  - Defined limits (min/max from specification)
  - An actual measured value (from live sensor data)
  - A PASS / FAIL result

This mirrors the structure of a real ATE test sequence:
  1. Engineer writes a Test Specification (limits, conditions)
  2. ATE reads the Device Under Test (DUT)
  3. ATE compares reading against spec limits
  4. ATE records PASS / FAIL for each test case
  5. ATE produces a test report

In this system, the "DUT" is the simulated sensor data.
In a real system, you'd replace sensor data with live hardware readings.
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
from config import SENSOR_CONFIG


# -------------------------------------------------
# DATA STRUCTURES
# -------------------------------------------------

@dataclass
class TestResult:
    """
    Represents the result of a single test case.

    Dataclass automatically generates __init__, __repr__ etc.
    from the field definitions — clean and readable.
    """
    tc_id:       str             # Test Case ID e.g. "TC-001"
    description: str             # Human-readable description
    parameter:   str             # What is being measured e.g. "Temperature Mean (°C)"
    limit_min:   Optional[float] # Lower specification limit (None = no lower limit)
    limit_max:   Optional[float] # Upper specification limit (None = no upper limit)
    actual:      float           # Measured value
    passed:      bool            # True = PASS, False = FAIL
    unit:        str = ""        # Engineering unit e.g. "°C", "bar", "mm/s"
    note:        str = ""        # Optional diagnostic note


@dataclass
class SequenceReport:
    """
    Aggregated result of the full test sequence.
    """
    run_timestamp:  str                   # When the sequence was executed
    total_tests:    int
    passed_tests:   int
    failed_tests:   int
    overall_result: str                   # "PASS" or "FAIL"
    results:        list = field(default_factory=list)   # List of TestResult

    @property
    def pass_rate(self) -> float:
        if self.total_tests == 0:
            return 0.0
        return (self.passed_tests / self.total_tests) * 100


# -------------------------------------------------
# HELPER FUNCTIONS
# -------------------------------------------------

def _evaluate(actual: float, limit_min: Optional[float], limit_max: Optional[float]) -> bool:
    """
    Core pass/fail logic.
    Returns True (PASS) if actual value is within [limit_min, limit_max].
    None limits mean that side is unbounded (no lower or no upper limit).
    """
    if limit_min is not None and actual < limit_min:
        return False
    if limit_max is not None and actual > limit_max:
        return False
    return True


def _rms(values: np.ndarray) -> float:
    """Root Mean Square — standard measure of signal energy / vibration severity."""
    return float(np.sqrt(np.mean(values ** 2)))


def _drift_per_minute(series: pd.Series, timestamps: pd.Series) -> float:
    """
    Calculates how fast a value is changing over time.
    Uses linear regression slope (numpy polyfit degree 1).

    polyfit returns [slope, intercept].
    slope = change per second → multiply by 60 for per minute.

    This is the same concept used in predictive maintenance:
    if drift rate is known, time-to-limit can be calculated.
    """
    if len(series) < 2:
        return 0.0
    # Convert timestamps to elapsed seconds for regression
    t = (timestamps - timestamps.iloc[0]).dt.total_seconds().values
    slope, _ = np.polyfit(t, series.values, 1)
    return slope * 60    # per minute


# -------------------------------------------------
# TEST SEQUENCE RUNNER
# -------------------------------------------------

def run_test_sequence(df: pd.DataFrame) -> SequenceReport:
    """
    Executes the full test sequence against the provided sensor DataFrame.

    Args:
        df: DataFrame with columns [timestamp, temperature, pressure, vibration]
            Timestamp must be parsed as datetime (pd.to_datetime).

    Returns:
        SequenceReport containing all individual TestResults and summary.

    Test Cases are grouped by sensor, matching a real test specification
    document structure where each sensor has its own test section.
    """

    if df.empty or len(df) < 10:
        # Not enough data to run meaningful statistics
        return SequenceReport(
            run_timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_tests=0, passed_tests=0, failed_tests=0,
            overall_result="INCONCLUSIVE",
            results=[]
        )

    # Pull spec limits from config — single source of truth
    temp_cfg = SENSOR_CONFIG["temperature"]
    pres_cfg = SENSOR_CONFIG["pressure"]
    vib_cfg  = SENSOR_CONFIG["vibration"]

    # Pre-compute statistics used across multiple test cases
    temp_vals = df["temperature"].values
    pres_vals = df["pressure"].values
    vib_vals  = df["vibration"].values
    timestamps = df["timestamp"]

    temp_mean  = float(np.mean(temp_vals))
    temp_max   = float(np.max(temp_vals))
    temp_min   = float(np.min(temp_vals))
    temp_std   = float(np.std(temp_vals))
    temp_drift = _drift_per_minute(df["temperature"], timestamps)

    pres_mean  = float(np.mean(pres_vals))
    pres_max   = float(np.max(pres_vals))
    pres_min   = float(np.min(pres_vals))
    pres_spike_count = int(np.sum(pres_vals > pres_cfg["threshold"]))

    vib_rms    = _rms(vib_vals)
    vib_max    = float(np.max(vib_vals))
    vib_mean   = float(np.mean(vib_vals))
    vib_std    = float(np.std(vib_vals))
    vib_breach_pct = float(np.mean(vib_vals > vib_cfg["threshold"]) * 100)

    results = []

    # ==========================================================
    # SECTION 1: TEMPERATURE TESTS
    # ==========================================================

    # TC-001: Temperature Mean Within Operating Range
    # Checks that the average temperature is within the nominal
    # operating band. A single spike is acceptable; the mean must hold.
    results.append(TestResult(
        tc_id       = "TC-001",
        description = "Temperature Mean — Operating Range",
        parameter   = "Mean Temperature",
        limit_min   = temp_cfg["base"] - 3.0,
        limit_max   = temp_cfg["threshold"],
        actual      = round(temp_mean, 3),
        passed      = _evaluate(temp_mean, temp_cfg["base"] - 3.0, temp_cfg["threshold"]),
        unit        = "°C",
        note        = "Mean must stay within nominal operating band."
    ))

    # TC-002: Temperature Maximum — Absolute Upper Limit
    # Even one reading above this limit is a failure.
    # In real aerospace testing, any exceedance of an absolute limit
    # is a hard FAIL regardless of duration.
    ABS_TEMP_LIMIT = temp_cfg["threshold"] * 1.2    # 20% above threshold = absolute max
    results.append(TestResult(
        tc_id       = "TC-002",
        description = "Temperature Peak — Absolute Upper Limit",
        parameter   = "Maximum Temperature",
        limit_min   = None,
        limit_max   = round(ABS_TEMP_LIMIT, 1),
        actual      = round(temp_max, 3),
        passed      = _evaluate(temp_max, None, ABS_TEMP_LIMIT),
        unit        = "°C",
        note        = "Any single reading above this limit is a hard FAIL."
    ))

    # TC-003: Temperature Stability (Standard Deviation)
    # A high std deviation means the temperature is fluctuating wildly —
    # suggests thermal instability or a noisy sensor.
    # Limit: std must be below 2.0°C for a stable system.
    results.append(TestResult(
        tc_id       = "TC-003",
        description = "Temperature Stability — Signal Noise",
        parameter   = "Temperature Std Deviation",
        limit_min   = None,
        limit_max   = 2.0,
        actual      = round(temp_std, 4),
        passed      = _evaluate(temp_std, None, 2.0),
        unit        = "°C σ",
        note        = "High std deviation indicates thermal instability or sensor noise."
    ))

    # TC-004: Temperature Drift Rate
    # Checks how fast temperature is rising per minute.
    # A fast drift indicates a cooling system problem.
    # Limit: must not rise faster than 0.5°C per minute.
    DRIFT_LIMIT = 0.5    # °C per minute
    results.append(TestResult(
        tc_id       = "TC-004",
        description = "Temperature Drift Rate",
        parameter   = "Temperature Rise Rate",
        limit_min   = None,
        limit_max   = DRIFT_LIMIT,
        actual      = round(temp_drift, 5),
        passed      = _evaluate(temp_drift, None, DRIFT_LIMIT),
        unit        = "°C/min",
        note        = f"Drift > {DRIFT_LIMIT}°C/min indicates cooling system degradation."
    ))

    # ==========================================================
    # SECTION 2: PRESSURE TESTS
    # ==========================================================

    # TC-005: Pressure Mean — Operating Range
    results.append(TestResult(
        tc_id       = "TC-005",
        description = "Pressure Mean — Operating Range",
        parameter   = "Mean Pressure",
        limit_min   = round(pres_cfg["base"] - pres_cfg["amplitude"] - 0.05, 3),
        limit_max   = round(pres_cfg["base"] + pres_cfg["amplitude"] + 0.05, 3),
        actual      = round(pres_mean, 4),
        passed      = _evaluate(
                        pres_mean,
                        pres_cfg["base"] - pres_cfg["amplitude"] - 0.05,
                        pres_cfg["base"] + pres_cfg["amplitude"] + 0.05
                      ),
        unit        = "bar",
        note        = "Mean pressure must remain within oscillation band."
    ))

    # TC-006: Pressure Maximum — Overpressure Check
    results.append(TestResult(
        tc_id       = "TC-006",
        description = "Pressure Peak — Overpressure Limit",
        parameter   = "Maximum Pressure",
        limit_min   = None,
        limit_max   = pres_cfg["threshold"],
        actual      = round(pres_max, 4),
        passed      = _evaluate(pres_max, None, pres_cfg["threshold"]),
        unit        = "bar",
        note        = "Peak pressure must not exceed system threshold."
    ))

    # TC-007: Pressure Spike Count
    # Counts how many readings exceeded the threshold.
    # A small number of spikes is acceptable (valve events).
    # Excessive spikes indicate a pressure regulation problem.
    SPIKE_LIMIT = max(5, int(len(df) * 0.05))    # max 5% of readings can spike
    results.append(TestResult(
        tc_id       = "TC-007",
        description = "Pressure Spike Count — Regulation Quality",
        parameter   = "Threshold Exceedance Count",
        limit_min   = None,
        limit_max   = float(SPIKE_LIMIT),
        actual      = float(pres_spike_count),
        passed      = pres_spike_count <= SPIKE_LIMIT,
        unit        = "events",
        note        = f"More than {SPIKE_LIMIT} spikes indicates pressure regulation fault."
    ))

    # ==========================================================
    # SECTION 3: VIBRATION TESTS
    # ==========================================================

    # TC-008: Vibration RMS — ISO 10816 Severity Zone
    # RMS is the internationally standardised measure of vibration severity.
    # ISO 10816 defines zones A/B/C/D — we use simplified thresholds.
    results.append(TestResult(
        tc_id       = "TC-008",
        description = "Vibration RMS — Severity Zone (ISO 10816)",
        parameter   = "Vibration RMS",
        limit_min   = 0.0,
        limit_max   = vib_cfg["threshold"],
        actual      = round(vib_rms, 4),
        passed      = _evaluate(vib_rms, 0.0, vib_cfg["threshold"]),
        unit        = "mm/s RMS",
        note        = "RMS > threshold indicates bearing fault per ISO 10816."
    ))

    # TC-009: Vibration Peak — Impulsive Fault Detection
    # The peak value catches short violent spikes that RMS averages out.
    # In bearing faults, the crest factor (peak/RMS) rises significantly.
    VIB_PEAK_LIMIT = vib_cfg["threshold"] * 2.5
    results.append(TestResult(
        tc_id       = "TC-009",
        description = "Vibration Peak — Impulsive Fault Detection",
        parameter   = "Peak Vibration",
        limit_min   = None,
        limit_max   = round(VIB_PEAK_LIMIT, 2),
        actual      = round(vib_max, 4),
        passed      = _evaluate(vib_max, None, VIB_PEAK_LIMIT),
        unit        = "mm/s",
        note        = "High peak-to-RMS ratio (crest factor) indicates impulsive bearing fault."
    ))

    # TC-010: Vibration Threshold Breach Percentage
    # What percentage of readings exceeded the alarm threshold?
    # Occasional exceedance is acceptable. Sustained exceedance is a fault.
    BREACH_PCT_LIMIT = 10.0    # max 10% of readings above threshold
    results.append(TestResult(
        tc_id       = "TC-010",
        description = "Vibration Breach Duration — Sustained Fault Check",
        parameter   = "Threshold Exceedance %",
        limit_min   = None,
        limit_max   = BREACH_PCT_LIMIT,
        actual      = round(vib_breach_pct, 2),
        passed      = vib_breach_pct <= BREACH_PCT_LIMIT,
        unit        = "%",
        note        = f">{BREACH_PCT_LIMIT}% sustained exceedance confirms active fault condition."
    ))

    # TC-011: Vibration Signal Variance — Fault Progression Check
    # A healthy bearing has low, consistent vibration.
    # A degrading bearing has increasingly erratic, high-variance signal.
    VIB_STD_LIMIT = vib_cfg["base"] * 2.0
    results.append(TestResult(
        tc_id       = "TC-011",
        description = "Vibration Variance — Signal Erraticism",
        parameter   = "Vibration Std Deviation",
        limit_min   = None,
        limit_max   = round(VIB_STD_LIMIT, 3),
        actual      = round(vib_std, 4),
        passed      = _evaluate(vib_std, None, VIB_STD_LIMIT),
        unit        = "mm/s σ",
        note        = "High variance = erratic signal = advanced fault stage."
    ))

    # ==========================================================
    # SEQUENCE SUMMARY
    # ==========================================================
    passed_count = sum(1 for r in results if r.passed)
    failed_count = len(results) - passed_count
    overall      = "PASS" if failed_count == 0 else "FAIL"

    return SequenceReport(
        run_timestamp  = datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_tests    = len(results),
        passed_tests   = passed_count,
        failed_tests   = failed_count,
        overall_result = overall,
        results        = results
    )
