import numpy as np
import time
from config import VIBRATION_FREQ

def read_vibration():
    return np.sin(2 * np.pi * VIBRATION_FREQ * time.time()) + np.random.normal(0, 0.2)