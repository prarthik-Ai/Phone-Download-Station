
import uuid

from database.db import get_connection


def get_all_downloads():
    """Return all downloads, newest first."""

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM downloads
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_download_by_id(download_id):
    """Return one download by its ID."""

    with get_connection() as conn:
        row = conn.execute("""
            SELECT *
            FROM downloads
            WHERE id = ?
        """, (download_id,)).fetchone()

        return dict(row) if row else None


def create_download(url, filename=None):
    """Create a new queued download record."""

    download_id = str(uuid.uuid4())

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO downloads (id, url, filename)
            VALUES (?, ?, ?)
        """, (download_id, url, filename))

    return download_id


def delete_download(download_id):
    """Delete a download record by its ID."""

    with get_connection() as conn:
        cursor = conn.execute("""
            DELETE FROM downloads
            WHERE id = ?
        """, (download_id,))

        return cursor.rowcount > 0
