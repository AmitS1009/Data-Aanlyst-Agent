from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.state import AgentState


class DataCleaningAgent(BaseAgent):
    name = "data_cleaning"

    async def run(self, state: AgentState) -> AgentState:
        recommendations = []
        for dataset in state.get("datasets", []):
            profile = dataset.get("quality_report", {})
            if profile.get("missing_pct", 0) > 0:
                recommendations.append("Use median/mode imputation for low missingness columns.")
            if profile.get("duplicate_rows", 0) > 0:
                recommendations.append("Drop exact duplicate rows before final analysis.")
        state["cleaning_plan"] = {
            "quality_score": max(0, 100 - int(state.get("quality_report", {}).get("missing_pct", 0) * 100)),
            "recommendations": sorted(set(recommendations)),
        }
        return state
