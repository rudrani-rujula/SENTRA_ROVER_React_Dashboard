
import sqlite3
from pathlib import Path

# Store the database inside the backend/database folder
DATABASE_PATH = Path(__file__).resolve().parent / "sentra_rover.db"


def get_connection():
    """Create and return a SQLite database connection."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the sensor readings table if it does not exist."""
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sensor_name TEXT NOT NULL,
                sensor_value REAL NOT NULL,
                sensor_status TEXT NOT NULL,
                recorded_at TEXT NOT NULL
            )
        """)
        
        connection.execute("""
            CREATE TABLE IF NOT EXISTS driver_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                face_detected INTEGER NOT NULL,
                eye_aspect_ratio REAL NOT NULL,
                drowsiness INTEGER NOT NULL,
                driver_status TEXT NOT NULL,
                distraction INTEGER NOT NULL,
                recorded_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS warning_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                warning_type TEXT NOT NULL,
                warning_message TEXT NOT NULL,
                severity TEXT NOT NULL,
                source TEXT NOT NULL,
                recorded_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS alert_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_type TEXT NOT NULL,
                alert_message TEXT NOT NULL,
                severity TEXT NOT NULL,
                source TEXT NOT NULL,
                recorded_at TEXT NOT NULL
            )
        """)
        
        connection.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                severity TEXT NOT NULL,
                source TEXT NOT NULL,
                is_read INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)


        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("SENTRA ROVER database initialized successfully.")
