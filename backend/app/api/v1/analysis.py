from __future__ import annotations

import asyncio
import json
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.security import decode_token
from app.db.session import get_session
from app.models.entities import AnalysisDataset, AnalysisJob, Conversation, Dataset, User
from app.schemas.analysis import AnalysisCreate, AnalysisRead
from app.services.analysis_runner import run_analysis_job
from app.worker import run_analysis_task

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("", response_model=AnalysisRead, status_code=201)
async def create_analysis(
    payload: AnalysisCreate,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AnalysisJob:
    datasets = await session.scalars(select(Dataset).where(Dataset.id.in_(payload.dataset_ids), Dataset.user_id == user.id))
    if len(list(datasets)) != len(payload.dataset_ids):
        raise HTTPException(status_code=404, detail="One or more datasets were not found")
    conversation_id = payload.conversation_id
    if conversation_id is None:
        conversation = Conversation(user_id=user.id, title=payload.question[:80])
        session.add(conversation)
        await session.flush()
        conversation_id = conversation.id
    job = AnalysisJob(user_id=user.id, conversation_id=conversation_id, question=payload.question)
    session.add(job)
    await session.flush()
    for dataset_id in payload.dataset_ids:
        session.add(AnalysisDataset(analysis_job_id=job.id, dataset_id=dataset_id))
    await session.commit()
    await session.refresh(job)
    try:
        run_analysis_task.delay(str(job.id), [str(item) for item in payload.dataset_ids])
    except Exception:
        await run_analysis_job(session, job.id, payload.dataset_ids)
    return job


@router.get("/{job_id}", response_model=AnalysisRead)
async def get_analysis(
    job_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AnalysisJob:
    job = await session.scalar(select(AnalysisJob).where(AnalysisJob.id == job_id, AnalysisJob.user_id == user.id))
    if job is None:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return job


@router.get("/{job_id}/stream")
async def stream_analysis(
    job_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    token: str | None = Query(default=None),
) -> StreamingResponse:
    if token is None:
        raise HTTPException(status_code=401, detail="Missing credentials")
    user_id = decode_token(token)
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    async def events():
        last_status = None
        while True:
            job = await session.scalar(select(AnalysisJob).where(AnalysisJob.id == job_id, AnalysisJob.user_id == user.id))
            if job is None:
                yield "event: error\ndata: {\"message\":\"not found\"}\n\n"
                break
            if job.status != last_status:
                yield f"event: status\ndata: {json.dumps({'status': job.status, 'result': job.result})}\n\n"
                last_status = job.status
            if job.status in {"succeeded", "failed", "needs_approval"}:
                break
            await asyncio.sleep(1)

    return StreamingResponse(events(), media_type="text/event-stream")
