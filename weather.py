import openmeteo_requests
import requests_cache
from retry_requests import retry

from env import LATITUDE, LONGITUDE

cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "current": [
        "temperature_2m",
        "relative_humidity_2m",
        "apparent_temperature",
        "precipitation",
        "wind_speed_10m",
        "weather_code",
        "is_day",
    ],
    "timezone": "America/New_York",
    "wind_speed_unit": "mph",
    "temperature_unit": "fahrenheit",
    "precipitation_unit": "inch",
}


def get_weather_emoji(code, is_day):
    if code in (13, 17, 29) or 95 <= code <= 99:
        return "⛈️", 0x006BB6

    if 4 <= code <= 12 or code == 28 or 30 <= code <= 35 or 40 <= code <= 49:
        return "🌫️", 0xE3E3E3

    if (
        code in (22, 23, 26, 93, 94)
        or 36 <= code <= 39
        or 68 <= code <= 79
        or 83 <= code <= 86
    ):
        return "🌨️", 0

    if (
        code in (14, 15, 16, 20, 21, 24, 25, 27)
        or 50 <= code <= 67
        or 80 <= code <= 82
        or 87 <= code <= 92
    ):
        return "🌧️", 0x006BB6

    if not is_day and code in (0, 1, 2):
        return "🌙", 0x6F3C96
    if code in (0, 1):
        return "☀️", 0xF2BB50
    if code == 2:
        return "🌤️", 0xF2BB50
    return "☁️", 0xE3E3E3


def get_current_weather():
    responses = openmeteo.weather_api(url, params=params)

    response = responses[0]

    current = response.Current()
    current_temperature_2m = current.Variables(0).Value()
    current_relative_humidity_2m = current.Variables(1).Value()
    current_apparent_temperature = current.Variables(2).Value()
    current_precipitation = current.Variables(3).Value()
    current_wind_speed_10m = current.Variables(4).Value()
    current_weather_code = current.Variables(5).Value()
    current_is_day = current.Variables(6).Value()

    return {
        "code": current_weather_code,
        "feels": round(current_apparent_temperature),
        "humidity": round(current_relative_humidity_2m),
        "precip": round(current_precipitation),
        "temp": round(current_temperature_2m),
        "wind": round(current_wind_speed_10m),
        "is_day": current_is_day,
    }
