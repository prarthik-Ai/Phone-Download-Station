
import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager


# Permanent Windows application-data directory
APP_DATA_DIR = (
    Path(os.environ["LOCALAPPDATA"])
    if os.environ.get("LOCALAPPDATA")
    else Path.home() / "AppData" / "Local"
) / "PhoneDownloadStation"

DATABASE_PATH = APP_DATA_DIR / "pds.db"
DOWNLOADS_DIR = APP_DATA_DIR / "downloads"


def prepare_storage():
    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_connection():
    prepare_storage()

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def init_db():
    prepare_storage()

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS downloads (
                id TEXT PRIMARY KEY,
                url TEXT NOT NULL,
                filename TEXT,
                status TEXT NOT NULL DEFAULT 'queued',
                progress REAL NOT NULL DEFAULT 0,
                total_bytes INTEGER DEFAULT 0,
                downloaded_bytes INTEGER DEFAULT 0,
                speed_bytes INTEGER DEFAULT 0,
                eta_seconds INTEGER,
                error_message TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                completed_at TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS connection_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event TEXT NOT NULL,
                details TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

    print(f"PDS database initialized: {DATABASE_PATH}")


if __name__ == "__main__":
    init_db()
