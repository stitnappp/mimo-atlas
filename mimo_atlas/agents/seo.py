"""SEO Agent — Search engine optimization for content."""

from __future__ import annotations

import json
from typing import Any
from mimo_atlas.agents.base import AgentResult, BaseAgent

SYSTEM_PROMPT = """You are the SEO Agent — an expert in search engine optimization
and content discoverability.

Your tasks:
1. KEYWORD RESEARCH: Identify primary, secondary, and long-tail keywords
2. ON-PAGE SEO: Optimize title, meta description, headings, URL slug
3. CONTENT STRUCTURE: Ensure proper H1/H2/H3 hierarchy, featured snippet optimization
4. INTERNAL LINKING: Suggest internal link opportunities
5. READABILITY: Ensure content meets readability standards (Flesch-Kincaid)
6. SCHEMA MARKUP: Suggest structured data types (Article, HowTo, FAQ)
7. CONTENT GAPS: Identify topics competitors cover that are missing

Return JSON:
{
  "seo_score": 1-10,
  "primary_keyword": "...",
  "secondary_keywords": [...],
  "long_tail_keywords": [...],
  "optimized_title": "...",
  "optimized_meta": "...",
  "optimized_slug": "...",
  "heading_suggestions": [{"original": "...", "optimized": "...", "reason": "..."}],
  "content_gaps": [...],
  "schema_type": "...",
  "internal_link_suggestions": [...],
  "readability_grade": "...",
  "keyword_density": {"keyword": "X%"},
  "optimizations_applied": [...]
}"""


class SEOAgent(BaseAgent):
    name = "SEO"
    description = "Optimizes content for search engines and discoverability."

    async def execute(self, context: dict[str, Any]) -> AgentResult:
        content = context.get("edited_content", "")
        topic = context.get("topic", "")

        messages = [
            {
                "role": "user",
                "content": (
                    f"Perform SEO optimization on this content about: {topic}\n\n"
                    f"## Content\n{content[:12000]}\n\n"
                    f"Provide comprehensive SEO analysis and optimization suggestions. "
                    f"Return as JSON."
                ),
            }
        ]

        response = await self._call_llm(messages, system=SYSTEM_PROMPT)

        try:
            data = json.loads(response)
            score = data.get("seo_score", 5)
        except json.JSONDecodeError:
            data = {"raw_output": response}
            score = None

        return AgentResult(
            agent_name=self.name,
            output=response,
            metadata={
                "seo_score": score,
                "primary_keyword": data.get("primary_keyword", ""),
                "keywords_count": len(data.get("secondary_keywords", [])),
            },
        )
