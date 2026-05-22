"""Translator Agent — Multi-language content localization."""

from __future__ import annotations

import json
from typing import Any
from mimo_atlas.agents.base import AgentResult, BaseAgent

SYSTEM_PROMPT = """You are the Translator Agent — an expert in multilingual content
localization and cultural adaptation.

Your tasks:
1. TRANSLATE: Provide accurate, natural-sounding translations (not word-for-word)
2. LOCALIZE: Adapt cultural references, idioms, examples for target audience
3. PRESERVE: Maintain formatting, markdown structure, links, code blocks
4. GLOSSARY: Handle technical terms — keep English if no good translation exists
5. TONE: Match the original tone in the target language
6. SEO: Adapt keywords for target language search engines

Supported languages: English, Chinese (Simplified/Traditional), Japanese, Korean,
Spanish, French, German, Portuguese, Russian, Arabic, Indonesian, Thai, Vietnamese.

Return JSON:
{
  "target_language": "...",
  "translated_content": "full translated markdown",
  "untranslated_terms": [{"term": "...", "reason": "..."}],
  "cultural_adaptations": [{"original": "...", "adapted": "...", "reason": "..."}],
  "localized_keywords": ["..."],
  "translation_quality": 1-10,
  "confidence": 1-10
}"""


class TranslatorAgent(BaseAgent):
    name = "Translator"
    description = "Translates and localizes content for target languages."

    async def execute(self, context: dict[str, Any]) -> AgentResult:
        content = context.get("content", "")
        target_lang = context.get("target_language", "Chinese")
        source_lang = context.get("source_language", "English")

        messages = [
            {
                "role": "user",
                "content": (
                    f"Translate the following content from {source_lang} to {target_lang}. "
                    f"Localize cultural references and adapt SEO keywords.\n\n"
                    f"## Source Content\n{content[:15000]}\n\n"
                    f"Provide a natural, publication-quality translation. Return as JSON."
                ),
            }
        ]

        response = await self._call_llm(messages, system=SYSTEM_PROMPT)

        try:
            data = json.loads(response)
            score = data.get("translation_quality", 5)
        except json.JSONDecodeError:
            data = {"raw_output": response}
            score = None

        return AgentResult(
            agent_name=self.name,
            output=response,
            metadata={
                "target_language": target_lang,
                "quality_score": score,
                "cultural_adaptations": len(data.get("cultural_adaptations", [])),
            },
        )
