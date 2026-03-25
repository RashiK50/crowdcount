import sqlite3

conn = sqlite3.connect("crowd_data.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM crowd_log")
rows = cursor.fetchall()

for row in rows:
    print(row)

conn.close()
