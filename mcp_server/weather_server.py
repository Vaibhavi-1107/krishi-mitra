"""
weather_server.py
MCP server for Krishi Mitra. Exposes live weather + simple
agricultural advisory tools backed by the OpenWeatherMap free API.

Run standalone for testing:
    python mcp_server/weather_server.py
"""

import os
import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("krishi-mitra-weather-server")

OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

# Gujarat district -> approx coordinates (covers our top price-data districts)
DISTRICT_COORDS = {
    "rajkot": (22.3039, 70.8022),
    "amreli": (21.6032, 71.2186),
    "banaskantha": (24.1722, 72.4380),
    "sabarkantha": (23.8400, 73.0000),
    "jamnagar": (22.4707, 70.0577),
    "bhavnagar": (21.7645, 72.1519),
    "vadodara": (22.3072, 73.1812),
    "junagarh": (21.5222, 70.4579),
    "surendranagar": (22.7196, 71.6369),
    "mehsana": (23.5880, 72.3693),
}


@mcp.tool()
def get_current_weather(district: str) -> dict:
    """
    Returns current weather conditions for a Gujarat district, along
    with a simple farming advisory note based on conditions.

    Args:
        district: Gujarat district name, e.g. "Rajkot", "Amreli".
    """
    key = district.strip().lower()
    if key not in DISTRICT_COORDS:
        return {
            "error": f"District '{district}' not in our supported coordinate list.",
            "supported_districts": sorted(DISTRICT_COORDS.keys()),
        }

    if not OPENWEATHER_API_KEY:
        return {
            "error": "OPENWEATHER_API_KEY not configured. "
                     "Set it in your .env file to enable live weather data."
        }

    lat, lon = DISTRICT_COORDS[key]
    try:
        resp = requests.get(
            BASE_URL,
            params={
                "lat": lat,
                "lon": lon,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric",
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        return {"error": f"Weather API request failed: {e}"}

    temp = data.get("main", {}).get("temp")
    humidity = data.get("main", {}).get("humidity")
    condition = data.get("weather", [{}])[0].get("main", "Unknown")
    wind_speed = data.get("wind", {}).get("speed")

    advisory = _generate_advisory(condition, temp, humidity)

    return {
        "district": district,
        "temperature_celsius": temp,
        "humidity_percent": humidity,
        "condition": condition,
        "wind_speed_mps": wind_speed,
        "farming_advisory": advisory,
    }


def _generate_advisory(condition: str, temp, humidity) -> str:
    """Simple rule-based advisory note - kept lightweight and transparent
    rather than over-claiming precision the data can't support."""
    notes = []
    if condition.lower() in ("rain", "thunderstorm", "drizzle"):
        notes.append("Rain expected/occurring - delay spraying pesticide or fertilizer.")
    if humidity is not None and humidity > 80:
        notes.append("High humidity - watch for fungal disease risk in cotton.")
    if temp is not None and temp > 38:
        notes.append("High temperature - ensure adequate irrigation, avoid midday field work.")
    if not notes:
        notes.append("Conditions look stable for normal field activity.")
    return " ".join(notes)


if __name__ == "__main__":
    mcp.run()
