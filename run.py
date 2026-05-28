import time
import sys
import os
from datetime import datetime

# -------------------------------------------------
# PATH SETUP
# -------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, "src")

sys.path.append(SRC_DIR)

# -------------------------------------------------
# IMPORTS
# -------------------------------------------------

from config import SAMPLING_INTERVAL

from sensors.simulator import get_all_sensors

from data_logger.db_logger import SensorLogger

# -------------------------------------------------
# MAIN FUNCTION
# -------------------------------------------------

def main():

    print("🚀 Starting Professional Sensor Logger System...")

    print(
        f"✅ Sampling Interval: "
        f"{SAMPLING_INTERVAL} sec"
    )

    sensors = get_all_sensors()

    logger = SensorLogger()

    try:

        while True:

            # -----------------------------------------
            # READ ALL SENSORS
            # -----------------------------------------

            readings = {
                name: sensor.read()
                for name, sensor in sensors.items()
            }

            # -----------------------------------------
            # LOG DATA
            # -----------------------------------------

            logger.log(
                readings["temperature"],
                readings["pressure"],
                readings["vibration"]
            )

            # -----------------------------------------
            # CONSOLE OUTPUT
            # -----------------------------------------

            print(

                f"[{datetime.now().strftime('%H:%M:%S')}] "

                f"🌡 Temp: "
                f"{readings['temperature']:.2f} °C | "

                f"🧭 Pressure: "
                f"{readings['pressure']:.2f} bar | "

                f"📈 Vibration: "
                f"{readings['vibration']:.2f}"

            )

            # -----------------------------------------
            # WAIT
            # -----------------------------------------

            time.sleep(SAMPLING_INTERVAL)

    except KeyboardInterrupt:

        print("\n🛑 System stopped gracefully.")

# -------------------------------------------------
# ENTRY POINT
# -------------------------------------------------

if __name__ == "__main__":

    main()