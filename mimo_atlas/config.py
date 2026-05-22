"""Configuration management for MiMo Atlas."""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class AgentConfig(BaseModel):
    model: str = "mimo-v2.5-pro"
    temperature: float = 0.4
    max_tokens: int = 8192
    system_prompt_extra: str = ""


class PipelineConfig(BaseModel):
    max_concurrent_agents: int = 4
    enable_research: bool = True
    enable_seo: bool = True
    enable_translation: bool = True
    enable_factcheck: bool = True
    content_depth: str = "comprehensive"  # brief | standard | comprehensive
    max_research_sources: int = 10
    output_formats: list[str] = Field(default_factory=lambda: ["markdown", "html"])


class AppConfig(BaseModel):
    api_key: str = Field(default_factory=lambda: os.getenv("MIMO_API_KEY", ""))
    base_url: str = Field(default_factory=lambda: os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1"))
    default_model: str = "mimo-v2.5-pro"
    pipeline: PipelineConfig = Field(default_factory=PipelineConfig)
    agents: dict[str, AgentConfig] = Field(default_factory=dict)
    output_dir: str = ".mimo-atlas/output"

    def get_agent_config(self, agent_name: str) -> AgentConfig:
        return self.agents.get(agent_name, AgentConfig(model=self.default_model))


DEFAULT_CONFIG = """# MiMo Atlas Configuration
api_key: ""
base_url: "https://api.xiaomimimo.com/v1"
default_model: "mimo-v2.5-pro"

pipeline:
  max_concurrent_agents: 4
  enable_research: true
  enable_seo: true
  enable_translation: true
  enable_factcheck: true
  content_depth: "comprehensive"
  max_research_sources: 10
  output_formats: ["markdown", "html"]

agents:
  researcher:
    model: "mimo-v2.5-pro"
    temperature: 0.3
    max_tokens: 16000
  writer:
    model: "mimo-v2.5-pro"
    temperature: 0.7
    max_tokens: 16000
  editor:
    model: "mimo-v2.5-pro"
    temperature: 0.3
    max_tokens: 12000
  seo:
    model: "mimo-v2.5-pro"
    temperature: 0.4
    max_tokens: 8000
  translator:
    model: "mimo-v2.5-pro"
    temperature: 0.3
    max_tokens: 16000
  factchecker:
    model: "mimo-v2.5-pro"
    temperature: 0.1
    max_tokens: 12000
"""


def load_config(path: str | Path = "mimo-atlas.yaml") -> AppConfig:
    p = Path(path)
    if p.exists():
        with open(p) as f:
            data = yaml.safe_load(f) or {}
        return AppConfig(**data)
    return AppConfig()


def init_config(path: str = "mimo-atlas.yaml") -> Path:
    p = Path(path)
    if not p.exists():
        p.write_text(DEFAULT_CONFIG)
    return p
