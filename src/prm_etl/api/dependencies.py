from __future__ import annotations

from dataclasses import dataclass

from prm_etl.core.models import JobsConfig, SystemConfig
from prm_etl.db.connectors import DBConnectorFactory
from prm_etl.services.extractor import JobExecutor
from prm_etl.services.scheduler_service import SchedulerService
from prm_etl.services.state_store import StateStore


@dataclass
class AppContainer:
    jobs_config: JobsConfig
    system_config: SystemConfig
    state_store: StateStore
    connector_factory: DBConnectorFactory
    executor: JobExecutor
    scheduler: SchedulerService


def build_container(jobs_config: JobsConfig, system_config: SystemConfig) -> AppContainer:
    state_store = StateStore(system_config.runtime.checkpoint_db_path)
    connector_factory = DBConnectorFactory(system_config.sources.oracle, system_config.sources.mysql)
    executor = JobExecutor(state_store, connector_factory, system_config.alerts)
    scheduler = SchedulerService(executor)

    return AppContainer(
        jobs_config=jobs_config,
        system_config=system_config,
        state_store=state_store,
        connector_factory=connector_factory,
        executor=executor,
        scheduler=scheduler,
    )
