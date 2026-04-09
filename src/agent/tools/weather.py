from __future__ import annotations

from typing import Any, Mapping

import requests

from ..core.tools import BaseTool, ToolError
from ..core.types import JSONDict, JSONSchema


class WeatherTool(BaseTool):
    @property
    def name(self) -> str:
        return "weather"

    @property
    def description(self) -> str:
        return "Get current weather for a city using Open-Meteo (no API key)."

    def get_declaration(self) -> JSONSchema:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name, e.g. Prishtina"},
                    "country": {
                        "type": "string",
                        "description": "Optional country/region hint, e.g. Kosovo or Albania",
                    },
                },
                "required": ["city"],
            },
        }

    def execute(self, arguments: Mapping[str, Any]) -> JSONDict:
        city = str(arguments.get("city", "")).strip()
        if not city:
            raise ToolError("Missing 'city'.")
        country = str(arguments.get("country", "")).strip()

        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        q = city if not country else f"{city}, {country}"
        try:
            geo = requests.get(geo_url, params={"name": q, "count": 1, "language": "en", "format": "json"}, timeout=15)
            geo.raise_for_status()
            geo_data = geo.json()
            results = geo_data.get("results") or []
            if not results:
                raise ToolError(f"City not found: {q}")
            r0 = results[0]
            lat = r0["latitude"]
            lon = r0["longitude"]
            resolved_name = r0.get("name") or city
            resolved_country = r0.get("country") or country
        except ToolError:
            raise
        except Exception as e:
            raise ToolError(f"Geocoding failed: {e}")

        forecast_url = "https://api.open-meteo.com/v1/forecast"
        try:
            fc = requests.get(
                forecast_url,
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
                    "timezone": "auto",
                },
                timeout=15,
            )
            fc.raise_for_status()
            data = fc.json()
            current = data.get("current") or {}
        except Exception as e:
            raise ToolError(f"Forecast failed: {e}")

        return {
            "location": {"name": resolved_name, "country": resolved_country, "latitude": lat, "longitude": lon},
            "current": current,
            "source": "open-meteo.com",
        }

