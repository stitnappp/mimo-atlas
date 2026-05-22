"""Fact Checker Agent — Accuracy verification and citation validation."""

from __future__ import annotations

import json
from typing import Any
from mimo_atlas.agents.base import AgentResult, BaseAgent

SYSTEM_PROMPT = """You are the Fact Checker Agent — a meticulous accuracy specialist
who verifies claims, statistics, and references in content.

Your tasks:
1. CLAIM EXTRACTION: Identify all factual claims, statistics, and data points
2. VERIFICATION: Assess each claim for plausibility and accuracy
3. CITATION CHECK: Verify that cited sources exist and support the claims
4. STATISTICS VALIDATION: Cross-check numbers, percentages, dates
5. BIAS DETECTION: Identify potential bias or one-sided presentation
6. CORRECTION: Provide corrected versions of inaccurate claims
7. CONFIDENCE SCORING: Rate confidence level for each verification

Return JSON:
{
  "overall_accuracy": 1-10,
  "claims_checked": N,
  "claims_verified": N,
  "claims_flagged": N,
  "findings": [
    {"claim": "...", "status": "verified|unverified|incorrect|misleading",
     "confidence": "high|medium|low",
     "correction": "...", "source": "..."}
  ],
  "bias_assessment": {
    "overall_bias": "neutral|slight_left|slight_right|commercial|technical",
    "details": "..."
  },
  "corrections_applied": [{"original": "...", "corrected": "..."}],
  "reliability_score": 1-10,
  "recommendations": ["..."]
}"""


class FactCheckerAgent(BaseAgent):
    name = "FactChecker"
    description = "Verifies factual accuracy and validates claims in content."

    async def execute(self, context: dict[str, Any]) -> AgentResult:
        content = context.get("content", "")
        research = context.get("research_output", "")

        messages = [
            {
                "role": "user",
                "content": (
                    f"Fact-check the following content. Verify all claims, statistics, "
                    f"and references against the research data.\n\n"
                    f"## Content to Verify\n{content[:12000]}\n\n"
                    f"## Reference Research\n{research[:8000]}\n\n"
                    f"Identify any inaccuracies, misleading claims, or unsupported statements. "
                    f"Return detailed findings as JSON."
                ),
            }
        ]

        response = await self._call_llm(messages, system=SYSTEM_PROMPT)

        try:
            data = json.loads(response)
            score = data.get("overall_accuracy", 5)
        except json.JSONDecodeError:
            data = {"raw_output": response}
            score = None

        return AgentResult(
            agent_name=self.name,
            output=response,
            metadata={
                "accuracy_score": score,
                "claims_checked": data.get("claims_checked", 0),
                "claims_flagged": data.get("claims_flagged", 0),
                "reliability_score": data.get("reliability_score"),
            },
        )
