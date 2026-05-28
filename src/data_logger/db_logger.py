# src/data_logger/db_logger.py
import sqlite3
import csv
import time
from datetime import datetime
from pathlib import Path
import pandas as pd

from config import CSV_FILE, DB_FILE


class SensorLogger:
    """
    Logs sensor readings to both SQLite and CSV.

    Key improvements over original:
    - Persistent SQLite connection (not open/close per write)
    - get_recent_data() reads from SQLite, not CSV
    - Timestamps stored as ISO strings for direct human readability
    - Human-readable 'recorded_at' column removed (redundant with timestamp)
    - Explicit column names on retrieval
    """

    def __init__(self, db_path: str = DB_FILE, csv_path: str = CSV_FILE):
        self.db_path  = db_path
        self.csv_path = csv_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        # Persistent connection — WAL mode allows dashboard to read
        # while run.py is writing without locking conflicts.
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.commit()

        self._init_db()
        self._init_csv()

    # -------------------------------------------------
    # INITIALISATION
    # -------------------------------------------------
    def _init_db(self):
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp   TEXT    NOT NULL,
                temperature REAL    NOT NULL,
                pressure    REAL    NOT NULL,
                vibration   REAL    NOT NULL
            )
        """)
        self._conn.commit()

    def _init_csv(self):
        if not Path(self.csv_path).exists():
            with open(self.csv_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "temperature", "pressure", "vibration"])

    # -------------------------------------------------
    # WRITE
    # -------------------------------------------------
    def log(self, temp: float, pressure: float, vibration: float):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # SQLite write
        self._conn.execute(
            "INSERT INTO sensor_readings (timestamp, temperature, pressure, vibration) "
            "VALUES (?, ?, ?, ?)",
            (timestamp, temp, pressure, vibration)
        )
        self._conn.commit()

        # CSV write
        with open(self.csv_path, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, temp, pressure, vibration])

    # -------------------------------------------------
    # READ
    # -------------------------------------------------
    def get_recent_data(self, limit: int = 1000) -> pd.DataFrame:
        """
        Returns the most recent `limit` rows from SQLite as a DataFrame.
        Timestamp column is parsed to datetime.
        """
        try:
            query = f"""
                SELECT timestamp, temperature, pressure, vibration
                FROM sensor_readings
                ORDER BY id DESC
                LIMIT {int(limit)}
            """
            df = pd.read_sql_query(query, self._conn)
            df = df.iloc[::-1].reset_index(drop=True)   # restore chronological order
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
        except Exception:
            return pd.DataFrame(columns=["timestamp", "temperature", "pressure", "vibration"])

    def get_total_count(self) -> int:
        cursor = self._conn.execute("SELECT COUNT(*) FROM sensor_readings")
        return cursor.fetchone()[0]

    # -------------------------------------------------
    # CLEANUP
    # -------------------------------------------------
    def close(self):
        if self._conn:
            self._conn.close()

    def __del__(self):
        self.close()
