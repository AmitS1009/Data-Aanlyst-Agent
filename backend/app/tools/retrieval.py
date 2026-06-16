from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities import Dataset


async def retrieve_dataset_metadata(session: AsyncSession, dataset_ids: list[UUID]) -> list[dict]:
    rows = await session.scalars(select(Dataset).where(Dataset.id.in_(dataset_ids)))
    return [{"id": str(row.id), "schema": row.schema_summary, "quality": row.quality_report} for row in rows]
