from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.state import AgentState
from app.services.reports import create_reports


class ReportGenerationAgent(BaseAgent):
    name = "report_generation"

    async def run(self, state: AgentState) -> AgentState:
        result = {
            "summary": state.get("summary", ""),
            "quality_report": state.get("quality_report", {}),
            "insights": state.get("insights", []),
            "charts": state.get("charts", []),
        }
        state["reports"] = await create_reports(state["job_id"], result)
        return state
