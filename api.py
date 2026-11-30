from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
import psycopg2.extras

app = FastAPI(title="Job Market API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="jobmarket",
        user="admin",
        password="password123"
    )

@app.get("/")
def root():
    return {"message": "Job Market API is running!"}

@app.get("/jobs")
def get_jobs(
    city: str = Query(None, description="Filter by city"),
    limit: int = Query(50, description="Number of results")
):
    conn = get_db()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    if city:
        cursor.execute(
            """SELECT * FROM jobs WHERE LOWER(city) = LOWER(%s) AND created_at >= NOW() - INTERVAL '60 days' LIMIT %s""",
            (city, limit)
        )
    else:
        cursor.execute(
            """SELECT * FROM jobs WHERE created_at >= NOW() - INTERVAL '60 days' LIMIT %s""", 
            (limit,)
        )

    jobs = cursor.fetchall()
    cursor.close()
    conn.close()

    return {"total": len(jobs), "jobs": [dict(j) for j in jobs]}

@app.get("/stats")
def get_stats():
    conn = get_db()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cursor.execute("""
        SELECT city, COUNT(*) as count
        FROM jobs
        WHERE city != 'N/A'
        AND created_at >= NOW() - INTERVAL '60 days'
        GROUP BY city
        ORDER BY count DESC
    """)
    by_city = cursor.fetchall()

    cursor.execute("""
        SELECT 
            title, 
        COUNT(*) as count,
        ROUND(AVG(salary_avg)) as avg_salary
        FROM jobs
        WHERE salary_avg IS NOT NULL
        AND created_at >= NOW() - INTERVAL '60 days'
        GROUP BY title
        ORDER BY avg_salary DESC
        LIMIT 10
    """)
    top_titles = cursor.fetchall()

    cursor.execute("""
        SELECT COUNT(*) as total 
        FROM jobs
        WHERE created_at >= NOW() - INTERVAL '60 days'
    """)
    total = cursor.fetchone()

    cursor.close()
    conn.close()

    return {
        "total_jobs": total["total"],
        "by_city": [dict(r) for r in by_city],
        "top_titles": [dict(r) for r in top_titles],
    }

@app.get("/salary-by-city")
def salary_by_city():
    conn = get_db()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cursor.execute("""
        SELECT 
            city,
            COUNT(*) as job_count,
            ROUND(AVG(salary_avg)) as avg_salary,
            ROUND(MIN(salary_from)) as min_salary,
            ROUND(MAX(salary_to)) as max_salary
        FROM jobs
        WHERE salary_avg IS NOT NULL
            AND city != 'N/A'
            AND city != 'Remote'
            AND created_at >= NOW() - INTERVAL '60 days'
        GROUP BY city
        ORDER BY avg_salary DESC
    """)
    results = cursor.fetchall()
    cursor.close()
    conn.close()

    return {"salary_by_city": [dict(r) for r in results]}

@app.get("/salary-by-experience")
def salary_by_experience():
    conn = get_db()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cursor.execute("""
        SELECT 
            experience,
            COUNT(*) as job_count,
            ROUND(AVG(salary_avg)) as avg_salary
        FROM jobs
        WHERE salary_avg IS NOT NULL
            AND experience != 'Unspecified'
            AND created_at >= NOW() - INTERVAL '60 days'
        GROUP BY experience
        ORDER BY avg_salary ASC
    """)
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"salary_by_experience": [dict(r) for r in results]}
