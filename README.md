# LLM API Health Checker

A fast, lightweight CLI tool that performs end-to-end health checks on LLM provider APIs. Verify connectivity, measure latency, list available models, and confirm inference works — all from a single command.

## Supported Providers

| Provider | Flag | Default Model |
|----------|------|---------------|
| OpenAI | `--openai-key` | `gpt-4o-mini` |
| Anthropic | `--anthropic-key` | `claude-sonnet-4-5-20250929` |
| Google Gemini | `--gemini-key` | `gemini-2.0-flash` |
| Groq | `--groq-key` | `llama-3.3-70b-versatile` |

## Installation

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/deepaksilaych/api-key-checker.git
cd api-key-checker
uv sync
```

## Usage

```bash
# Check a single provider
uv run llm-check --openai-key sk-...

# Check multiple providers at once
uv run llm-check --openai-key sk-... --anthropic-key sk-ant-... --gemini-key AIza...

# Only provide keys for the providers you want to check
uv run llm-check --groq-key gsk_... --gemini-key AIza...
```

## What It Checks

For each provider with a supplied key, the tool runs through:

1. **Connectivity** — authenticated request to the provider's models endpoint
2. **Latency** — round-trip time measurement (ms)
3. **Model Listing** — retrieves available models (displays top 5)
4. **Test Prompt** — sends `"Say hello in one word"` to the default model
5. **Result Summary** — PASS/FAIL with detailed diagnostics

Results are displayed in a formatted table:

```
                              LLM API Health Check
┏━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━┓
┃ Provider ┃ Status ┃ Latency ┃ Default     ┃ Models (top ┃ Test       ┃ Error ┃
┃          ┃        ┃         ┃ Model       ┃ 5)          ┃ Response   ┃       ┃
┡━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━┩
│ Groq     │ PASS   │  284 ms │ llama-3.3-… │ allam-2-7b  │ Hello      │ -     │
│          │        │         │             │ ...         │            │       │
└──────────┴────────┴─────────┴─────────────┴─────────────┴────────────┴───────┘
```

## Design

- **No provider SDKs** — uses raw HTTP requests via `httpx` for minimal dependencies and uniform behavior
- **Minimal footprint** — only three dependencies: `click`, `httpx`, `rich`
- **Extensible** — add a new provider by subclassing `BaseChecker` and implementing six methods

## Project Structure

```
├── pyproject.toml
└── src/
    └── llm_checker/
        ├── __init__.py
        ├── cli.py        # Click CLI entry point + Rich output
        ├── checker.py    # BaseChecker ABC + provider implementations
        └── models.py     # HealthResult dataclass
```

## License

MIT
