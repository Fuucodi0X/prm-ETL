from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from prm_etl.core.models import RunRecord


class StateStore:
    def __init__(self, db_path: str):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS checkpoints (
                    job_id TEXT PRIMARY KEY,
                    watermark_value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    ended_at TEXT,
                    row_count INTEGER NOT NULL DEFAULT 0,
                    output_file TEXT,
                    error_message TEXT
                )
                """
            )
            conn.commit()

    def get_checkpoint(self, job_id: str) -> str | None:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT watermark_value FROM checkpoints WHERE job_id = ?",
                (job_id,),
            ).fetchone()
            return row[0] if row else None

    def set_checkpoint(self, job_id: str, watermark_value: str) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO checkpoints(job_id, watermark_value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(job_id)
                DO UPDATE SET watermark_value = excluded.watermark_value, updated_at = excluded.updated_at
                """,
                (job_id, watermark_value, datetime.now(UTC).isoformat()),
            )
            conn.commit()

    def create_run(self, run: RunRecord) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO runs(run_id, job_id, status, started_at, ended_at, row_count, output_file, error_message)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run.run_id,
                    run.job_id,
                    run.status,
                    run.started_at.isoformat(),
                    run.ended_at.isoformat() if run.ended_at else None,
                    run.row_count,
                    run.output_file,
                    run.error_message,
                ),
            )
            conn.commit()

    def update_run(self, run: RunRecord) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                UPDATE runs
                SET status = ?, ended_at = ?, row_count = ?, output_file = ?, error_message = ?
                WHERE run_id = ?
                """,
                (
                    run.status,
                    run.ended_at.isoformat() if run.ended_at else None,
                    run.row_count,
                    run.output_file,
                    run.error_message,
                    run.run_id,
                ),
            )
            conn.commit()

    def list_runs(self, job_id: str, limit: int = 20) -> list[RunRecord]:
        with self._conn() as conn:
            rows = conn.execute(
                """
                SELECT run_id, job_id, status, started_at, ended_at, row_count, output_file, error_message
                FROM runs
                WHERE job_id = ?
                ORDER BY started_at DESC
                LIMIT ?
                """,
                (job_id, limit),
            ).fetchall()

        return [
            RunRecord(
                run_id=row["run_id"],
                job_id=row["job_id"],
                status=row["status"],
                started_at=datetime.fromisoformat(row["started_at"]),
                ended_at=datetime.fromisoformat(row["ended_at"]) if row["ended_at"] else None,
                row_count=row["row_count"],
                output_file=row["output_file"],
                error_message=row["error_message"],
            )
            for row in rows
        ]
