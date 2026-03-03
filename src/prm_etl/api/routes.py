from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from prm_etl.api.dependencies import AppContainer
from prm_etl.db.query import list_columns, list_tables

router = APIRouter()


def get_container() -> AppContainer:
    raise RuntimeError("Container dependency was not configured")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
def ready(container: AppContainer = Depends(get_container)) -> dict[str, str]:
    # Basic readiness: config loaded and state DB reachable.
    container.state_store._init_db()
    return {"status": "ready"}


@router.get("/jobs")
def list_jobs(container: AppContainer = Depends(get_container)) -> list[dict]:
    return [
        {
            "id": job.id,
            "source": job.source,
            "enabled": job.enabled,
            "schedule": job.schedule.cron,
        }
        for job in container.jobs_config.jobs
    ]


@router.post("/jobs/{job_id}/run")
def run_job(job_id: str, container: AppContainer = Depends(get_container)) -> dict:
    job = next((j for j in container.jobs_config.jobs if j.id == job_id), None)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    result = container.executor.run_job(job)
    return result.model_dump()


@router.get("/jobs/{job_id}/runs")
def list_runs(
    job_id: str,
    limit: int = Query(default=20, ge=1, le=500),
    container: AppContainer = Depends(get_container),
) -> list[dict]:
    job = next((j for j in container.jobs_config.jobs if j.id == job_id), None)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    runs = container.state_store.list_runs(job_id, limit)
    return [run.model_dump() for run in runs]


@router.get("/metadata/{source}/tables")
def get_tables(source: str, container: AppContainer = Depends(get_container)) -> list[str]:
    if source not in {"oracle", "mysql"}:
        raise HTTPException(status_code=400, detail="source must be oracle or mysql")

    with container.connector_factory.connect(source) as conn:
        return list_tables(conn, source)


@router.get("/metadata/{source}/tables/{table}/columns")
def get_columns(source: str, table: str, container: AppContainer = Depends(get_container)) -> list[dict[str, str]]:
    if source not in {"oracle", "mysql"}:
        raise HTTPException(status_code=400, detail="source must be oracle or mysql")

    with container.connector_factory.connect(source) as conn:
        return list_columns(conn, source, table)
