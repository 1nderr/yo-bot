import os

from dotenv import load_dotenv

load_dotenv()


def get_token():
    var = os.getenv("TOKEN")
    return var if var else ""


def get_channel_id():
    var = os.getenv("CHANNEL_ID")
    return int(var) if var else 0


def get_timezone():
    var = os.getenv("TZ_IDENTIFIER")
    return var if var else "America/New_York"


def get_yo_emoji():
    var = os.getenv("YO_EMOJI")
    return var if var else ""


def get_no_emoji():
    var = os.getenv("NO_EMOJI")
    return var if var else ""


def get_yo_schedule_hour():
    var = os.getenv("YO_SCHEDULE_HOUR")
    return int(var) if var else 0


def get_yo_schedule_minute():
    var = os.getenv("YO_SCHEDULE_MINUTE")
    return int(var) if var else 0


def get_weather_schedule_hour():
    var = os.getenv("WEATHER_SCHEDULE_HOUR")
    return int(var) if var else 0


def get_weather_schedule_minute():
    var = os.getenv("WEATHER_SCHEDULE_MINUTE")
    return int(var) if var else 0


def get_latitude():
    var = os.getenv("LATITUDE")
    return float(var) if var else 0


def get_longitude():
    var = os.getenv("LONGITUDE")
    return float(var) if var else 0
