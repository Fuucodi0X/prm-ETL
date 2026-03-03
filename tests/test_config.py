from pathlib import Path

import pytest

from prm_etl.core.config import load_configs


def test_load_configs_resolves_relative_paths(tmp_path: Path):
    config_dir = tmp_path / "config"
    sql_dir = tmp_path / "sql"
    schema_dir = tmp_path / "schemas"
    out_dir = tmp_path / "out"
    config_dir.mkdir()
    sql_dir.mkdir()
    schema_dir.mkdir()
    out_dir.mkdir()

    (sql_dir / "job.sql").write_text("SELECT 1", encoding="utf-8")
    (schema_dir / "feed.xsd").write_text(
        """<?xml version=\"1.0\"?><xs:schema xmlns:xs=\"http://www.w3.org/2001/XMLSchema\"><xs:element name=\"Root\"/></xs:schema>""",
        encoding="utf-8",
    )

    (config_dir / "jobs.yaml").write_text(
        """
jobs:
  - id: job1
    source: oracle
    schedule: {cron: "0 1 * * *"}
    extract:
      mode: incremental
      watermark: {column: last_updated_at, initial_value: "1970-01-01"}
    query: {sql_file: "../sql/job.sql", params: {}}
    xml: {root_element: Root, row_element: Row, xsd_path: "../schemas/feed.xsd"}
    output: {directory: "../out", filename_pattern: "{job_id}.xml"}
    retry: {max_attempts: 1, backoff_seconds: 1}
""",
        encoding="utf-8",
    )

    (config_dir / "system.yaml").write_text(
        """
sources:
  oracle:
    host: localhost
    port: 1521
    username: u
    password: p
    service: XEPDB1
  mysql:
    host: localhost
    port: 3306
    username: u
    password: p
    database: test
""",
        encoding="utf-8",
    )

    jobs, _ = load_configs(str(config_dir / "jobs.yaml"), str(config_dir / "system.yaml"))

    assert Path(jobs.jobs[0].query.sql_file).exists()
    assert Path(jobs.jobs[0].xml.xsd_path).exists()
    assert Path(jobs.jobs[0].output.directory).name == "out"


def test_duplicate_job_ids_invalid(tmp_path: Path):
    config_dir = tmp_path / "config"
    config_dir.mkdir()

    (config_dir / "jobs.yaml").write_text(
        """
jobs:
  - id: dup
    source: oracle
    schedule: {cron: "0 1 * * *"}
    extract: {mode: incremental, watermark: {column: x, initial_value: "0"}}
    query: {sql_file: "a.sql", params: {}}
    xml: {root_element: R, xsd_path: "a.xsd"}
    output: {directory: "out"}
    retry: {max_attempts: 1, backoff_seconds: 1}
  - id: dup
    source: mysql
    schedule: {cron: "0 1 * * *"}
    extract: {mode: incremental, watermark: {column: x, initial_value: "0"}}
    query: {sql_file: "b.sql", params: {}}
    xml: {root_element: R, xsd_path: "b.xsd"}
    output: {directory: "out"}
    retry: {max_attempts: 1, backoff_seconds: 1}
""",
        encoding="utf-8",
    )

    (config_dir / "system.yaml").write_text(
        """
sources:
  oracle: {host: localhost, port: 1521, username: u, password: p, service: svc}
  mysql: {host: localhost, port: 3306, username: u, password: p, database: db}
""",
        encoding="utf-8",
    )

    with pytest.raises(Exception):
        load_configs(str(config_dir / "jobs.yaml"), str(config_dir / "system.yaml"))
