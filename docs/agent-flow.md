# Agent Interaction Flow

1. Orchestrator: implemented by the LangGraph workflow in `app/workflows/analysis_graph.py`.
2. Data Ingestion Agent: loads dataset metadata, schema summaries, quality reports, and PII findings.
3. Data Cleaning Agent: creates data quality recommendations and a quality score.
4. Analysis Planning Agent: selects methods and charts using deterministic rules plus an optional LLM note.
5. Python Code Generation Agent: generates constrained pandas/Plotly code from safe templates.
6. Secure Execution Agent: validates AST and runs code in Docker with resource limits.
7. Visualization Agent: extracts Plotly HTML artifacts.
8. Insight Generation Agent: turns execution tables into plain-English findings.
9. Report Generation Agent: writes HTML, PDF, and Markdown reports.
10. Memory Agent: stores a compact conversation history.

Human approval routing is present in the graph and can be triggered by policy flags before code generation.
