import numpy as np
from config import TEMP_BASE

def read_temperature():
    noise = np.random.normal(0, 0.5)

    # Occasional fault spike
    if np.random.rand() < 0.05:
        return TEMP_BASE + 10

    return TEMP_BASE + noise