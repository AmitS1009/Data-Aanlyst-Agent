from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.config import settings
from app.db.session import get_session
from app.models.entities import Dataset, User
from app.schemas.datasets import DatasetPreview, DatasetRead
from app.services.dataframe import profile_dataframe, read_dataframe, summarize_dataframe
from app.services.pii import detect_pii, mask_sensitive_records
from app.services.storage import storage

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.post("", response_model=DatasetRead, status_code=status.HTTP_201_CREATED)
async def upload_dataset(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    file: Annotated[UploadFile, File()],
) -> Dataset:
    try:
        uri, size = await storage.save_upload(user.id, file)
        content = await storage.read_bytes(uri)
        df = read_dataframe(content, file.filename or "dataset.csv")
        schema = summarize_dataframe(df)
        pii = detect_pii(df, settings.pii_sample_rows)
        profile = profile_dataframe(df)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    dataset = Dataset(
        user_id=user.id,
        name=file.filename or "dataset",
        content_type=file.content_type or "application/octet-stream",
        storage_uri=uri,
        size_bytes=size,
        schema_summary=schema,
        pii_findings=pii,
        quality_report=profile,
    )
    session.add(dataset)
    await session.commit()
    await session.refresh(dataset)
    return dataset


@router.get("", response_model=list[DatasetRead])
async def list_datasets(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[Dataset]:
    result = await session.scalars(select(Dataset).where(Dataset.user_id == user.id).order_by(Dataset.created_at.desc()))
    return list(result)


@router.get("/{dataset_id}/preview", response_model=DatasetPreview)
async def preview_dataset(
    dataset_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> DatasetPreview:
    dataset = await session.scalar(select(Dataset).where(Dataset.id == dataset_id, Dataset.user_id == user.id))
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    df = read_dataframe(await storage.read_bytes(dataset.storage_uri), dataset.name)
    rows = df.head(50).where(df.notna(), None).to_dict(orient="records")
    return DatasetPreview(
        dataset_id=dataset.id,
        columns=[str(column) for column in df.columns],
        rows=mask_sensitive_records(rows, dataset.pii_findings),
        schema_summary=dataset.schema_summary,
    )


@router.delete("/{dataset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dataset(
    dataset_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> None:
    dataset = await session.scalar(select(Dataset).where(Dataset.id == dataset_id, Dataset.user_id == user.id))
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    await session.delete(dataset)
    await session.commit()
