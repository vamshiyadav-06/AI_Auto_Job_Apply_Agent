import sqlite3


DB_PATH = "database/jobs.db"


def get_connection():

    return sqlite3.connect(DB_PATH)


def create_table():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        title TEXT,

        company TEXT,

        url TEXT UNIQUE,

        description TEXT,

        skills TEXT,

        score REAL DEFAULT 0,

        applied INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()


def save_job(
    title,
    company,
    url
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR IGNORE INTO jobs(
        title,
        company,
        url
    )
    VALUES(
        ?,
        ?,
        ?
    )
    """,
    (
        title,
        company,
        url
    ))

    conn.commit()
    conn.close()


def get_all_jobs():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    SELECT
    id,
    title,
    company,
    url,
    description,
    skills,
    score,
    applied
    FROM jobs
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows


def update_description(
    job_id,
    description
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    UPDATE jobs
    SET description = ?
    WHERE id = ?
    """,
    (
        description,
        job_id
    ))

    conn.commit()
    conn.close()


def update_skills(
    job_id,
    skills
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    UPDATE jobs
    SET skills = ?
    WHERE id = ?
    """,
    (
        skills,
        job_id
    ))

    conn.commit()
    conn.close()


def update_score(
    job_id,
    score
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    UPDATE jobs
    SET score = ?
    WHERE id = ?
    """,
    (
        score,
        job_id
    ))

    conn.commit()
    conn.close()


def mark_applied(
    job_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    UPDATE jobs
    SET applied = 1
    WHERE id = ?
    """,
    (job_id,))

    conn.commit()
    conn.close()
    
    
def get_top_jobs(limit=10):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    SELECT
    id,
    title,
    company,
    url,
    score
    FROM jobs
    WHERE applied = 0
    ORDER BY score DESC
    LIMIT ?
    """,
    (limit,))

    rows = cursor.fetchall()

    conn.close()

    return rows