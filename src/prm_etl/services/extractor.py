from __future__ import annotations

import logging
import time
import uuid
from datetime import UTC, datetime

from prm_etl.core.models import JobConfig, RunRecord, TriggerResponse
from prm_etl.db.connectors import DBConnectorFactory
from prm_etl.db.query import build_job_sql, stream_query_rows
from prm_etl.services.alerts import send_failure_alert
from prm_etl.services.output import publish_xml_atomically
from prm_etl.services.state_store import StateStore
from prm_etl.services.xml_service import validate_xml, build_xml

logger = logging.getLogger(__name__)


class JobExecutor:
    def __init__(self, state_store: StateStore, connector_factory: DBConnectorFactory, alert_config):
        self.state_store = state_store
        self.connector_factory = connector_factory
        self.alert_config = alert_config

    def run_job(self, job: JobConfig) -> TriggerResponse:
        run_id = str(uuid.uuid4())
        run = RunRecord(
            run_id=run_id,
            job_id=job.id,
            status="running",
            started_at=datetime.now(UTC),
        )
        self.state_store.create_run(run)

        attempts = 0
        last_error: Exception | None = None
        while attempts < job.retry.max_attempts:
            attempts += 1
            try:
                row_count, output_path, new_watermark = self._execute_once(job, run_id)
                run.status = "success"
                run.row_count = row_count
                run.output_file = output_path
                run.ended_at = datetime.now(UTC)
                self.state_store.update_run(run)
                if new_watermark is not None:
                    self.state_store.set_checkpoint(job.id, new_watermark)
                logger.info("Job %s run %s completed with %s rows", job.id, run_id, row_count)
                return TriggerResponse(run_id=run_id, job_id=job.id, status="success")
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                logger.exception("Job %s run %s attempt %s failed", job.id, run_id, attempts)
                if attempts < job.retry.max_attempts:
                    time.sleep(job.retry.backoff_seconds)

        run.status = "failed"
        run.error_message = str(last_error) if last_error else "Unknown error"
        run.ended_at = datetime.now(UTC)
        self.state_store.update_run(run)

        if self.alert_config:
            try:
                send_failure_alert(
                    alert_config=self.alert_config,
                    recipients=job.alert_email_recipients,
                    subject=f"PRM ETL job failed: {job.id}",
                    body=f"Run {run_id} failed after {job.retry.max_attempts} attempts. Error: {run.error_message}",
                )
            except Exception:  # noqa: BLE001
                logger.exception("Failed to send alert for job %s run %s", job.id, run_id)

        return TriggerResponse(run_id=run_id, job_id=job.id, status="failed")

    def _execute_once(self, job: JobConfig, run_id: str) -> tuple[int, str, str | None]:
        checkpoint = self.state_store.get_checkpoint(job.id)
        sql = build_job_sql(job, checkpoint)

        rows: list[dict] = []
        max_watermark = checkpoint

        with self.connector_factory.connect(job.source) as conn:
            for chunk in stream_query_rows(conn, sql, job.extract.chunk_size):
                rows.extend(chunk)
                max_watermark = _extract_max_watermark(
                    chunk,
                    job.extract.watermark.column,
                    max_watermark,
                )

        xml_payload = build_xml(job.xml.root_element, job.xml.row_element, rows)
        validate_xml(xml_payload, job.xml.xsd_path)

        filename = job.output.filename_pattern.format(
            job_id=job.id,
            run_id=run_id,
            timestamp=datetime.now(UTC).strftime("%Y%m%d%H%M%S"),
        )
        path = publish_xml_atomically(job.output.directory, filename, xml_payload)
        return len(rows), path, max_watermark


def _extract_max_watermark(
    rows: list[dict],
    watermark_column: str,
    current_max: str | None,
) -> str | None:
    values = [str(row[watermark_column]) for row in rows if row.get(watermark_column) is not None]
    if not values:
        return current_max

    local_max = max(values)
    if current_max is None:
        return local_max
    return max(current_max, local_max)
