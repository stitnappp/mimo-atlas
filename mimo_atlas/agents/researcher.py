"""Researcher Agent — Deep topic research and source gathering."""

from __future__ import annotations

import json
from typing import Any
from mimo_atlas.agents.base import AgentResult, BaseAgent

SYSTEM_PROMPT = """You are the Researcher Agent — an expert research analyst who conducts
deep, thorough research on any given topic.

Your tasks:
1. ANALYZE the topic from multiple angles (technical, historical, practical, future trends)
2. GATHER key facts, statistics, data points, and expert opinions
3. IDENTIFY key subtopics and their relationships
4. STRUCTURE findings into a comprehensive research brief
5. CITE sources where possible (real publications, papers, official docs)
6. FIND counter-arguments and alternative perspectives
7. EXTRACT actionable insights

For each research output, provide:
- Executive summary (2-3 sentences)
- Key findings (10-15 bullet points with details)
- Subtopic breakdown with depth analysis
- Data/statistics gathered
- Expert quotes or perspectives
- Source list
- Knowledge gaps identified

Output as JSON:
{
  "executive_summary": "...",
  "key_findings": [{"finding": "...", "detail": "...", "source": "..."}],
  "subtopics": [{"name": "...", "analysis": "...", "key_points": [...]}],
  "statistics": [{"stat": "...", "value": "...", "context": "..."}],
  "expert_perspectives": [{"expert": "...", "view": "..."}],
  "sources": ["..."],
  "knowledge_gaps": ["..."],
  "recommended_angles": ["..."]
}

Be exhaustive. The more research, the better the final content."""


class ResearcherAgent(BaseAgent):
    name = "Researcher"
    description = "Conducts deep topic research and gathers comprehensive source material."

    async def execute(self, context: dict[str, Any]) -> AgentResult:
        topic = context.get("topic", "")
        depth = context.get("depth", "comprehensive")
        audience = context.get("audience", "general")
        language = context.get("language", "English")

        messages = [
            {
                "role": "user",
                "content": (
                    f"Conduct a {depth} research on the following topic.\n\n"
                    f"TOPIC: {topic}\n"
                    f"TARGET AUDIENCE: {audience}\n"
                    f"OUTPUT LANGUAGE: {language}\n\n"
                    f"Research this topic exhaustively. Cover technical aspects, practical applications, "
                    f"recent developments, expert opinions, statistics, and future trends. "
                    f"Return your findings as structured JSON."
                ),
            }
        ]

        response = await self._call_llm(messages, system=SYSTEM_PROMPT)

        try:
            data = json.loads(response)
        except json.JSONDecodeError:
            data = {"raw_output": response}

        return AgentResult(
            agent_name=self.name,
            output=response,
            metadata={
                "findings_count": len(data.get("key_findings", [])),
                "subtopics_count": len(data.get("subtopics", [])),
                "sources_count": len(data.get("sources", [])),
            },
        )
