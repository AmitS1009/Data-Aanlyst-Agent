from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.db.session import get_session
from app.models.entities import AnalysisJob, User
from app.services.storage import storage

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{job_id}/{kind}")
async def download_report(
    job_id: UUID,
    kind: str,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Response:
    job = await session.scalar(select(AnalysisJob).where(AnalysisJob.id == job_id, AnalysisJob.user_id == user.id))
    if job is None:
        raise HTTPException(status_code=404, detail="Analysis not found")
    uri = job.result.get("reports", {}).get(kind)
    if not uri:
        raise HTTPException(status_code=404, detail="Report not found")
    media = {"pdf": "application/pdf", "html": "text/html", "markdown": "text/markdown"}.get(kind, "application/octet-stream")
    return Response(await storage.read_bytes(uri), media_type=media)
