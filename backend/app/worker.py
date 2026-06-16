from __future__ import annotations

import asyncio
from uuid import UUID

from celery import Celery

from app.core.config import settings
from app.db.session import AsyncSessionFactory
from app.services.analysis_runner import run_analysis_job

celery_app = Celery("data_analyst_agents", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_routes = {"app.worker.run_analysis_task": {"queue": "analysis"}}


@celery_app.task(name="app.worker.run_analysis_task", autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def run_analysis_task(job_id: str, dataset_ids: list[str]) -> None:
    async def _run() -> None:
        async with AsyncSessionFactory() as session:
            await run_analysis_job(session, UUID(job_id), [UUID(item) for item in dataset_ids])

    asyncio.run(_run())
