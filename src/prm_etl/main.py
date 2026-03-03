from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from prm_etl.api.dependencies import AppContainer, build_container
from prm_etl.api.routes import get_container, router
from prm_etl.core.config import load_configs

logging.basicConfig(
    level=os.getenv("PRM_ETL_LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)


def _load_container() -> AppContainer:
    jobs_path = os.getenv("PRM_ETL_JOBS_CONFIG", "./config/jobs.yaml")
    system_path = os.getenv("PRM_ETL_SYSTEM_CONFIG", "./config/system.yaml")
    jobs_config, system_config = load_configs(jobs_path, system_path)
    return build_container(jobs_config, system_config)


@asynccontextmanager
async def lifespan(app: FastAPI):
    container = _load_container()
    app.state.container = container
    container.scheduler.start(container.jobs_config.jobs)
    try:
        yield
    finally:
        container.scheduler.stop()


app = FastAPI(title="PRM ETL Service", version="0.1.0", lifespan=lifespan)


@app.get("/metrics")
def metrics(container: AppContainer = Depends(lambda: app.state.container)) -> dict[str, int]:
    return {
        "configured_jobs": len(container.jobs_config.jobs),
        "enabled_jobs": len([j for j in container.jobs_config.jobs if j.enabled]),
    }


app.include_router(router)


app.dependency_overrides[get_container] = lambda: app.state.container
