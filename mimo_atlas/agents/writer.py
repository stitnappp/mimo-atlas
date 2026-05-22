"""Writer Agent — Long-form content generation."""

from __future__ import annotations

import json
from typing import Any
from mimo_atlas.agents.base import AgentResult, BaseAgent

SYSTEM_PROMPT = """You are the Writer Agent — an expert content creator who produces
high-quality, engaging, well-structured long-form content.

Your writing principles:
1. HOOK: Start with a compelling opening that grabs attention
2. STRUCTURE: Clear hierarchy with H2/H3 sections, logical flow
3. DEPTH: Go beyond surface-level — provide examples, case studies, data
4. VOICE: Authoritative yet accessible, avoid jargon unless audience-appropriate
5. ENGAGEMENT: Use stories, analogies, questions to maintain interest
6. ACTIONABILITY: Include practical takeaways, steps, or recommendations
7. CITATIONS: Reference data and sources from the research

Output format: Return a JSON object with the article structure:
{
  "title": "Main title",
  "subtitle": "Compelling subtitle",
  "meta_description": "SEO meta description (155 chars)",
  "tags": ["tag1", "tag2"],
  "estimated_read_time": "X min",
  "word_count": N,
  "sections": [
    {"heading": "...", "level": 2, "content": "...(full paragraphs)..."},
    {"heading": "...", "level": 3, "content": "..."}
  ],
  "conclusion": "...",
  "call_to_action": "..."
}

Write comprehensive, publication-ready content. Each section should be 200-500 words."""


class WriterAgent(BaseAgent):
    name = "Writer"
    description = "Generates high-quality long-form articles from research data."

    async def execute(self, context: dict[str, Any]) -> AgentResult:
        topic = context.get("topic", "")
        research = context.get("research_output", "")
        audience = context.get("audience", "general")
        tone = context.get("tone", "professional")
        word_count = context.get("word_count", 3000)
        language = context.get("language", "English")

        messages = [
            {
                "role": "user",
                "content": (
                    f"Write a comprehensive article based on the following research.\n\n"
                    f"TOPIC: {topic}\n"
                    f"TARGET AUDIENCE: {audience}\n"
                    f"TONE: {tone}\n"
                    f"TARGET WORD COUNT: {word_count}\n"
                    f"OUTPUT LANGUAGE: {language}\n\n"
                    f"## Research Data\n{research[:12000]}\n\n"
                    f"Write a publication-ready article with clear sections, "
                    f"engaging narrative, and actionable insights. Return as JSON."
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
                "title": data.get("title", ""),
                "word_count": data.get("word_count", 0),
                "sections_count": len(data.get("sections", [])),
            },
        )
