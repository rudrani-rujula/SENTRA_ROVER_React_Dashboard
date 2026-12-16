
from pathlib import Path
import sqlite3

# Expected database location
DB_PATH = Path(__file__).resolve().parent / "sentra_rover.db"


def check_database():
    print("\n===== SENTRA ROVER DATABASE CHECK =====")

    # 1. Check whether database file exists
    if not DB_PATH.exists():
        print("ERROR: Database file not found!")
        print("Expected location:", DB_PATH)
        return

    print("SUCCESS: Database file found!")
    print("Location:", DB_PATH)

    try:
        # 2. Connect to database
        connection = sqlite3.connect(DB_PATH)
        print("SUCCESS: Database connection established!")

        # 3. Check database tables
        tables = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()

        table_names = [table[0] for table in tables]

        print("\nTables found:", table_names)

        if "sensor_readings" in table_names:
            print("SUCCESS: sensor_readings table exists!")
        else:
            print("ERROR: sensor_readings table is missing!")

        # 4. Check table columns
        if "sensor_readings" in table_names:
            columns = connection.execute(
                "PRAGMA table_info(sensor_readings)"
            ).fetchall()

            print("\nTable columns:")
            for column in columns:
                print("-", column[1], "|", column[2])

        # 5. Check database integrity
        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()

        print("\nDatabase integrity:", integrity[0])

        connection.close()
        print("\n===== DATABASE CHECK COMPLETED =====")

    except sqlite3.Error as error:
        print("DATABASE ERROR:", error)


if __name__ == "__main__":
    check_database()
