from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.state import AgentState
from app.services.llm import llm_client


class InsightGenerationAgent(BaseAgent):
    name = "insight_generation"

    async def run(self, state: AgentState) -> AgentState:
        payload = state.get("execution_result", {}).get("payload", {})
        prompt = (
            f"Question: {state['question']}\n"
            f"Tables: {payload.get('tables', {})}\n"
            "Return concise executive insights with confidence qualifiers."
        )
        summary = await llm_client.complete(
            "You explain statistical findings plainly and never invent facts beyond provided tables.",
            prompt,
            temperature=0.2,
        )
        state["summary"] = summary
        state["insights"] = payload.get("insights", []) + [summary]
        return state
