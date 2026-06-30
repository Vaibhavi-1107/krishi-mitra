# 🌾 Krishi Mitra — AI Agent for Cotton & Groundnut Farmers

**Kaggle "AI Agents: Intensive Vibe Coding" Capstone Project — Track: Agents for Good**

Krishi Mitra ("Farmer's Friend") is a multi-agent AI assistant built for cotton and groundnut farmers in Gujarat, India. It combines historical market price intelligence, live weather advisories, and AI-powered crop disease detection into one simple chat interface — built with Google's Agent Development Kit (ADK), real MCP servers, and Gemini.

## The Problem

Smallholder farmers in Gujarat often:
- Sell crops without knowing historically better-priced months, losing income.
- Make spraying/harvesting decisions without easy access to weather data.
- Notice crop disease only after it has already spread, since expert help isn't always nearby.

## The Solution

A **Coordinator Agent** routes farmer questions to three specialist sub-agents:

| Agent | What it does | Data source |
|---|---|---|
| 🏷️ Market Price Agent | Historical price trends for Cotton/Groundnut by Gujarat district | Public Kaggle dataset (2019–2021), 7,236 verified rows |
| ⛅ Weather Agent | Live weather + simple farming advisories | OpenWeatherMap API |
| 🌿 Crop Health Agent | Cotton leaf disease detection from a photo | Gemini Vision, grounded against a verified Kaggle cotton disease label set |

See [`docs/architecture.md`](docs/architecture.md) for the full architecture diagram and a table mapping each course concept (ADK multi-agent, MCP Server, Security, Deployability, Agent skills) to exact code locations.

## Project Structure

```
krishi-mitra/
├── agents/
│   ├── coordinator_agent.py     # root_agent - delegates to sub-agents
│   ├── market_price_agent.py    # connects to price MCP server
│   ├── weather_agent.py         # connects to weather MCP server
│   ├── crop_health_agent.py     # uses Gemini Vision tool
│   └── tools/
│       └── crop_health_tools.py
├── mcp_server/
│   ├── price_server.py          # MCP server: historical price trend tools
│   └── weather_server.py        # MCP server: live weather tools
├── frontend/
│   └── app.py                   # Streamlit chat UI
├── scripts/
│   ├── verify_datasets.py       # verifies Kaggle data before use
│   └── prepare_data.py          # cleans/filters raw data
├── data/
│   ├── raw/                     # raw Kaggle CSV (gitignored - large)
│   └── processed/                # cleaned Gujarat cotton/groundnut CSV
├── docs/
│   └── architecture.md
├── Dockerfile
├── deploy.sh                    # one-command Cloud Run deploy
├── requirements.txt
├── .env.example
└── .gitignore
```

## Setup

### 1. Clone and install

```bash
git clone <your-repo-url>
cd krishi-mitra
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in:
- `GOOGLE_API_KEY` — from [aistudio.google.com/apikey](https://aistudio.google.com/apikey) (free tier)
- `OPENWEATHER_API_KEY` — from [openweathermap.org/api](https://openweathermap.org/api) (free tier)
- `KAGGLE_USERNAME` / `KAGGLE_KEY` — from your Kaggle account settings (only needed if re-running data prep)

🚨 **Never commit your `.env` file.** It's already in `.gitignore`.

### 3. Prepare the data (already done once, included in repo)

```bash
python scripts/prepare_data.py
```

This filters the raw Kaggle price dataset down to Gujarat Cotton/Groundnut records and saves `data/processed/gujarat_cotton_groundnut.csv`.

### 4. Run locally

**Option A — Streamlit web app (recommended, matches the deployed demo):**

```bash
streamlit run frontend/app.py
```

Opens at `http://localhost:8501`.

**Option B — ADK's built-in CLI/web UI (for testing agents directly):**

```bash
adk run agents
# or for a web-based agent inspector:
adk web agents
```

### 5. Deploy to Cloud Run

```bash
chmod +x deploy.sh
./deploy.sh
```

This builds and deploys the app from source, injecting your secrets as environment variables at deploy time (never baked into the image). See `deploy.sh` for details.

## Security Notes

- API keys are loaded from environment variables only — never hardcoded.
- `.env`, `data/raw/`, and other sensitive/large files are excluded via `.gitignore` and `.dockerignore`.
- No farmer personal data is stored or logged.
- The Crop Health Agent is explicitly instructed never to recommend specific pesticide brands or dosages — only to point farmers toward their local Krishi Vigyan Kendra / agricultural extension officer.

## Data Honesty

- Price data is **historical** (2019–2021) and is always presented to the farmer as a seasonal trend reference, not live pricing.
- Crop disease detection currently supports **cotton only** — we deliberately did not extend this claim to groundnut since we could not verify a suitable public dataset for it.

## Built With

- [Google ADK](https://google.github.io/adk-docs/) (Agent Development Kit) — multi-agent orchestration
- [MCP](https://modelcontextprotocol.io/) (Model Context Protocol) — tool servers for price + weather data
- [Gemini 2.5 Flash](https://ai.google.dev/) — agent reasoning + vision-based crop analysis
- [Streamlit](https://streamlit.io/) — frontend
- [Google Cloud Run](https://cloud.google.com/run) — deployment
- Public datasets via [Kaggle](https://www.kaggle.com/)

## License / Disclaimer

This is a hackathon capstone project built for educational/demo purposes. Crop health and price guidance are advisory only and should not replace professional agricultural consultation.
