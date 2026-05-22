"""Tests for configuration."""
from mimo_atlas.config import AppConfig, AgentConfig

def test_default_config():
    config = AppConfig(api_key="test")
    assert config.default_model == "mimo-v2.5-pro"
    assert config.pipeline.max_concurrent_agents == 4

def test_agent_config():
    config = AppConfig(api_key="test", agents={"writer": AgentConfig(temperature=0.8)})
    assert config.get_agent_config("writer").temperature == 0.8
    assert config.get_agent_config("unknown").temperature == 0.4
