"""Validate an already-scoped public destination response for display."""
from datetime import datetime, timedelta
from math import isfinite


def weather_view(response, day, now, *, fahrenheit=False):
    try:
        fetched = response["fetched"]
        if not timedelta(0) <= now - fetched <= timedelta(minutes=30):
            return None
        daily = response["daily"]
        index = daily["time"].index(day.isoformat())
        value = daily["temperature_2m_max"][index]
        if response["daily_units"]["temperature_2m_max"] != "°C" or not isfinite(value):
            return None
        result = dict(source="Open-Meteo", fetched=fetched, day=day, unit="°F" if fahrenheit else "°C",
                      high=value * 1.8 + 32 if fahrenheit else value)
        daily = response["daily"]
        for field, label, unit in (("temperature_2m_min","low","°C"), ("precipitation_probability_max","rain","%")):
            values = daily.get(field) or []
            if index < len(values) and response["daily_units"].get(field) == unit:
                number = values[index]
                if type(number) in (int,float) and isfinite(number) and (label != "rain" or 0 <= number <= 100):
                    result[label] = number*1.8+32 if fahrenheit and label=="low" else number
        codes = daily.get("weather_code") or []
        if index < len(codes) and type(codes[index]) is int:
            code = codes[index]
            result["condition"] = ("Clear" if code == 0 else "Cloud cover" if code in (1,2,3) else
                                   "Fog" if code in (45,48) else "Thunderstorms" if code >= 95 else
                                   "Snow" if code in (71,73,75,77,85,86) else "Rain or drizzle" if 51 <= code <= 82 else "")
        observed = response.get("observed")
        if observed and timedelta(0) <= now - observed <= timedelta(hours=2) and observed.date() == day:
            result["observed"] = observed
            current = response.get("current", {}).get("temperature_2m")
            if isinstance(current, (int, float)) and isfinite(current) and (
                response.get("current_units", {}).get("temperature_2m") == "°C"
            ):
                result["current"] = current * 1.8 + 32 if fahrenheit else current
        return result
    except (TypeError, KeyError, ValueError, IndexError, AttributeError):
        return None


class PublicForecasts:
    def __init__(self, fetch=None):
        from threading import Lock
        from .locations import fetch_public_json

        self.fetch = fetch or fetch_public_json
        self.cache = {}
        self.lock = Lock()

    def get(self, place, zone, start, end, *, fahrenheit=False):
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo

        now = datetime.now(timezone.utc)
        today = now.astimezone(ZoneInfo(zone)).date()
        if end < today or start > today + timedelta(days=15):
            return []
        key = place["latitude"], place["longitude"], zone
        with self.lock:
            data = self.cache.get(key)
            if not data or now - data["fetched"] > timedelta(minutes=30):
                data = self.fetch("https://api.open-meteo.com/v1/forecast", {
                    "latitude": key[0], "longitude": key[1], "timezone": zone,
                    "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code", "forecast_days": 16,
                    "current": "temperature_2m",
                })
                if not isinstance(data, dict):
                    return []
                data["fetched"] = datetime.now(timezone.utc)
                try:
                    observed = datetime.fromisoformat(data["current"]["time"])
                    if observed.tzinfo is None:
                        observed = observed.replace(tzinfo=ZoneInfo(zone))
                    data["observed"] = observed
                except (KeyError, TypeError, ValueError):
                    pass
                if len(self.cache) >= 128:
                    self.cache.pop(next(iter(self.cache)))
                self.cache[key] = data
        return [view for offset in range((end - start).days + 1)
                if (view := weather_view(data, start + timedelta(days=offset),
                                         datetime.now(timezone.utc), fahrenheit=fahrenheit))]
