# Agentic Trading System

An experimental Python prototype that uses an LLM and tool-calling to analyse
Indian market news and return structured equity-research output.

> [!WARNING]
> This project is under active development. It is not a trading system, financial
> advisor, or source of investment advice. Do not use generated recommendations
> as the sole basis for real trades.

## What it does

- Loads configuration from environment variables or an ignored `.envrc` file.
- Builds an analysis prompt for an Indian-equity research task.
- Supports Groq, Gemini, and Cerebras LLM adapters.
- Registers a tool that retrieves the LiveMint markets RSS feed.
- Allows an LLM to call the registered tool and stream its response.
- Returns up to five stocks in a JSON-oriented format, based only on tool
  results.

The current tool is read-only: it fetches public RSS/news data. No real order,
portfolio, or brokerage operation is executed.

## Current implementation status

| Area | Status |
| --- | --- |
| CLI entry point | Available |
| Groq streaming and tool loop | Available |
| LiveMint RSS market-news fetch | Available |
| Cerebras streaming adapter | Available |
| Gemini streaming adapter | Prototype |
| OHLCV broker interface | Stubbed |
| Upstox integration | Stubbed; no API credentials or orders |
| Backtesting | Not implemented |
| Live trading execution | Not implemented |
| Automated tests | Not included |

The analysis agent currently creates the Groq client using `GROQ_API_KEY`,
regardless of `DEFAULT_LLM`. Set `GROQ_API_KEY` for the working tool-calling
path. Additional provider adapters may require code changes before use.

## Requirements

- Python 3.13 or later
- [uv](https://docs.astral.sh/uv/) recommended
- Internet access for the RSS feed and selected LLM provider
- An API key for the selected provider

Project dependencies are declared in
[`pyproject.toml`](pyproject.toml).

## Installation

### With uv

```bash
uv sync
```

### With pip

Create a virtual environment and install the project in editable mode:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

## Configuration

Copy the example environment file:

```bash
cp .env.example .envrc
```

Or export variables in the current shell. `.envrc` is ignored by Git and is
loaded automatically by `agentic_trading_system.config`.

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `GROQ_API_KEY` | For the active Groq path | None | Groq/OpenAI-compatible API key |
| `DEFAULT_LLM` | No | `GROQ` | LLM selector: `GROQ`, `GEMINI`, or `CEREBRAS` |
| `DEFAULT_LLM_MODEL` | No | `gemini-3.8-flash` | Reserved model override; the Groq adapter uses a fixed model |
| `CREBRAS_API_KEY` | For Cerebras | None | Cerebras API key |
| `CREBRAS_API_URL` | No | `https://api.cerebras.ai/v1` | Cerebras OpenAI-compatible API URL |
| `DEFAULT_API_KEY` | No | None | Reserved provider/API key |
| `DEFAULT_BROKER` | No | `UPSTOX` | Broker selector |
| `INDIAN_STOCK_MARKET_API_KEY` | No | None | Reserved for an Indian-market API |
| `FREE_TIER_MODEL` | No | `True` | Truncates Groq tool results to a token limit |

Example:

```bash
export DEFAULT_LLM=GROQ
export GROQ_API_KEY="replace-with-your-key"
export DEFAULT_BROKER=UPSTOX
```

Never commit real API keys. Revoke any key that was previously exposed, and
regenerate replacement credentials before running the project.

## Running

After installation:

```bash
agentic-trading-system
```

From the source tree with uv:

```bash
uv run agentic-trading-system
```

For direct module-style development:

```bash
uv run python src/agentic_trading_system/cli.py
```

The CLI creates `AnalyseAgent`, loads the Jinja analysis prompt, and streams the
model response to standard output.

## Analysis prompt

The prompt in
[`src/agentic_trading_system/prompts/analysis_prompt.jinja2`](src/agentic_trading_system/prompts/analysis_prompt.jinja2)
requires the model to:

1. Use only facts returned by registered tools.
2. Return at most five stocks.
3. Include a source and publication date for every stock.
4. Use `null` when a metric is unavailable.
5. Return JSON only, without Markdown code fences.

The tool-calling loop can retrieve the LiveMint markets RSS feed from:

```text
https://www.livemint.com/rss/markets
```

## Architecture

```text
CLI
  └── AnalyseAgent
       ├── Jinja prompt
       ├── LLM client
       └── Tool registry
            └── Broker/news adapter
                 └── LiveMint RSS
```

Key modules:

- [`cli.py`](src/agentic_trading_system/cli.py) - asynchronous CLI entry point.
- [`agent/news_agent.py`](src/agentic_trading_system/agent/news_agent.py) -
  constructs the agent, prompt, LLM, and tool schemas.
- [`llm/llm.py`](src/agentic_trading_system/llm/llm.py) - provider factory.
- [`llm/groq.py`](src/agentic_trading_system/llm/groq.py) - Groq streaming and
  tool-execution loop.
- [`llm/gemini.py`](src/agentic_trading_system/llm/gemini.py) - Gemini adapter.
- [`llm/cerebras.py`](src/agentic_trading_system/llm/cerebras.py) - Cerebras
  OpenAI-compatible adapter.
- [`tool_call/tool_calling.py`](src/agentic_trading_system/tool_call/tool_calling.py)
  - dynamic tool schema and execution registry.
- [`tool_call/function.py`](src/agentic_trading_system/tool_call/function.py) -
  registered `get_market_news` tool.
- [`broker_api/broker.py`](src/agentic_trading_system/broker_api/broker.py) -
  broker abstraction and news feed.
- [`broker_api/upstox.py`](src/agentic_trading_system/broker_api/upstox.py) -
  placeholder Upstox implementation.
- [`config.py`](src/agentic_trading_system/config.py) - environment loading and
  Jinja configuration.
- [`nifty100.csv`](src/agentic_trading_system/nifty100.csv) - reference Nifty
  100 instrument data.

## Sample data

Local feed samples are included for offline inspection:

- [`indian_news_api.json`](src/agentic_trading_system/data/sample_feed/indian_news_api.json)
- [`livemint_rss.xml`](src/agentic_trading_system/data/sample_feed/livemint_rss.xml)

The sample files are not automatically used by the CLI; the live `get_market_news`
tool fetches the LiveMint RSS endpoint.

## Development

Install development dependencies:

```bash
uv sync --dev
uv run pre-commit install
```

Run the configured quality checks:

```bash
uv run pre-commit run --all-files
uv run mypy src
```

No automated test suite is currently provided. When adding behavior, place
focused tests under a `tests/` directory and document the command used to run
them.

## Known limitations

- No reliable error handling or fallback is provided if a provider or RSS feed
  fails.
- Provider selection is not fully consistent with key selection.
- Streaming output does not guarantee valid JSON.
- The Gemini adapter does not pass the registered tool schema.
- The Cerebras adapter ignores tool schemas.
- The RSS response is raw XML and has no structured parsing or deduplication.
- OHLCV, symbol resolution, order placement, and portfolio management are not
  implemented.
- The repository does not include backtesting, risk controls, or execution
  safeguards.

## Security

- Keep `.envrc` and `.env` files out of source control.
- Treat RSS content and LLM output as untrusted data.
- Rotate credentials immediately if they appear in logs, chat, or Git history.
- Add provider-specific spend limits and rate limits before production use.
- Add authentication and authorization before exposing this project as a service.
