import aiosqlite
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "tracking.db")


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS generations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                template TEXT NOT NULL,
                session_id TEXT,
                has_cover_letter INTEGER DEFAULT 0
            )
        """)
        await db.commit()


async def log_generation(template: str, session_id: str = "", has_cover_letter: bool = False):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO generations (timestamp, template, session_id, has_cover_letter) VALUES (?, ?, ?, ?)",
            (datetime.now().isoformat(), template, session_id, int(has_cover_letter)),
        )
        await db.commit()


async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM generations")
        row = await cursor.fetchone()
        total = row[0] if row else 0

        cursor = await db.execute(
            "SELECT template, COUNT(*) FROM generations GROUP BY template"
        )
        by_template = {r[0]: r[1] for r in await cursor.fetchall()}

    return {"total_generated": total, "by_template": by_template}
