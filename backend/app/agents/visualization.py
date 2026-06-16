from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.state import AgentState


class VisualizationAgent(BaseAgent):
    name = "visualization"

    async def run(self, state: AgentState) -> AgentState:
        payload = state.get("execution_result", {}).get("payload", {})
        state["charts"] = payload.get("charts", [])
        return state
