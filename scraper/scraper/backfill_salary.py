import psycopg2
from pipelines import normalize_salary

conn = psycopg2.connect(host="localhost", port=5432, database="jobmarket",
                        user="admin", password="password123")
cur = conn.cursor()
cur.execute("SELECT id, salary FROM jobs")
for job_id, salary in cur.fetchall():
    f, t, a = normalize_salary(salary)
    cur.execute("UPDATE jobs SET salary_from=%s, salary_to=%s, salary_avg=%s WHERE id=%s",
                (f, t, a, job_id))
conn.commit()
conn.close()