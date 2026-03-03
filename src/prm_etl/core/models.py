from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class RetryConfig(BaseModel):
    max_attempts: int = Field(default=3, ge=1, le=10)
    backoff_seconds: int = Field(default=30, ge=1, le=3600)


class ScheduleConfig(BaseModel):
    cron: str


class WatermarkConfig(BaseModel):
    column: str
    initial_value: str


class ExtractConfig(BaseModel):
    mode: Literal["incremental"] = "incremental"
    watermark: WatermarkConfig
    chunk_size: int = Field(default=5000, ge=100, le=100000)


class QueryConfig(BaseModel):
    sql_file: str
    params: dict[str, str] = Field(default_factory=dict)


class XmlConfig(BaseModel):
    root_element: str
    row_element: str = "record"
    xsd_path: str


class OutputConfig(BaseModel):
    directory: str
    filename_pattern: str = "{job_id}_{run_id}.xml"


class JobConfig(BaseModel):
    id: str
    source: Literal["oracle", "mysql"]
    enabled: bool = True
    schedule: ScheduleConfig
    extract: ExtractConfig
    query: QueryConfig
    xml: XmlConfig
    output: OutputConfig
    retry: RetryConfig
    alert_email_recipients: list[str] = Field(default_factory=list)


class JobsConfig(BaseModel):
    jobs: list[JobConfig]

    @model_validator(mode="after")
    def validate_unique_job_ids(self) -> "JobsConfig":
        ids = [job.id for job in self.jobs]
        if len(ids) != len(set(ids)):
            raise ValueError("Job ids must be unique")
        return self


class SourceCredentials(BaseModel):
    host: str
    port: int
    username: str
    password: str
    service: str | None = None
    database: str | None = None


class SourcesConfig(BaseModel):
    oracle: SourceCredentials | None = None
    mysql: SourceCredentials | None = None


class AlertConfig(BaseModel):
    smtp_host: str
    smtp_port: int = 25
    sender: str
    username: str | None = None
    password: str | None = None
    use_tls: bool = False


class RuntimeConfig(BaseModel):
    checkpoint_db_path: str = "./state/prm_etl_state.sqlite"
    run_history_limit: int = Field(default=1000, ge=100)


class SystemConfig(BaseModel):
    runtime: RuntimeConfig = Field(default_factory=RuntimeConfig)
    alerts: AlertConfig | None = None
    sources: SourcesConfig


class RunRecord(BaseModel):
    run_id: str
    job_id: str
    status: Literal["running", "success", "failed"]
    started_at: datetime
    ended_at: datetime | None = None
    row_count: int = 0
    output_file: str | None = None
    error_message: str | None = None


class TriggerResponse(BaseModel):
    run_id: str
    job_id: str
    status: str
