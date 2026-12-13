import sqlite3
import os

from config import Config


def get_connection():
    """Create and return a database connection."""

    os.makedirs(
        os.path.dirname(Config.DATABASE_PATH),
        exist_ok=True
    )

    connection = sqlite3.connect(
        Config.DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create required database tables."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            ats_score INTEGER NOT NULL,
            job_match_percentage INTEGER DEFAULT 0,
            analysis TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_analysis(
    filename,
    ats_score,
    job_match_percentage,
    analysis
):
    """Save an analysis result."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO analyses
        (
            filename,
            ats_score,
            job_match_percentage,
            analysis
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            filename,
            ats_score,
            job_match_percentage,
            analysis
        )
    )

    analysis_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return analysis_id


def get_analysis(analysis_id):
    """Get a single analysis by ID."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM analyses
        WHERE id = ?
        """,
        (analysis_id,)
    )

    result = cursor.fetchone()

    connection.close()

    return result


def get_all_analyses():
    """Return all previous analyses."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM analyses
        ORDER BY created_at DESC
        """
    )

    results = cursor.fetchall()

    connection.close()

    return results