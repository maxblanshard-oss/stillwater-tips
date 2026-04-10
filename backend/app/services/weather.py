"""Open-Meteo weather client. Free, no API key required."""
import httpx
from datetime import datetime, timezone
from app.models.schemas import CurrentConditions

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

WIND_DIRECTION_LABELS = [
    "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
    "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
]


def degrees_to_compass(deg: float) -> str:
    idx = round(deg / 22.5) % 16
    return WIND_DIRECTION_LABELS[idx]


def get_season(month: int) -> str:
    return {12: "winter", 1: "winter", 2: "winter",
            3: "spring", 4: "spring", 5: "spring",
            6: "summer", 7: "summer", 8: "summer",
            9: "autumn", 10: "autumn", 11: "autumn"}[month]


def get_wind_band(kph: float) -> str:
    if kph <= 8:   return "calm"
    if kph <= 20:  return "light"
    if kph <= 35:  return "moderate"
    if kph <= 50:  return "strong"
    return "gale"


def get_temp_band(celsius: float) -> str:
    if celsius < 6:   return "cold"
    if celsius < 12:  return "cool"
    if celsius < 18:  return "mild"
    return "warm"


def get_light_level(cloud_pct: float) -> str:
    if cloud_pct < 30:  return "bright"
    if cloud_pct < 70:  return "mixed"
    return "overcast"


def get_time_of_day(hour: int) -> str:
    if hour < 5:   return "night"
    if hour < 7:   return "dawn"
    if hour < 11:  return "morning"
    if hour < 14:  return "midday"
    if hour < 17:  return "afternoon"
    if hour < 20:  return "dusk"
    return "night"


async def fetch_conditions(lat: float, lng: float) -> CurrentConditions:
    params = {
        "latitude": lat,
        "longitude": lng,
        "current": [
            "temperature_2m",
            "windspeed_10m",
            "winddirection_10m",
            "cloudcover",
            "precipitation",
            "surface_pressure",
        ],
        "models": "ukmo_seamless",
        "timezone": "Europe/London",
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(OPEN_METEO_URL, params=params)
        resp.raise_for_status()
        data = resp.json()

    cur = data["current"]
    now = datetime.now(timezone.utc)
    month = now.month
    hour = now.hour

    wind_kph: float = cur.get("windspeed_10m", 0.0)
    wind_deg: float = cur.get("winddirection_10m", 0.0)
    cloud: float = cur.get("cloudcover", 50.0)
    temp: float = cur.get("temperature_2m", 10.0)
    precip: float = cur.get("precipitation", 0.0)
    pressure: float = cur.get("surface_pressure")

    return CurrentConditions(
        timestamp=now.isoformat(),
        air_temp_c=round(temp, 1),
        wind_speed_kph=round(wind_kph, 1),
        wind_direction_deg=round(wind_deg, 1),
        wind_direction_label=degrees_to_compass(wind_deg),
        cloud_cover_pct=round(cloud, 0),
        precipitation_mm=round(precip, 2),
        pressure_hpa=round(pressure, 1) if pressure else None,
        season=get_season(month),
        light_level=get_light_level(cloud),
        time_of_day=get_time_of_day(hour),
        wind_band=get_wind_band(wind_kph),
        temp_band=get_temp_band(temp),
    )
