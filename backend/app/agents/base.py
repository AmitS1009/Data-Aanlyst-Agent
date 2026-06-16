from __future__ import annotations

import time
from abc import ABC, abstractmethod

from app.agents.state import AgentState
from app.observability.metrics import AGENT_LATENCY, AGENT_RUNS


class BaseAgent(ABC):
    name: str

    async def __call__(self, state: AgentState) -> AgentState:
        start = time.perf_counter()
        status = "succeeded"
        try:
            return await self.run(state)
        except Exception as exc:
            status = "failed"
            errors = state.setdefault("errors", [])
            errors.append(f"{self.name}: {exc}")
            raise
        finally:
            AGENT_RUNS.labels(agent=self.name, status=status).inc()
            AGENT_LATENCY.labels(agent=self.name).observe(time.perf_counter() - start)

    @abstractmethod
    async def run(self, state: AgentState) -> AgentState:
        raise NotImplementedError
