from __future__ import annotations

from app.agents.base import BaseAgent
from app.agents.state import AgentState
from app.sandbox.docker_runner import DockerSandbox


class SecureExecutionAgent(BaseAgent):
    name = "secure_execution"

    def __init__(self, sandbox: DockerSandbox) -> None:
        self.sandbox = sandbox

    async def run(self, state: AgentState) -> AgentState:
        dataset = state["datasets"][0]
        state["execution_result"] = await self.sandbox.execute(
            code=state["generated_code"],
            dataset_uri=dataset["storage_uri"],
        )
        return state
