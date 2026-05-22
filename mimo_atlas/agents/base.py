"""Base agent class for all MiMo Atlas agents."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from mimo_atlas.api.mimo_client import MiMoClient
from mimo_atlas.config import AgentConfig


@dataclass
class AgentResult:
    agent_name: str
    output: str
    metadata: dict[str, Any] = field(default_factory=dict)
    tokens_used: int = 0

    def to_dict(self) -> dict:
        return {"agent": self.agent_name, "output": self.output, "metadata": self.metadata}


class BaseAgent(ABC):
    name: str = "base"
    description: str = ""

    def __init__(self, client: MiMoClient, config: AgentConfig) -> None:
        self.client = client
        self.config = config

    @abstractmethod
    async def execute(self, context: dict[str, Any]) -> AgentResult: ...

    async def _call_llm(self, messages: list[dict], system: str | None = None) -> str:
        return await self.client.chat(
            messages=messages,
            model=self.config.model,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
            system=system,
        )
