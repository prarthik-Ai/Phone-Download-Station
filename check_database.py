
from database.db import get_connection

with get_connection() as conn:

    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    ).fetchall()

    print("\nDatabase tables:")

    for table in tables:
        print("-", table["name"])
