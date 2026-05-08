import psycopg2
import json

# Завантажити JSON з вакансіями
with open("justjoin_output.json", "r", encoding="utf-8") as f:
    jobs = json.load(f)

# Підключення до БД
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="jobmarket",
    user="admin",
    password="password123"
)

cursor = conn.cursor()

inserted = 0
skipped = 0

for job in jobs:
    try:
        cursor.execute("""
            INSERT INTO jobs (title, city, salary, url, source)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (url) DO NOTHING;
        """, (
            job.get("title"),
            job.get("city"),
            job.get("salary"),
            job.get("url"),
            job.get("source"),
        ))
        inserted += 1
    except Exception as e:
        skipped += 1
        continue

conn.commit()
print(f"Inserted: {inserted} jobs")
print(f"Skipped (duplicates): {skipped} jobs")

cursor.close()
conn.close()