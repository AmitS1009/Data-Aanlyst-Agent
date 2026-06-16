from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.base import BaseAgent
from app.agents.state import AgentState
from app.models.entities import Conversation


class MemoryAgent(BaseAgent):
    name = "memory"

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def run(self, state: AgentState) -> AgentState:
        conversation = await self.session.scalar(
            select(Conversation).where(Conversation.id == state["conversation_id"])
        )
        if conversation:
            history = conversation.memory.get("history", [])
            history.append(
                {
                    "question": state["question"],
                    "summary": state.get("summary", ""),
                    "dataset_ids": [str(item) for item in state["dataset_ids"]],
                }
            )
            conversation.memory = {"history": history[-20:]}
            await self.session.commit()
        return state
