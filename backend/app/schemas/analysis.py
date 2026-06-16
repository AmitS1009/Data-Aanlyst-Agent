from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedSchema


class AnalysisCreate(BaseModel):
    conversation_id: UUID | None = None
    dataset_ids: list[UUID] = Field(min_length=1)
    question: str = Field(min_length=3, max_length=4000)


class AnalysisRead(TimestampedSchema):
    conversation_id: UUID
    question: str
    status: str
    result: dict
    error: str | None


class AnalysisEvent(BaseModel):
    job_id: UUID
    event: str
    payload: dict
