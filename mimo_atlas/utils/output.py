"""Output formatting utilities."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def save_content(content: str, title: str, fmt: str, output_dir: str = ".mimo-atlas/output") -> Path:
    """Save content in the specified format."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = title.lower().replace(" ", "_")[:40]
    ext = {"markdown": "md", "html": "html", "json": "json"}.get(fmt, "md")
    path = out / f"{slug}_{ts}.{ext}"
    path.write_text(content)
    return path


def format_token_report(usage: dict) -> str:
    return (
        f"\n{'='*50}\n"
        f"  Token Usage Report\n"
        f"{'='*50}\n"
        f"  Prompt tokens:    {usage['prompt_tokens']:>12,}\n"
        f"  Completion tokens: {usage['completion_tokens']:>11,}\n"
        f"  Total tokens:     {usage['total_tokens']:>12,}\n"
        f"  API calls:        {usage['total_calls']:>12}\n"
        f"  Avg latency:      {usage['avg_latency_ms']:>10.1f} ms\n"
        f"{'='*50}"
    )
