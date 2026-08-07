"""SQLite persistence for optional saved live-search results."""

import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "jobs.db"

JOB_COLUMNS = {
    "source": "TEXT DEFAULT 'Naukri'",
    "posted_at": "TEXT",
    "location": "TEXT",
    "experience_required": "TEXT",
    "salary": "TEXT",
    "company_logo": "TEXT",
    "matched_skills": "TEXT",
    "missing_skills": "TEXT",
}


def _ensure_schema(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            company TEXT,
            url TEXT UNIQUE,
            description TEXT,
            skills TEXT,
            score REAL DEFAULT 0,
            applied INTEGER DEFAULT 0,
            source TEXT DEFAULT 'Naukri',
            posted_at TEXT,
            location TEXT,
            experience_required TEXT,
            salary TEXT,
            company_logo TEXT,
            matched_skills TEXT,
            missing_skills TEXT
        )
    """)
    existing = {row[1] for row in conn.execute("PRAGMA table_info(jobs)")}
    for name, definition in JOB_COLUMNS.items():
        if name not in existing:
            conn.execute(f"ALTER TABLE jobs ADD COLUMN {name} {definition}")
    conn.commit()


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    _ensure_schema(conn)
    return conn


def create_table():
    get_connection().close()


def save_job(title, company, url, source="Naukri", posted_at=None, description=None):
    """Backward-compatible single-job save used by older scripts."""
    save_live_jobs([{
        "title": title, "company": company, "apply_url": url, "source": source,
        "posted_at": posted_at, "description": description or "",
    }])


def save_live_jobs(jobs):
    """Persist fully extracted, already-scored jobs after user confirmation."""
    conn = get_connection()
    try:
        conn.executemany("""
            INSERT INTO jobs (
                title, company, url, description, skills, score, applied, source,
                posted_at, location, experience_required, salary, company_logo,
                matched_skills, missing_skills
            ) VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                title=excluded.title, company=excluded.company,
                description=excluded.description, skills=excluded.skills,
                score=excluded.score, source=excluded.source, posted_at=excluded.posted_at,
                location=excluded.location, experience_required=excluded.experience_required,
                salary=excluded.salary, company_logo=excluded.company_logo,
                matched_skills=excluded.matched_skills, missing_skills=excluded.missing_skills
        """, [(
            job.get("title", ""), job.get("company", ""), job.get("apply_url", ""),
            job.get("description", ""), json.dumps(job.get("required_skills", [])),
            job.get("match_score", 0), job.get("source", "Naukri"),
            job.get("posted_at", ""), job.get("location", ""),
            job.get("experience_required", ""), job.get("salary", ""),
            job.get("company_logo", ""), json.dumps(job.get("matched_skills", [])),
            json.dumps(job.get("missing_skills", [])),
        ) for job in jobs])
        conn.commit()
        return len(jobs)
    finally:
        conn.close()


def get_all_jobs():
    conn = get_connection()
    try:
        return conn.execute("""
            SELECT id, title, company, url, description, skills, score, applied,
                   source, posted_at, location, experience_required, salary,
                   company_logo, matched_skills, missing_skills
            FROM jobs
        """).fetchall()
    finally:
        conn.close()


def update_description(job_id, description):
    _update(job_id, "description", description)


def update_skills(job_id, skills):
    _update(job_id, "skills", skills)


def update_score(job_id, score):
    _update(job_id, "score", score)


def mark_applied(job_id):
    _update(job_id, "applied", 1)


def _update(job_id, column, value):
    conn = get_connection()
    try:
        conn.execute(f"UPDATE jobs SET {column} = ? WHERE id = ?", (value, job_id))
        conn.commit()
    finally:
        conn.close()


def get_top_jobs(limit=10):
    conn = get_connection()
    try:
        return conn.execute("""
            SELECT id, title, company, url, score FROM jobs
            WHERE applied = 0 ORDER BY score DESC LIMIT ?
        """, (limit,)).fetchall()
    finally:
        conn.close()
