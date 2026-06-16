from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.base import BaseAgent
from app.agents.state import AgentState
from app.models.entities import Dataset


class DataIngestionAgent(BaseAgent):
    name = "data_ingestion"

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def run(self, state: AgentState) -> AgentState:
        rows = await self.session.scalars(select(Dataset).where(Dataset.id.in_(state["dataset_ids"])))
        datasets = [
            {
                "id": str(dataset.id),
                "name": dataset.name,
                "storage_uri": dataset.storage_uri,
                "schema_summary": dataset.schema_summary,
                "quality_report": dataset.quality_report,
                "pii_findings": dataset.pii_findings,
            }
            for dataset in rows
        ]
        state["datasets"] = datasets
        state["schema_summary"] = {"datasets": [item["schema_summary"] for item in datasets]}
        state["quality_report"] = {"datasets": [item["quality_report"] for item in datasets]}
        return state
