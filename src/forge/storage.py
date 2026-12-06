"""Async SQLite event store."""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import aiosqlite
from forge.models import RunRecord, RunStatus


class Store:
    def __init__(self, url: str) -> None:
        prefix = "sqlite+aiosqlite:///"
        if not url.startswith(prefix):
            raise ValueError("Only local SQLite is supported by this MVP")
        self.path = url.removeprefix(prefix)
        if self.path == ":memory:":
            raise ValueError("In-memory SQLite is unsupported; use a persistent database path")

    async def initialize(self) -> None:
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(self.path) as db:
            await db.executescript("""
                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY, prompt TEXT NOT NULL, status TEXT NOT NULL,
                    created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                    step_count INTEGER NOT NULL DEFAULT 0, summary TEXT NOT NULL DEFAULT '', error TEXT
                );
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL,
                    kind TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT NOT NULL,
                    FOREIGN KEY(run_id) REFERENCES runs(id)
                );
            """)
            await db.commit()

    async def create_run(self, run: RunRecord) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute("INSERT INTO runs VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (run.id, run.prompt, run.status.value, run.created_at.isoformat(),
                 run.updated_at.isoformat(), run.step_count, run.summary, run.error))
            await db.commit()
        await self.event(run.id, "run_created", {"prompt": run.prompt})

    async def event(self, run_id: str, kind: str, payload: dict[str, Any]) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute("INSERT INTO events(run_id, kind, payload, created_at) VALUES (?, ?, ?, ?)",
                (run_id, kind, json.dumps(payload, ensure_ascii=False), datetime.now(timezone.utc).isoformat()))
            await db.commit()

    async def update_run(self, run: RunRecord) -> None:
        run.updated_at = datetime.now(timezone.utc)
        async with aiosqlite.connect(self.path) as db:
            await db.execute("UPDATE runs SET status=?, updated_at=?, step_count=?, summary=?, error=? WHERE id=?",
                (run.status.value, run.updated_at.isoformat(), run.step_count, run.summary, run.error, run.id))
            await db.commit()

    async def get_run(self, run_id: str) -> RunRecord | None:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute("SELECT * FROM runs WHERE id=?", (run_id,))
            row = await cur.fetchone()
        if row is None:
            return None
        return RunRecord(id=row["id"], prompt=row["prompt"], status=RunStatus(row["status"]),
            created_at=datetime.fromisoformat(row["created_at"]), updated_at=datetime.fromisoformat(row["updated_at"]),
            step_count=row["step_count"], summary=row["summary"], error=row["error"])

    async def list_runs(self, limit: int = 50) -> list[RunRecord]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute("SELECT * FROM runs ORDER BY created_at DESC LIMIT ?", (limit,))
            rows = await cur.fetchall()
        return [RunRecord(id=r["id"], prompt=r["prompt"], status=RunStatus(r["status"]),
            created_at=datetime.fromisoformat(r["created_at"]), updated_at=datetime.fromisoformat(r["updated_at"]),
            step_count=r["step_count"], summary=r["summary"], error=r["error"]) for r in rows]
