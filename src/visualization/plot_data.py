import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("sensor_data.csv")

plt.figure(figsize=(10, 5))

plt.plot(df["temperature"], label="Temperature")
plt.plot(df["pressure"], label="Pressure")
plt.plot(df["vibration"], label="Vibration")

plt.legend()
plt.title("Sensor Data")
plt.xlabel("Samples")
plt.ylabel("Values")

plt.show()