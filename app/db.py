from datetime import datetime
from pathlib import Path

import aiosqlite

_db: aiosqlite.Connection | None = None
DB_PATH = Path(__file__).resolve().parent.parent / "todos.db"


async def init_pool() -> None:
    global _db
    if _db is None:
        _db = await aiosqlite.connect(DB_PATH)
        await _db.execute("PRAGMA journal_mode=WAL")


async def close_pool() -> None:
    global _db
    if _db is not None:
        await _db.close()
        _db = None


def get_pool() -> aiosqlite.Connection:
    if _db is None:
        raise RuntimeError("Database is not initialized")
    return _db


async def ensure_table() -> None:
    db = get_pool()
    await db.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            day TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    # Backfill older databases created before the day column existed.
    cursor = await db.execute("PRAGMA table_info(todos)")
    columns = await cursor.fetchall()
    column_names = {col[1] for col in columns}
    if "day" not in column_names:
        await db.execute("ALTER TABLE todos ADD COLUMN day TEXT NOT NULL DEFAULT 'unspecified'")

    await db.commit()


async def insert_todo(title: str, description: str | None, day: str) -> dict:
    db = get_pool()
    created_at = datetime.utcnow().isoformat()
    cursor = await db.execute(
        "INSERT INTO todos (title, description, day, created_at) VALUES (?, ?, ?, ?)",
        (title, description, day, created_at),
    )
    await db.commit()
    todo_id = cursor.lastrowid
    return {
        "id": todo_id,
        "title": title,
        "description": description,
        "day": day,
        "created_at": created_at,
    }


async def fetch_todo_by_id(todo_id: int) -> dict | None:
    db = get_pool()
    cursor = await db.execute(
        "SELECT id, title, description, day, created_at FROM todos WHERE id = ?",
        (todo_id,),
    )
    row = await cursor.fetchone()
    if row is None:
        return None
    return {
        "id": row[0],
        "title": row[1],
        "description": row[2],
        "day": row[3],
        "created_at": row[4],
    }


async def fetch_all_todos() -> list[dict]:
    db = get_pool()
    cursor = await db.execute(
        "SELECT id, title, description, day, created_at FROM todos ORDER BY id DESC"
    )
    rows = await cursor.fetchall()
    return [
        {
            "id": row[0],
            "title": row[1],
            "description": row[2],
            "day": row[3],
            "created_at": row[4],
        }
        for row in rows
    ]


async def update_todo(
    todo_id: int,
    title: str | None,
    description: str | None,
    day: str | None,
) -> dict | None:
    db = get_pool()

    updates: list[str] = []
    values: list[str | int | None] = []
    if title is not None:
        updates.append("title = ?")
        values.append(title)
    if description is not None:
        updates.append("description = ?")
        values.append(description)
    if day is not None:
        updates.append("day = ?")
        values.append(day)

    if not updates:
        return None

    values.append(todo_id)
    query = f"UPDATE todos SET {', '.join(updates)} WHERE id = ?"
    cursor = await db.execute(query, tuple(values))
    await db.commit()

    if cursor.rowcount == 0:
        return None

    return await fetch_todo_by_id(todo_id)


async def delete_todo(todo_id: int) -> bool:
    db = get_pool()
    cursor = await db.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    await db.commit()
    return cursor.rowcount > 0
