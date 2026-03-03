from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
from typing import Any

from prm_etl.core.models import JobConfig


def read_sql(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def render_sql(sql_template: str, parameters: dict[str, Any]) -> str:
    return sql_template.format(**parameters)


def stream_query_rows(conn: Any, sql: str, chunk_size: int) -> Generator[list[dict[str, Any]], None, None]:
    cursor = conn.cursor()
    cursor.execute(sql)
    columns = [desc[0].lower() for desc in cursor.description]

    try:
        while True:
            rows = cursor.fetchmany(chunk_size)
            if not rows:
                break
            yield [dict(zip(columns, row)) for row in rows]
    finally:
        cursor.close()


def build_job_sql(job: JobConfig, checkpoint: str | None) -> str:
    sql_template = read_sql(job.query.sql_file)
    params = dict(job.query.params)
    params["watermark_column"] = job.extract.watermark.column
    params["watermark_value"] = checkpoint or job.extract.watermark.initial_value
    return render_sql(sql_template, params)


def list_tables(conn: Any, source: str) -> list[str]:
    cursor = conn.cursor()
    try:
        if source == "oracle":
            cursor.execute("SELECT table_name FROM user_tables ORDER BY table_name")
        elif source == "mysql":
            cursor.execute("SHOW TABLES")
        else:
            raise ValueError(f"Unsupported source {source}")
        return [row[0] for row in cursor.fetchall()]
    finally:
        cursor.close()


def list_columns(conn: Any, source: str, table: str) -> list[dict[str, str]]:
    cursor = conn.cursor()
    try:
        if source == "oracle":
            cursor.execute(
                "SELECT column_name, data_type FROM user_tab_columns WHERE table_name = :1 ORDER BY column_id",
                [table.upper()],
            )
        elif source == "mysql":
            cursor.execute(f"DESCRIBE `{table}`")
        else:
            raise ValueError(f"Unsupported source {source}")

        rows = cursor.fetchall()

        if source == "oracle":
            return [{"name": r[0], "type": r[1]} for r in rows]
        return [{"name": r[0], "type": r[1]} for r in rows]
    finally:
        cursor.close()
