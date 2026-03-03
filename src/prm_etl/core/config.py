from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

from prm_etl.core.models import JobsConfig, SystemConfig
from prm_etl.core.secrets import load_encrypted_secrets


class ConfigError(RuntimeError):
    pass


def load_yaml(path: str | Path) -> dict[str, Any]:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise ConfigError(f"Config file {path} must be a YAML object")
    return raw


def resolve_path(base_dir: Path, configured_path: str) -> str:
    path = Path(configured_path)
    if path.is_absolute():
        return str(path)
    return str((base_dir / path).resolve())


def load_configs(jobs_config_path: str, system_config_path: str) -> tuple[JobsConfig, SystemConfig]:
    jobs_path = Path(jobs_config_path).resolve()
    system_path = Path(system_config_path).resolve()

    jobs_data = load_yaml(jobs_path)
    system_data = load_yaml(system_path)

    encrypted_file = os.getenv("PRM_ETL_ENCRYPTED_SECRETS_FILE")
    encrypted_key = os.getenv("PRM_ETL_SECRETS_KEY")
    secret_overrides = load_encrypted_secrets(encrypted_file, encrypted_key)

    merged_system_data = _merge_system_with_env(system_data, secret_overrides)

    jobs = JobsConfig.model_validate(jobs_data)
    system = SystemConfig.model_validate(merged_system_data)

    _resolve_job_paths(jobs, jobs_path.parent)

    return jobs, system


def _resolve_job_paths(jobs: JobsConfig, jobs_config_dir: Path) -> None:
    for job in jobs.jobs:
        job.query.sql_file = resolve_path(jobs_config_dir, job.query.sql_file)
        job.xml.xsd_path = resolve_path(jobs_config_dir, job.xml.xsd_path)
        job.output.directory = resolve_path(jobs_config_dir, job.output.directory)


def _merge_system_with_env(system_data: dict[str, Any], secret_overrides: dict[str, str]) -> dict[str, Any]:
    data = dict(system_data)

    data.setdefault("sources", {})

    for source in ("oracle", "mysql"):
        cfg = data["sources"].setdefault(source, {})

        _assign_if_present(cfg, "host", _lookup(f"PRM_ETL_{source.upper()}_HOST", secret_overrides))
        _assign_if_present(cfg, "port", _lookup(f"PRM_ETL_{source.upper()}_PORT", secret_overrides))
        _assign_if_present(cfg, "username", _lookup(f"PRM_ETL_{source.upper()}_USER", secret_overrides))
        _assign_if_present(cfg, "password", _lookup(f"PRM_ETL_{source.upper()}_PASSWORD", secret_overrides))

        if source == "oracle":
            _assign_if_present(cfg, "service", _lookup("PRM_ETL_ORACLE_SERVICE", secret_overrides))
        if source == "mysql":
            _assign_if_present(cfg, "database", _lookup("PRM_ETL_MYSQL_DATABASE", secret_overrides))

    alerts_cfg = data.get("alerts")
    if alerts_cfg:
        _assign_if_present(alerts_cfg, "username", _lookup("PRM_ETL_SMTP_USER", secret_overrides))
        _assign_if_present(alerts_cfg, "password", _lookup("PRM_ETL_SMTP_PASSWORD", secret_overrides))

    return data


def _lookup(key: str, secret_overrides: dict[str, str]) -> str | None:
    return os.getenv(key) or secret_overrides.get(key)


def _assign_if_present(target: dict[str, Any], key: str, value: str | None) -> None:
    if value is None:
        return
    target[key] = value
