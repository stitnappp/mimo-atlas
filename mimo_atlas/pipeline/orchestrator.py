"""Pipeline Orchestrator — Coordinates all content agents in sequence & parallel."""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from mimo_atlas.agents.base import AgentResult
from mimo_atlas.agents.editor import EditorAgent
from mimo_atlas.agents.factchecker import FactCheckerAgent
from mimo_atlas.agents.researcher import ResearcherAgent
from mimo_atlas.agents.seo import SEOAgent
from mimo_atlas.agents.translator import TranslatorAgent
from mimo_atlas.agents.writer import WriterAgent
from mimo_atlas.api.mimo_client import MiMoClient, MiMoConfig
from mimo_atlas.config import AppConfig
from mimo_atlas.utils.output import format_token_report

console = Console()


@dataclass
class PipelineResult:
    topic: str
    agent_results: dict[str, AgentResult]
    final_content: str
    translations: dict[str, str]
    total_tokens: int
    total_time_ms: float

    def to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "total_tokens": self.total_tokens,
            "total_time_ms": self.total_time_ms,
            "agents": {k: v.to_dict() for k, v in self.agent_results.items()},
            "translations": list(self.translations.keys()),
        }


class PipelineOrchestrator:
    """Coordinates content creation agents in a multi-stage pipeline."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.client = MiMoClient(
            MiMoConfig(api_key=config.api_key, base_url=config.base_url, model=config.default_model)
        )
        self._agents = {
            "researcher": ResearcherAgent(self.client, config.get_agent_config("researcher")),
            "writer": WriterAgent(self.client, config.get_agent_config("writer")),
            "editor": EditorAgent(self.client, config.get_agent_config("editor")),
            "seo": SEOAgent(self.client, config.get_agent_config("seo")),
            "translator": TranslatorAgent(self.client, config.get_agent_config("translator")),
            "factchecker": FactCheckerAgent(self.client, config.get_agent_config("factchecker")),
        }

    async def run(
        self,
        topic: str,
        audience: str = "general",
        tone: str = "professional",
        word_count: int = 3000,
        languages: list[str] | None = None,
    ) -> PipelineResult:
        """Run the full content creation pipeline."""
        start = time.monotonic()

        console.print(
            Panel(
                "[bold cyan]MiMo Atlas — Multi-Agent Content Platform[/bold cyan]\n"
                f"Topic: {topic}",
                border_style="cyan",
            )
        )

        results: dict[str, AgentResult] = {}
        context: dict[str, Any] = {
            "topic": topic,
            "audience": audience,
            "tone": tone,
            "word_count": word_count,
            "depth": self.config.pipeline.content_depth,
            "language": "English",
        }

        # Stage 1: Research (sequential — other agents depend on it)
        console.print("\n[bold]Stage 1: Research[/]")
        with console.status("[yellow]🔍 Researching topic..."):
            results["researcher"] = await self._agents["researcher"].execute(context)
        context["research_output"] = results["researcher"].output
        console.print(f"  ✅ Research complete — {results['researcher'].metadata.get('findings_count', 0)} findings")

        # Stage 2: Writing (depends on research)
        console.print("\n[bold]Stage 2: Writing[/]")
        with console.status("[yellow]✍️ Writing article..."):
            results["writer"] = await self._agents["writer"].execute(context)
        context["writer_output"] = results["writer"].output
        console.print(f"  ✅ Draft complete — {results['writer'].metadata.get('word_count', 0)} words")

        # Stage 3: Editing + Fact-checking (parallel)
        console.print("\n[bold]Stage 3: Editing & Fact-Checking (parallel)[/]")
        sem = asyncio.Semaphore(self.config.pipeline.max_concurrent_agents)

        async def run_editor():
            async with sem:
                with console.status("[yellow]📝 Editing..."):
                    r = await self._agents["editor"].execute(context)
                    results["editor"] = r
                    context["edited_content"] = r.output
                    console.print(f"  ✅ Editor — Quality: {r.metadata.get('quality_score', '?')}/10")

        async def run_factcheck():
            async with sem:
                with console.status("[yellow]🔍 Fact-checking..."):
                    r = await self._agents["factchecker"].execute(context)
                    results["factchecker"] = r
                    console.print(f"  ✅ FactChecker — Accuracy: {r.metadata.get('accuracy_score', '?')}/10")

        await asyncio.gather(run_editor(), run_factcheck())

        # Stage 4: SEO optimization
        console.print("\n[bold]Stage 4: SEO Optimization[/]")
        with console.status("[yellow]🔎 Optimizing SEO..."):
            results["seo"] = await self._agents["seo"].execute(context)
        console.print(f"  ✅ SEO — Score: {results['seo'].metadata.get('seo_score', '?')}/10")

        # Stage 5: Translation (parallel for multiple languages)
        translations: dict[str, str] = {}
        if languages:
            console.print(f"\n[bold]Stage 5: Translation ({len(languages)} languages)[/]")
            content_to_translate = context.get("edited_content", context.get("writer_output", ""))

            async def translate_one(lang: str):
                async with sem:
                    with console.status(f"[yellow]🌐 Translating to {lang}..."):
                        ctx = {**context, "content": content_to_translate, "target_language": lang}
                        r = await self._agents["translator"].execute(ctx)
                        results[f"translator_{lang}"] = r
                        translations[lang] = r.output
                        console.print(f"  ✅ {lang} — Quality: {r.metadata.get('quality_score', '?')}/10")

            await asyncio.gather(*[translate_one(lang) for lang in languages])

        # Final stats
        total_tokens = self.client.usage.total_tokens
        elapsed = (time.monotonic() - start) * 1000

        final_content = context.get("edited_content", context.get("writer_output", ""))

        result = PipelineResult(
            topic=topic,
            agent_results=results,
            final_content=final_content,
            translations=translations,
            total_tokens=total_tokens,
            total_time_ms=elapsed,
        )

        self._print_summary(result)
        return result

    def _print_summary(self, result: PipelineResult) -> None:
        console.print("\n")
        table = Table(title="📋 Pipeline Summary", border_style="cyan")
        table.add_column("Agent", style="bold")
        table.add_column("Status")
        table.add_column("Key Metric")

        for name, ar in result.agent_results.items():
            meta = ar.metadata
            if "findings_count" in meta:
                metric = f"{meta['findings_count']} findings"
            elif "quality_score" in meta:
                metric = f"Quality: {meta.get('quality_score', '?')}/10"
            elif "accuracy_score" in meta:
                metric = f"Accuracy: {meta.get('accuracy_score', '?')}/10"
            elif "seo_score" in meta:
                metric = f"SEO: {meta.get('seo_score', '?')}/10"
            elif "target_language" in meta:
                metric = f"→ {meta['target_language']}"
            else:
                metric = "Done"
            table.add_row(name, "✅", metric)

        console.print(table)

        color = "green" if result.total_tokens > 0 else "yellow"
        console.print(
            Panel(
                f"[bold {color}]Pipeline Complete![/]\\n"
                f"Total Tokens: {result.total_tokens:,} | "
                f"Time: {result.total_time_ms/1000:.1f}s | "
                f"Languages: {1 + len(result.translations)}",
                border_style=color,
            )
        )
        console.print(format_token_report(self.client.usage.to_dict()))

    async def close(self) -> None:
        await self.client.close()
