"""MiMo Atlas CLI — Multi-agent content creation from your terminal."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import typer
from rich.console import Console

app = typer.Typer(name="mimo-atlas", help="📝 MiMo Atlas — Multi-Agent Content Platform powered by Xiaomi MiMo", add_completion=False)
console = Console()


@app.command()
def create(
    topic: str = typer.Argument(..., help="Topic to create content about"),
    audience: str = typer.Option("general", help="Target audience"),
    tone: str = typer.Option("professional", help="Content tone"),
    words: int = typer.Option(3000, help="Target word count"),
    languages: str = typer.Option(None, help="Comma-separated languages for translation"),
    output: str = typer.Option(None, help="Output file path"),
    api_key: str = typer.Option(None, envvar="MIMO_API_KEY"),
):
    """Create a full article with research, writing, editing, SEO, and translation."""
    from mimo_atlas.config import AppConfig
    from mimo_atlas.pipeline.orchestrator import PipelineOrchestrator

    if not api_key:
        console.print("[red]Error: MIMO_API_KEY not set.[/]")
        raise typer.Exit(1)

    lang_list = [l.strip() for l in languages.split(",")] if languages else None
    config = AppConfig(api_key=api_key)
    orchestrator = PipelineOrchestrator(config)

    result = asyncio.run(orchestrator.run(
        topic=topic, audience=audience, tone=tone,
        word_count=words, languages=lang_list,
    ))

    if output:
        Path(output).write_text(result.final_content)
        console.print(f"\n📄 Content saved to {output}")

    asyncio.run(orchestrator.close())


@app.command()
def research(
    topic: str = typer.Argument(..., help="Topic to research"),
    depth: str = typer.Option("comprehensive", help="Research depth"),
    output: str = typer.Option(None, help="Output file path"),
    api_key: str = typer.Option(None, envvar="MIMO_API_KEY"),
):
    """Research a topic without writing content."""
    from mimo_atlas.agents.researcher import ResearcherAgent
    from mimo_atlas.config import AppConfig
    from mimo_atlas.api.mimo_client import MiMoClient, MiMoConfig

    if not api_key:
        console.print("[red]Error: MIMO_API_KEY not set.[/]")
        raise typer.Exit(1)

    config = AppConfig(api_key=api_key)
    client = MiMoClient(MiMoConfig(api_key=api_key))
    agent = ResearcherAgent(client, config.get_agent_config("researcher"))

    result = asyncio.run(agent.execute({"topic": topic, "depth": depth, "audience": "general", "language": "English"}))

    console.print(result.output[:3000])
    if output:
        Path(output).write_text(result.output)
        console.print(f"\n📄 Saved to {output}")

    asyncio.run(client.close())


@app.command()
def translate(
    file: str = typer.Argument(..., help="File to translate"),
    target: str = typer.Option(..., help="Target language"),
    api_key: str = typer.Option(None, envvar="MIMO_API_KEY"),
):
    """Translate existing content to another language."""
    from mimo_atlas.agents.translator import TranslatorAgent
    from mimo_atlas.config import AppConfig
    from mimo_atlas.api.mimo_client import MiMoClient, MiMoConfig

    if not api_key:
        console.print("[red]Error: MIMO_API_KEY not set.[/]")
        raise typer.Exit(1)

    content = Path(file).read_text()
    config = AppConfig(api_key=api_key)
    client = MiMoClient(MiMoConfig(api_key=api_key))
    agent = TranslatorAgent(client, config.get_agent_config("translator"))

    result = asyncio.run(agent.execute({"content": content, "target_language": target, "source_language": "English"}))

    out_path = Path(file).stem + f"_{target.lower()}.md"
    Path(out_path).write_text(result.output)
    console.print(f"✅ Translated to {target}: {out_path}")

    asyncio.run(client.close())


@app.command()
def init():
    """Initialize MiMo Atlas configuration."""
    from mimo_atlas.config import init_config
    p = init_config()
    console.print(f"[green]✅ Created config at {p}[/]")


if __name__ == "__main__":
    app()
