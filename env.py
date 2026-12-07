import os

from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
YO_SCHEDULE_HOUR = int(os.getenv("YO_SCHEDULE_HOUR"))
YO_SCHEDULE_MINUTE = int(os.getenv("YO_SCHEDULE_MINUTE"))
WEATHER_SCHEDULE_HOUR = int(os.getenv("WEATHER_SCHEDULE_HOUR"))
WEATHER_SCHEDULE_MINUTE = int(os.getenv("WEATHER_SCHEDULE_MINUTE"))
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))
TZ_IDENTIFIER = os.getenv("TZ_IDENTIFIER")
YO_EMOJI = os.getenv("YO_EMOJI")
NO_EMOJI = os.getenv("NO_EMOJI")
LATITUDE = float(os.getenv("LATITUDE"))
LONGITUDE = float(os.getenv("LONGITUDE"))
