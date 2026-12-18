import sqlite3
from contextlib import closing


# ============================================================
# SMARTNEST DATABASE INITIALIZATION
# ============================================================

def init_db(path):
    with closing(sqlite3.connect(path)) as db, db:

        db.executescript("""

            CREATE TABLE IF NOT EXISTS lights (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                room_id INTEGER NOT NULL,
                brightness INTEGER NOT NULL,
                is_on INTEGER NOT NULL CHECK(is_on IN (0,1))
            );

            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY,
                action TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            INSERT OR IGNORE INTO lights VALUES
                (1, 'Desk lamp', 1, 90, 1),
                (2, 'Ceiling light', 1, 70, 0),
                (3, 'Hallway light', 2, 25, 1);

        """)