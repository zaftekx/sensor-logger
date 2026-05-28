import numpy as np
import time

def temperature_sensor():
    base_temp = 25
    noise = np.random.normal(0, 0.5)
    return base_temp + noise

def pressure_sensor():
    base_pressure = 1.0
    variation = np.sin(time.time())
    return base_pressure + variation

def vibration_sensor():
    return np.sin(2 * np.pi * 5 * time.time()) + np.random.normal(0, 0.2)

if __name__ == "__main__":
    try:
        while True:
            temp = temperature_sensor()
            pressure = pressure_sensor()
            vibration = vibration_sensor()

            print(f"Temp: {temp:.2f} C | Pressure: {pressure:.2f} bar | Vibration: {vibration:.2f}")

            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping sensor simulation safely...")