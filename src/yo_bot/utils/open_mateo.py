import openmeteo_requests
import requests_cache
from retry_requests import retry

from yo_bot.utils.env import get_latitude, get_longitude

cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)  # pyright: ignore[reportArgumentType]


url = "https://api.open-meteo.com/v1/forecast"
params = {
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
    "timezone": "America/New_York",
    "wind_speed_unit": "mph",
    "temperature_unit": "fahrenheit",
    "precipitation_unit": "inch",
}


def get_current_weather():
    responses = openmeteo.weather_api(url, params=params)
    response = responses[0]

    current = response.Current()
    if current == None:
        return {}

    temp = current.Variables(0)
    humidity = current.Variables(1)
    feels = current.Variables(2)
    precip = current.Variables(3)
    wind = current.Variables(4)
    code = current.Variables(5)
    is_day = current.Variables(6)

    return {
        "code": code.Value() if code else 0,
        "feels": round(feels.Value()) if feels else 0,
        "humidity": round(humidity.Value()) if humidity else 0,
        "precip": round(precip.Value()) if precip else 0,
        "temp": round(temp.Value()) if temp else 0,
        "wind": round(wind.Value()) if wind else 0,
        "is_day": is_day if is_day else 0,
    }
