# src/sensors/base.py
from abc import ABC, abstractmethod
import time

class Sensor(ABC):
    """Base class for all sensors"""
    
    @abstractmethod
    def read(self) -> float:
        pass

    def simulate_delay(self):
        """Simulate real sensor reading delay"""
        time.sleep(0.01)