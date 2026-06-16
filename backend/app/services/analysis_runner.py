from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.state import AgentState
from app.models.entities import AnalysisJob, Artifact, ArtifactType, JobStatus
from app.observability.metrics import ANALYSIS_JOBS
from app.workflows.analysis_graph import build_analysis_graph


async def run_analysis_job(session: AsyncSession, job_id: UUID, dataset_ids: list[UUID]) -> AnalysisJob:
    job = await session.scalar(select(AnalysisJob).where(AnalysisJob.id == job_id))
    if job is None:
        raise ValueError("Analysis job not found")
    job.status = JobStatus.RUNNING.value
    await session.commit()
    graph = build_analysis_graph(session)
    state: AgentState = {
        "job_id": job.id,
        "user_id": job.user_id,
        "conversation_id": job.conversation_id,
        "dataset_ids": dataset_ids,
        "question": job.question,
        "errors": [],
    }
    try:
        final_state = await graph.ainvoke(
            state,
            config={"configurable": {"thread_id": str(job.id)}},
        )
        if final_state.get("errors"):
            job.status = JobStatus.NEEDS_APPROVAL.value if final_state.get("needs_human_approval") else JobStatus.FAILED.value
            job.error = "; ".join(final_state["errors"])
        else:
            job.status = JobStatus.SUCCEEDED.value
            job.result = {
                "summary": final_state.get("summary", ""),
                "insights": final_state.get("insights", []),
                "charts": final_state.get("charts", []),
                "reports": final_state.get("reports", {}),
                "execution": final_state.get("execution_result", {}),
                "analysis_plan": final_state.get("analysis_plan", {}),
                "cleaning_plan": final_state.get("cleaning_plan", {}),
            }
            for kind, uri in final_state.get("reports", {}).items():
                session.add(
                    Artifact(
                        job_id=job.id,
                        artifact_type={
                            "html": ArtifactType.REPORT_HTML.value,
                            "pdf": ArtifactType.REPORT_PDF.value,
                            "markdown": ArtifactType.REPORT_MD.value,
                        }.get(kind, ArtifactType.LOG.value),
                        storage_uri=uri,
                        artifact_metadata={"kind": kind},
                    )
                )
        ANALYSIS_JOBS.labels(status=job.status).inc()
        await session.commit()
        await session.refresh(job)
        return job
    except Exception as exc:
        job.status = JobStatus.FAILED.value
        job.error = str(exc)
        ANALYSIS_JOBS.labels(status="failed").inc()
        await session.commit()
        raise
