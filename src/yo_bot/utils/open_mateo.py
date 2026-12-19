from typing import Any, TypedDict

import openmeteo_requests
import pandas as pd
import requests_cache
from openmeteo_sdk.WeatherApiResponse import WeatherApiResponse
from retry_requests import retry

from yo_bot.utils.env import get_latitude, get_longitude


class CurrentWeather(TypedDict):
    code: int
    feels: int
    humidity: int
    precip: int
    precip_in: float
    temp: int
    wind: int
    is_day: bool


class DailyEntry(TypedDict):
    high: int
    low: int
    code: int
    precip: int


class Weather(TypedDict):
    current: CurrentWeather
    daily: dict[str, DailyEntry]


cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)  # pyright: ignore[reportArgumentType]


url: str = "https://api.open-meteo.com/v1/forecast"
params: dict[str, Any] = {
    "latitude": get_latitude(),
    "longitude": get_longitude(),
    "current": [
        "temperature_2m",
        "relative_humidity_2m",
        "apparent_temperature",
        "precipitation",
        "wind_speed_10m",
        "weather_code",
        "is_day",
    ],
    "daily": [
        "temperature_2m_max",
        "weather_code",
        "temperature_2m_min",
        "precipitation_probability_max",
    ],
    "forecast_days": 7,
    "timezone": "America/New_York",
    "wind_speed_unit": "mph",
    "temperature_unit": "fahrenheit",
    "precipitation_unit": "inch",
}


def extract_current(response: WeatherApiResponse) -> CurrentWeather | None:
    current = response.Current()
    if current is None:
        return None

    def val(i: int) -> float:
        var = current.Variables(i)
        return var.Value() if var is not None else 0.0

    return {
        "temp": round(val(0)),
        "humidity": round(val(1)),
        "feels": round(val(2)),
        "precip_in": round(val(3), 2),
        "wind": round(val(4)),
        "code": int(val(5)),
        "is_day": bool(val(6)),
        "precip": 0,
    }


def extract_daily(response: WeatherApiResponse) -> dict[str, DailyEntry]:
    daily = response.Daily()
    if daily is None:
        return {}

    def arr(i: int) -> Any:
        var = daily.Variables(i)
        return var.ValuesAsNumpy() if var is not None else []

    highs = arr(0)
    codes = arr(1)
    lows = arr(2)
    precips = arr(3)

    offset = pd.Timedelta(seconds=response.UtcOffsetSeconds())
    dates = pd.date_range(
        start=pd.to_datetime(daily.Time(), unit="s", utc=True) + offset,
        end=pd.to_datetime(daily.TimeEnd(), unit="s", utc=True) + offset,
        freq=pd.Timedelta(seconds=daily.Interval()),
        inclusive="left",
    )

    final_data: dict[str, DailyEntry] = {}
    for i, date in enumerate(dates):
        final_data[f"{date.month}-{date.day}"] = {
            "high": round(float(highs[i])),
            "low": round(float(lows[i])),
            "code": int(codes[i]),
            "precip": round(float(precips[i])),
        }

    return final_data


def get_weather() -> Weather:
    responses = openmeteo.weather_api(url, params=params)
    response = responses[0]

    daily = extract_daily(response)
    current = extract_current(response)
    if current is None:
        raise RuntimeError("Open-Meteo returned no current conditions")

    if daily:
        current["precip"] = next(iter(daily.values()))["precip"]

    return {"current": current, "daily": daily}
