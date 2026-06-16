from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.state import AgentState
from app.services.llm import llm_client


class AnalysisPlanningAgent(BaseAgent):
    name = "analysis_planning"

    async def run(self, state: AgentState) -> AgentState:
        question = state["question"].lower()
        methods = ["descriptive_statistics"]
        charts = ["histogram", "bar"]
        if any(word in question for word in ["trend", "time", "forecast", "revenue next"]):
            methods.extend(["time_series", "forecasting"])
            charts.append("line")
        if "anomal" in question or "outlier" in question:
            methods.append("outlier_detection")
            charts.append("box")
        if "predict" in question or "classification" in question:
            methods.append("machine_learning")
        prompt = (
            "Create a concise JSON-like analysis plan for this dataset schema and user question. "
            f"Question: {state['question']}\nSchema: {state.get('schema_summary', {})}"
        )
        llm_notes = await llm_client.complete(
            "You are an expert data analysis planning agent. Avoid unsafe actions.",
            prompt,
            temperature=0.1,
        )
        state["analysis_plan"] = {"methods": sorted(set(methods)), "charts": sorted(set(charts)), "notes": llm_notes}
        return state
