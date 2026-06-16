from __future__ import annotations

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.cleaning import DataCleaningAgent
from app.agents.codegen import PythonCodeGenerationAgent
from app.agents.execution import SecureExecutionAgent
from app.agents.ingestion import DataIngestionAgent
from app.agents.insights import InsightGenerationAgent
from app.agents.memory import MemoryAgent
from app.agents.planning import AnalysisPlanningAgent
from app.agents.reporting import ReportGenerationAgent
from app.agents.state import AgentState
from app.agents.visualization import VisualizationAgent
from app.sandbox.docker_runner import DockerSandbox


def should_request_human_approval(state: AgentState) -> str:
    if state.get("needs_human_approval"):
        return "human_approval"
    return "codegen"


def build_analysis_graph(session: AsyncSession):
    graph = StateGraph(AgentState)
    graph.add_node("ingestion", DataIngestionAgent(session))
    graph.add_node("cleaning", DataCleaningAgent())
    graph.add_node("planning", AnalysisPlanningAgent())
    graph.add_node("codegen", PythonCodeGenerationAgent())
    graph.add_node("execution", SecureExecutionAgent(DockerSandbox()))
    graph.add_node("visualization", VisualizationAgent())
    graph.add_node("insights", InsightGenerationAgent())
    graph.add_node("report", ReportGenerationAgent())
    graph.add_node("memory", MemoryAgent(session))
    graph.add_node("human_approval", lambda state: {**state, "errors": ["Human approval required"]})

    graph.set_entry_point("ingestion")
    graph.add_edge("ingestion", "cleaning")
    graph.add_edge("cleaning", "planning")
    graph.add_conditional_edges("planning", should_request_human_approval)
    graph.add_edge("human_approval", END)
    graph.add_edge("codegen", "execution")
    graph.add_edge("execution", "visualization")
    graph.add_edge("visualization", "insights")
    graph.add_edge("insights", "report")
    graph.add_edge("report", "memory")
    graph.add_edge("memory", END)
    return graph.compile(checkpointer=MemorySaver())
