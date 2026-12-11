import sqlite3
from pathlib import Path

# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "data"
DATABASE_DIR.mkdir(exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "laboratory.db"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def initialize_database():

    with get_connection() as connection:

        # Samples table

        connection.execute("""
            CREATE TABLE IF NOT EXISTS samples (

                sample_id TEXT PRIMARY KEY,

                sample_type TEXT NOT NULL,

                received_at TEXT NOT NULL,

                priority TEXT NOT NULL,

                expected_turnaround_minutes INTEGER NOT NULL,

                final_status TEXT NOT NULL DEFAULT 'In Progress',

                completed_at TEXT

            )
        """)

        # Sample movements table

        connection.execute("""
            CREATE TABLE IF NOT EXISTS sample_movements (

                movement_id INTEGER PRIMARY KEY AUTOINCREMENT,

                sample_id TEXT NOT NULL,

                department TEXT NOT NULL,

                arrived_at TEXT NOT NULL,

                departed_at TEXT,

                status TEXT NOT NULL DEFAULT 'In Progress',

                notes TEXT,

                FOREIGN KEY (sample_id)
                REFERENCES samples(sample_id)
                ON DELETE CASCADE

            )
        """)

        connection.commit()