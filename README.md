# STR MCP Server

MCP server providing three tools for Short-Term Rental (STR) investment analysis:

| Tool | Description |
|------|-------------|
| `search_zillow` | Searches Zillow, Redfin, and Realtor.com for properties in a ZIP code and price range |
| `calc_return` | Researches Airbnb/VRBO market data to estimate daily rate and occupancy % |
| `cap_rate` | Calculates Cap Rate (NOI / Purchase Price) for one or more properties |

## Quick Start

```bash
git clone https://github.com/reidbryant/str-mcp-server
cd str-mcp-server
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
cp .env.example .env     # Add your TAVILY_API_KEY
uv run str-mcp-server
```

Verify: `curl http://localhost:5001/health`

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TAVILY_API_KEY` | Yes | Free at [tavily.com](https://tavily.com) — powers property search and rental research |
| `MCP_HOST` | No | Defaults to `localhost` |
| `MCP_PORT` | No | Defaults to `5001` |
| `MCP_TRANSPORT_PROTOCOL` | No | `http` (default), `sse`, or `streamable-http` |

## API Keys

- **Tavily** (free tier — 1000 searches/month): https://tavily.com → Sign up → API Keys

## Part of STR Assistant

This MCP server is used by the [str-assistant](https://github.com/reidbryant/str-assistant) agent.
