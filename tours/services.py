"""Внешний сервис погоды. В тестах подменяется (mock)."""
import json
import urllib.request
import urllib.error


class WeatherServiceError(Exception):
    pass


def fetch_weather(city: str = "Bishkek") -> dict:
    url = f"https://wttr.in/{city}?format=j1"
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            data = json.load(r)
        return {"city": city, "temp_c": data["current_condition"][0]["temp_C"]}
    except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as exc:
        raise WeatherServiceError(str(exc)) from exc
