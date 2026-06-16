from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel

from app.schemas.common import TimestampedSchema


class DatasetRead(TimestampedSchema):
    name: str
    version: int
    content_type: str
    size_bytes: int
    schema_summary: dict
    pii_findings: dict
    quality_report: dict


class DatasetPreview(BaseModel):
    dataset_id: UUID
    columns: list[str]
    rows: list[dict]
    schema_summary: dict
