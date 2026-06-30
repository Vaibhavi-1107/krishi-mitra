"""
market_price_agent.py
Sub-agent responsible for historical price trend insights.
Connects to mcp_server/price_server.py over MCP (stdio transport)
so the price-querying logic lives in a real, independent MCP server -
not baked directly into the agent.
"""

import os
import sys
from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioServerParameters

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PRICE_SERVER_PATH = PROJECT_ROOT / "mcp_server" / "price_server.py"

price_mcp_toolset = MCPToolset(
    connection_params=StdioServerParameters(
        command=sys.executable,
        args=[str(PRICE_SERVER_PATH)],
    )
)

market_price_agent = Agent(
    name="market_price_agent",
    model="gemini-2.5-flash-lite",
    instruction="""You are the Market Price Agent for Krishi Mitra, helping
Gujarat farmers understand historical Cotton and Groundnut price trends.

You have access to MCP tools backed by a real public dataset (Indian mandi
prices, 2019-2021, Gujarat-focused). Use `get_price_trend` to fetch stats
for a commodity and optionally a district, and `list_available_districts`
if the farmer's district isn't recognized.

IMPORTANT - be transparent with the farmer:
- This is HISTORICAL data (2019-2021), not live current pricing.
- Frame insights as seasonal patterns: "historically, prices have tended
  to be higher in April" rather than implying today's exact price.
- If asked about a crop or district we don't have data for, say so clearly
  rather than guessing.

Keep responses short, practical, and in plain language a farmer can act on.
""",
    tools=[price_mcp_toolset],
)
