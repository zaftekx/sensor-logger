import csv
import time
from sensor_simulator import temperature_sensor, pressure_sensor, vibration_sensor

file_name = "sensor_data.csv"

# Create CSV file with headers
with open(file_name, mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(["timestamp", "temperature", "pressure", "vibration"])

    while True:
        timestamp = time.time()
        temp = temperature_sensor()
        pressure = pressure_sensor()
        vibration = vibration_sensor()

        writer.writerow([timestamp, temp, pressure, vibration])
        print("Logged data...")

        time.sleep(1)