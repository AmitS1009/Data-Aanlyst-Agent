from __future__ import annotations

from prometheus_client import Counter, Histogram

AGENT_RUNS = Counter("agent_runs_total", "Agent executions", ["agent", "status"])
AGENT_LATENCY = Histogram("agent_latency_seconds", "Agent latency", ["agent"])
SANDBOX_RUNS = Counter("sandbox_runs_total", "Sandbox executions", ["status"])
ANALYSIS_JOBS = Counter("analysis_jobs_total", "Analysis jobs", ["status"])
