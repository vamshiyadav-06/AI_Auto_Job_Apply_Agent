import sqlite3
from pathlib import Path


# Resolve from this module instead of the process working directory. Streamlit
# Cloud starts the app from the repository root, not from ``job_apply_ai``.
DB_PATH = Path(__file__).resolve().parent / "jobs.db"


def _ensure_schema(conn):
    conn.execute("""
    CREATE TABLE IF NOT EXISTS jobs(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        title TEXT,

        company TEXT,

        url TEXT UNIQUE,

        description TEXT,

        skills TEXT,

        score REAL DEFAULT 0,

        applied INTEGER DEFAULT 0,

        source TEXT DEFAULT 'Naukri',

        posted_at TEXT
    )
    """)
    columns = {row[1] for row in conn.execute("PRAGMA table_info(jobs)")}
    if "source" not in columns:
        conn.execute("ALTER TABLE jobs ADD COLUMN source TEXT DEFAULT 'LinkedIn'")
    if "posted_at" not in columns:
        conn.execute("ALTER TABLE jobs ADD COLUMN posted_at TEXT")
    conn.commit()


def get_connection():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    _ensure_schema(conn)
    return conn


def create_table():

    conn = get_connection()

    conn.close()


def save_job(
    title,
    company,
    url,
    source="Naukri",
    posted_at=None,
    description=None,
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR IGNORE INTO jobs(
        title,
        company,
        url,
        source,
        posted_at,
        description
    )
    VALUES(
        ?,
        ?,
        ?,
        ?,
        ?,
        ?
    )
    """,
    (
        title,
        company,
        url,
        source,
        posted_at,
        description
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
    applied,
    source,
    posted_at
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
