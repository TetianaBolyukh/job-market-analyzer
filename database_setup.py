import psycopg2

# Підключення до PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="jobmarket",
    user="admin",
    password="password123"
)

cursor = conn.cursor()

# Створити таблицю
cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id SERIAL PRIMARY KEY,
        title VARCHAR(255),
        city VARCHAR(100),
        salary VARCHAR(100),
        url TEXT UNIQUE,
        source VARCHAR(50),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
""")

conn.commit()
print("Table 'jobs' created successfully!")

cursor.close()
conn.close()