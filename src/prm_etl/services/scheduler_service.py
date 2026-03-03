from __future__ import annotations

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from prm_etl.core.models import JobConfig
from prm_etl.services.extractor import JobExecutor


class SchedulerService:
    def __init__(self, executor: JobExecutor):
        self.executor = executor
        self.scheduler = BackgroundScheduler()

    def start(self, jobs: list[JobConfig]) -> None:
        for job in jobs:
            if not job.enabled:
                continue
            trigger = CronTrigger.from_crontab(job.schedule.cron)
            self.scheduler.add_job(
                func=self.executor.run_job,
                trigger=trigger,
                kwargs={"job": job},
                id=job.id,
                replace_existing=True,
            )
        self.scheduler.start()

    def stop(self) -> None:
        self.scheduler.shutdown(wait=False)
