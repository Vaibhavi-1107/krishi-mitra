# Krishi Mitra — Architecture

## Problem

Cotton and groundnut farmers in Gujarat, India face three recurring problems:
1. **Price uncertainty** — not knowing when historically prices tend to be better, leading to under-selling.
2. **Weather-blind decisions** — spraying pesticide or harvesting at the wrong time due to lack of accessible weather info.
3. **Delayed disease detection** — crop diseases (bacterial blight, curl virus, fusarium wilt) often get noticed too late, after yield is already affected.

## Solution

Krishi Mitra is a multi-agent assistant where a **Coordinator Agent** delegates to three specialist agents based on the farmer's question:

```
                    ┌─────────────────────────────┐
                    │   Coordinator Agent          │
                    │   (krishi_mitra_coordinator) │
                    │   gemini-2.5-flash           │
                    └───────────────┬──────────────┘
                                    │ delegates based on intent
        ┌───────────────────────┼───────────────────────┐
        ▼                        ▼                        ▼
┌───────────────────┐  ┌───────────────────┐  ┌──────────────────────┐
│ Market Price Agent │  │ Weather Agent       │  │ Crop Health Agent     │
│ (sub-agent)         │  │ (sub-agent)         │  │ (sub-agent)           │
└─────────┬──────────┘  └─────────┬──────────┘  └──────────┬───────────┘
          │ MCP (stdio)            │ MCP (stdio)             │ direct tool call
          ▼                        ▼                        ▼
┌───────────────────┐  ┌───────────────────┐  ┌──────────────────────┐
│ price_server.py    │  │ weather_server.py  │  │ Gemini Vision         │
│ (MCP server)        │  │ (MCP server)        │  │ (crop_health_tools.py)│
│ - get_price_trend   │  │ - get_current_      │  │ - analyze_cotton_     │
│ - list_districts    │  │   weather            │  │   leaf_image          │
└─────────┬──────────┘  └─────────┬──────────┘  └──────────────────────┘
          ▼                        ▼
┌───────────────────┐  ┌───────────────────┐
│ Kaggle dataset       │  │ OpenWeatherMap API  │
│ (processed CSV,      │  │ (live)               │
│ Gujarat cotton/       │  └───────────────────┘
│ groundnut, 2019-2021) │
└───────────────────┘
```

## Course concepts demonstrated

| Concept | Where in this project |
|---|---|
| **Agent / Multi-agent system (ADK)** | `agents/coordinator_agent.py` defines `root_agent` with `sub_agents=[market_price_agent, weather_agent, crop_health_agent]`. Each sub-agent is its own `Agent` instance with its own model, instruction, and tools. |
| **MCP Server** | `mcp_server/price_server.py` and `mcp_server/weather_server.py` are real, standalone MCP servers (built with `FastMCP`), connected via `MCPToolset` over stdio transport — not just imported Python functions. |
| **Security features** | No API keys in source code (`.env` + `.gitignore` + `.dockerignore`). `deploy.sh` injects secrets at deploy time only. No farmer PII is stored. Crop health agent is explicitly instructed not to give specific pesticide dosages (safety guardrail), and to redirect to local agricultural extension officers. |
| **Deployability** | `Dockerfile` + `deploy.sh` deploy the full app to Google Cloud Run with one command, from source. |
| **Agent skills** | Each sub-agent has a narrowly scoped instruction + tool set (a "skill") rather than one monolithic agent trying to do everything. |

## Data sources

- **Cotton disease reference data**: Kaggle `seroshkarim/cotton-leaf-disease-dataset` (1,711 images: bacterial_blight, curl_virus, fusarium_wilt, healthy) — used to ground the Gemini Vision prompt's label space, not for training a separate model.
- **Price data**: Kaggle `syedjaferk/agriculture-commodity-data-2019` — filtered to Gujarat Cotton + Groundnut (7,236 verified rows, 23 districts, May 2019–Oct 2021). See `scripts/prepare_data.py`.
- **Weather**: Live OpenWeatherMap API (free tier), for 10 Gujarat districts matching our price data coverage.

## Honesty-by-design choices

- Price insights are explicitly labeled as **historical seasonal trends**, never presented as live current prices.
- The crop health agent only supports **cotton** (we did not find a verified groundnut disease dataset, so we chose not to claim that capability rather than guess).
- The disease classifier is constrained to a **known label set** derived from real, verified dataset categories — reducing hallucination risk compared to open-ended diagnosis.
