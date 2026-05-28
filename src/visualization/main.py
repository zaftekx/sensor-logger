import time

from config import SAMPLING_INTERVAL, CSV_FILE

from sensors.temperature_sensor import read_temperature
from sensors.pressure_sensor import read_pressure
from sensors.vibration_sensor import read_vibration

from logger.csv_logger import initialize_csv, log_data

initialize_csv(CSV_FILE)

print("Starting Sensor Logger System...")

try:
    while True:
        timestamp = time.time()

        temp = read_temperature()
        pressure = read_pressure()
        vibration = read_vibration()

        row = [timestamp, temp, pressure, vibration]

        log_data(CSV_FILE, row)

        print(
            f"Temp: {temp:.2f} C | "
            f"Pressure: {pressure:.2f} bar | "
            f"Vibration: {vibration:.2f}"
        )

        time.sleep(SAMPLING_INTERVAL)

except KeyboardInterrupt:
    print("\nStopping Sensor Logger safely...")