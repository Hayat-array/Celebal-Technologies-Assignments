"""
tools/weather.py – Real-time weather information tool using OpenWeatherMap API.
Falls back to a mock response if no API key is configured (for demo purposes).
"""

import requests
from langchain_core.tools import tool
from config import config
from utils.logger import get_logger

logger = get_logger("tools.weather")

WEATHER_EMOJIS = {
    "Clear": "☀️",
    "Clouds": "☁️",
    "Rain": "🌧️",
    "Drizzle": "🌦️",
    "Thunderstorm": "⛈️",
    "Snow": "❄️",
    "Mist": "🌫️",
    "Fog": "🌫️",
    "Haze": "🌫️",
    "Smoke": "🌫️",
    "Dust": "🌪️",
    "Sand": "🌪️",
    "Ash": "🌋",
    "Squall": "💨",
    "Tornado": "🌪️",
}


def _get_emoji(condition: str) -> str:
    for key, emoji in WEATHER_EMOJIS.items():
        if key.lower() in condition.lower():
            return emoji
    return "🌡️"


def _mock_weather(city: str) -> str:
    """Return a demo response when no API key is configured."""
    return (
        f"⚠️ **Demo Mode** – No OpenWeatherMap API key configured.\n\n"
        f"**Weather in {city.title()}** (sample data):\n"
        f"- 🌤️ Condition: Partly Cloudy\n"
        f"- 🌡️ Temperature: 28°C (feels like 30°C)\n"
        f"- 💧 Humidity: 65%\n"
        f"- 💨 Wind: 12 km/h NW\n"
        f"- 👁️ Visibility: 10 km\n\n"
        f"Add `OPENWEATHER_API_KEY` to your `.env` for live data."
    )


@tool
def weather(city: str) -> str:
    """
    Get the current weather conditions for any city in the world.

    Use this tool when the user asks about weather, temperature, humidity,
    wind, or general climate conditions for a specific location.

    Parameters
    ----------
    city : str
        Name of the city to get weather for (e.g., "Mumbai", "London", "New York")
    """
    logger.info("Weather tool invoked for city: %s", city)

    if not config.tools.OPENWEATHER_API_KEY:
        logger.warning("No OpenWeatherMap API key – returning demo data")
        return _mock_weather(city)

    try:
        params = {
            "q": city,
            "appid": config.tools.OPENWEATHER_API_KEY,
            "units": "metric",
        }
        resp = requests.get(
            config.tools.WEATHER_BASE_URL,
            params=params,
            timeout=8,
        )

        if resp.status_code == 404:
            return f"❌ City not found: **{city}**. Please check the spelling."

        if resp.status_code == 401:
            return "❌ Invalid OpenWeatherMap API key. Please check your `.env` file."

        resp.raise_for_status()
        data = resp.json()

        condition = data["weather"][0]["main"]
        description = data["weather"][0]["description"].title()
        emoji = _get_emoji(condition)
        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"] * 3.6  # m/s → km/h
        visibility = data.get("visibility", 0) / 1000  # m → km
        country = data["sys"]["country"]

        result = (
            f"**Weather in {city.title()}, {country}** {emoji}\n\n"
            f"- **Condition**: {description}\n"
            f"- **Temperature**: {temp:.1f}°C (feels like {feels_like:.1f}°C)\n"
            f"- **Humidity**: {humidity}%\n"
            f"- **Wind Speed**: {wind_speed:.1f} km/h\n"
            f"- **Visibility**: {visibility:.1f} km\n"
        )
        logger.info("Weather fetched for %s: %s, %.1f°C", city, condition, temp)
        return result

    except requests.Timeout:
        return f"❌ Weather service timed out. Please try again."
    except requests.RequestException as exc:
        logger.error("Weather API request failed: %s", exc)
        return f"❌ Failed to fetch weather data: {exc}"
    except Exception as exc:
        logger.error("Weather tool unexpected error: %s", exc)
        return f"❌ Unexpected error: {exc}"
