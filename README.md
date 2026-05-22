
# 📝 MiMo Atlas

**Multi-Agent Knowledge & Content Platform powered by Xiaomi MiMo**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![MiMo v2.5](https://img.shields.io/badge/MiMo-v2.5-orange.svg)](https://mimo.xiaomi.com/)

---

## What is MiMo Atlas?

MiMo Atlas is an **AI-powered multi-agent content creation platform** that orchestrates **6 specialized AI agents** to produce publication-ready articles, research reports, and multilingual content. Built on the **Xiaomi MiMo API**, it handles the entire content pipeline from deep research to SEO optimization and multi-language translation.

Each content creation run consumes **150,000–400,000+ tokens** across a multi-stage pipeline with iterative refinement — making it one of the most token-intensive content workflows possible.

### The 6 Agents

| Agent | Role | Token Usage |
|-------|------|-------------|
| 🔍 **Researcher** | Deep topic research, source gathering, fact collection | 25K–40K |
| ✍️ **Writer** | Long-form article generation with structured narrative | 25K–40K |
| 📝 **Editor** | Grammar, clarity, tone, structure refinement | 20K–30K |
| 🔎 **SEO** | Keyword optimization, meta tags, content gaps | 10K–15K |
| 🌐 **Translator** | Multi-language localization with cultural adaptation | 25K–40K per lang |
| ✅ **FactChecker** | Claim verification, accuracy validation, bias detection | 20K–30K |

**Total per article: ~150K–250K tokens** (add ~40K per translation language)

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    MiMo Atlas Pipeline                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────┐                                                │
│  │ Research  │──── Research Brief + Sources                   │
│  │ Agent     │        │                                      │
│  └──────────┘        ▼                                      │
│                 ┌──────────┐                                 │
│                 │  Writer   │──── Article Draft               │
│                 │  Agent    │        │                        │
│                 └──────────┘        │                        │
│                                     ├───► ┌──────────┐      │
│                                     │     │  Editor   │      │
│                                     │     │  Agent    │      │
│                                     │     └──────────┘      │
│                                     ├───► ┌──────────┐      │
│                                     │     │FactCheck  │      │
│                                     │     │  Agent    │      │
│                                     │     └──────────┘      │
│                                     ▼                        │
│                              ┌──────────┐                    │
│                              │   SEO     │                    │
│                              │  Agent    │                    │
│                              └──────────┘                    │
│                                     │                        │
│                     ┌───────────────┼───────────────┐        │
│                     ▼               ▼               ▼        │
│               ┌──────────┐   ┌──────────┐   ┌──────────┐    │
│               │Translate  │   │Translate  │   │Translate  │    │
│               │  ZH       │   │  JA       │   │  ES       │    │
│               └──────────┘   └──────────┘   └──────────┘    │
│                                                              │
│  Stage 1: Sequential    Stage 2-3: Parallel    Stage 4: ║   │
└─────────────────────────────────────────────────────────────┘
```

### Pipeline Stages

1. **Research** (sequential) — Deep topic analysis, 10+ subtopics, statistics, expert opinions
2. **Writing** (sequential) — 3,000+ word article from research data
3. **Editing + Fact-Checking** (parallel) — Quality refinement + accuracy verification
4. **SEO Optimization** (sequential) — Keywords, meta tags, content structure
5. **Translation** (parallel per language) — Multi-language localization

---

## Quick Start

### Installation

```bash
git clone https://github.com/YOUR_USER/mimo-atlas.git
cd mimo-atlas
pip install -e .
export MIMO_API_KEY="your-key"
```

### Create Full Article

```bash
# Single language article
mimo-atlas create "The future of AI agents in software engineering"

# With translation to 3 languages
mimo-atlas create "Kubernetes best practices for 2026" \
  --audience "devops engineers" \
  --tone "technical" \
  --words 4000 \
  --languages "Chinese,Japanese,Spanish" \
  --output article.md
```

### Research Only

```bash
mimo-atlas research "Quantum computing breakthroughs 2026" --output research.md
```

### Translate Existing Content

```bash
mimo-atlas translate article.md --target "Chinese"
```

---

## Token Consumption Profile

| Scenario | Agents | Languages | Tokens | Time |
|----------|--------|-----------|--------|------|
| Simple article | 6 | 1 (EN) | ~150K | ~45s |
| Full article + SEO | 6 | 1 | ~180K | ~55s |
| Multi-language (3 langs) | 8 | 4 | ~300K | ~90s |
| Multi-language (5 langs) | 10 | 6 | ~420K | ~120s |
| Research-only | 1 | 1 | ~40K | ~15s |

**At scale** (content team producing 20 articles/day):
- **20 articles × 300K tokens = 6M tokens/day**
- **~180M tokens/month** for a content team

---

## Configuration

```yaml
# mimo-atlas.yaml
api_key: ""
default_model: "mimo-v2.5-pro"

pipeline:
  max_concurrent_agents: 4
  content_depth: "comprehensive"
  output_formats: ["markdown", "html"]

agents:
  researcher:
    temperature: 0.3
    max_tokens: 16000
  writer:
    temperature: 0.7    # Higher for creativity
    max_tokens: 16000
  editor:
    temperature: 0.3    # Lower for precision
    max_tokens: 12000
  seo:
    temperature: 0.4
    max_tokens: 8000
  translator:
    temperature: 0.3
    max_tokens: 16000
  factchecker:
    temperature: 0.1    # Lowest for accuracy
    max_tokens: 12000
```

---

## Project Structure

```
mimo-atlas/
├── mimo_atlas/
│   ├── agents/
│   │   ├── base.py          # Abstract base agent
│   │   ├── researcher.py    # Deep research & source gathering
│   │   ├── writer.py        # Long-form content generation
│   │   ├── editor.py        # Quality refinement & editing
│   │   ├── seo.py           # Search engine optimization
│   │   ├── translator.py    # Multi-language localization
│   │   └── factchecker.py   # Accuracy verification
│   ├── api/
│   │   └── mimo_client.py   # MiMo API client
│   ├── pipeline/
│   │   └── orchestrator.py  # Multi-stage pipeline coordinator
│   ├── utils/
│   │   └── output.py        # Output formatting
│   ├── config.py            # Pydantic configuration
│   └── cli.py               # Typer CLI
├── tests/
├── .github/workflows/
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

---

## Technical Highlights

- **Multi-stage pipeline** — Research → Write → Edit+FactCheck → SEO → Translate
- **Parallel execution** — Editing & fact-checking run simultaneously; translations parallelize per language
- **Iterative refinement** — Each agent builds on the previous agent's output
- **Token-intensive** — 150K–420K tokens per content creation run
- **Cultural localization** — Not just translation: adapts examples, idioms, SEO keywords
- **Structured output** — All agents return JSON for reliable parsing and chaining
- **Async-first** — Full asyncio with httpx for maximum throughput
- **Configurable agents** — Per-agent model, temperature, and token limits

---

## Why This Matters

Most AI writing tools make a single API call. MiMo Atlas demonstrates:

1. **Multi-agent coordination** — 6 specialized agents with distinct expertise
2. **Iterative refinement** — Content improves through multiple passes (research → draft → edit → optimize)
3. **Parallel execution** — Independent tasks run concurrently for speed
4. **Multilingual at scale** — Translate to N languages in parallel
5. **Production-ready** — CLI, Docker, CI/CD, structured output

This is how AI content should be created — not a single prompt, but a **coordinated team of AI specialists**.

---

## License

MIT

---

*Built with ❤️ using [Xiaomi MiMo](https://mimo.xiaomi.com/) API*
