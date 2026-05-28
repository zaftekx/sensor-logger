import numpy as np
import time
from config import PRESSURE_BASE

def read_pressure():
    variation = np.sin(time.time())
    return PRESSURE_BASE + variation