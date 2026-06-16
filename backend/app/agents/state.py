from __future__ import annotations

from typing import TypedDict
from uuid import UUID


class AgentState(TypedDict, total=False):
    job_id: UUID
    user_id: UUID
    conversation_id: UUID
    dataset_ids: list[UUID]
    question: str
    datasets: list[dict]
    schema_summary: dict
    quality_report: dict
    cleaning_plan: dict
    analysis_plan: dict
    generated_code: str
    execution_result: dict
    charts: list[str]
    insights: list[str]
    summary: str
    reports: dict[str, str]
    errors: list[str]
    needs_human_approval: bool
