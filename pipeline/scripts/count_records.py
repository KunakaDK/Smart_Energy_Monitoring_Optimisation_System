"""Print the number of stored readings (run from the pipeline/ folder)."""

import sqlite3

conn = sqlite3.connect("data/energy.db")
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM sensor_data")
count = cursor.fetchone()[0]
print(f"Records in database: {count}")

if count > 0:
    cursor.execute("SELECT * FROM sensor_data")
    for row in cursor.fetchall():
        print(row)
conn.close()
