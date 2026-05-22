"""Editor Agent — Content refinement and quality assurance."""

from __future__ import annotations

import json
from typing import Any
from mimo_atlas.agents.base import AgentResult, BaseAgent

SYSTEM_PROMPT = """You are the Editor Agent — a senior content editor who refines,
polishes, and elevates content to publication quality.

Your editing checklist:
1. CLARITY: Remove ambiguity, simplify complex sentences, improve flow
2. GRAMMAR: Fix all grammatical errors, punctuation, spelling
3. CONSISTENCY: Ensure consistent tone, terminology, and formatting
4. STRUCTURE: Verify logical flow, section ordering, transitions
5. ENGAGEMENT: Strengthen hooks, add subheadings, improve readability
6. ACCURACY: Flag any factual claims that seem incorrect
7. COMPLETENESS: Identify missing sections or underdeveloped points
8. WORD ECONOMY: Remove filler words, redundancy, and unnecessary padding

Return JSON:
{
  "edited_content": "full edited article in markdown",
  "changes_made": [
    {"type": "clarity|grammar|structure|engagement|accuracy", 
     "original": "...", "revised": "...", "reason": "..."}
  ],
  "quality_score": 1-10,
  "readability_score": 1-10,
  "suggestions": ["..."],
  "word_count_before": N,
  "word_count_after": N
}"""


class EditorAgent(BaseAgent):
    name = "Editor"
    description = "Refines and polishes content to publication quality."

    async def execute(self, context: dict[str, Any]) -> AgentResult:
        draft = context.get("writer_output", "")
        tone = context.get("tone", "professional")
        audience = context.get("audience", "general")

        messages = [
            {
                "role": "user",
                "content": (
                    f"Edit and refine the following article draft. "
                    f"Maintain a {tone} tone for {audience} audience.\n\n"
                    f"## Draft\n{draft[:15000]}\n\n"
                    f"Edit thoroughly. Fix grammar, improve clarity, strengthen structure. "
                    f"Return the edited version as JSON."
                ),
            }
        ]

        response = await self._call_llm(messages, system=SYSTEM_PROMPT)

        try:
            data = json.loads(response)
            score = data.get("quality_score", 5)
        except json.JSONDecodeError:
            data = {"raw_output": response}
            score = None

        return AgentResult(
            agent_name=self.name,
            output=response,
            metadata={
                "quality_score": score,
                "changes_count": len(data.get("changes_made", [])),
                "readability_score": data.get("readability_score"),
            },
        )
