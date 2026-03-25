import sqlite3
from datetime import datetime

DB_NAME = "crowd_data.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crowd_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            total_count INTEGER,
            zone1 INTEGER,
            zone2 INTEGER,
            zone3 INTEGER,
            outside_count INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS config (
            id INTEGER PRIMARY KEY,
            zone_threshold INTEGER
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM config")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO config (id, zone_threshold) VALUES (1, 1)")

    conn.commit()
    conn.close()


def insert_data(total_count, zone_counts):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    z1 = zone_counts.get(0, 0)
    z2 = zone_counts.get(1, 0)
    z3 = zone_counts.get(2, 0)

    outside = total_count - (z1 + z2 + z3)

    cursor.execute("""
        INSERT INTO crowd_log 
        (timestamp, total_count, zone1, zone2, zone3, outside_count)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (timestamp, total_count, z1, z2, z3, outside))

    conn.commit()
    conn.close()


def get_threshold():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT zone_threshold FROM config WHERE id = 1")
    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]
    else:
        return 1


def update_threshold(new_value):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("UPDATE config SET zone_threshold = ? WHERE id = 1", (new_value,))

    conn.commit()
    conn.close()
