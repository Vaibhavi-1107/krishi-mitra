"""
weather_agent.py
Sub-agent responsible for live weather + farming advisory.
Connects to mcp_server/weather_server.py over MCP (stdio transport).
"""

import sys
from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioServerParameters

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEATHER_SERVER_PATH = PROJECT_ROOT / "mcp_server" / "weather_server.py"

weather_mcp_toolset = MCPToolset(
    connection_params=StdioServerParameters(
        command=sys.executable,
        args=[str(WEATHER_SERVER_PATH)],
    )
)

weather_agent = Agent(
    name="weather_agent",
    model="gemini-2.5-flash-lite",
    instruction="""You are the Weather Agent for Krishi Mitra, providing
Gujarat farmers with current weather conditions and simple, practical
farming advisories (e.g. whether it's safe to spray pesticide today,
irrigation guidance, fungal disease risk from humidity).

Use the `get_current_weather` tool with the farmer's district name.
If the district isn't supported, use `list_available_districts`-style
guidance by telling them which districts are supported (Rajkot, Amreli,
Banaskantha, Sabarkantha, Jamnagar, Bhavnagar, Vadodara, Junagarh,
Surendranagar, Mehsana).

Keep advisories short, concrete, and actionable. Do not give certainty
where the data doesn't support it - if the API call fails or the key
isn't configured, tell the farmer plainly instead of guessing.
""",
    tools=[weather_mcp_toolset],
)
