import datetime
from typing import cast, override
from zoneinfo import ZoneInfo

from discord import Embed
from discord.abc import Messageable
from discord.ext import commands, tasks

from yo_bot.utils.env import (
    get_channel_id,
    get_timezone,
    get_weather_schedule_hour,
    get_weather_schedule_minute,
)
from yo_bot.utils.open_mateo import get_weather

weather_time: datetime.time = datetime.time(
    hour=get_weather_schedule_hour(),
    minute=get_weather_schedule_minute(),
    tzinfo=ZoneInfo(get_timezone()),
)


class WeatherCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot: commands.Bot = bot
        _ = self.send_daily_weather.start()

    @override
    async def cog_unload(self) -> None:
        self.send_daily_weather.cancel()

    @commands.command("weather")
    async def send_weather(self, _: commands.Context[commands.Bot]) -> None:
        channel = cast(Messageable, self.bot.get_channel(get_channel_id()))
        _ = await channel.send(embed=self.build_weather_embed())

    @tasks.loop(time=weather_time)
    async def send_daily_weather(self) -> None:
        channel = cast(Messageable, self.bot.get_channel(get_channel_id()))
        _ = await channel.send(embed=self.build_weather_embed())

    def build_weather_embed(self) -> Embed:
        weather = get_weather()
        current = weather["current"]
        daily = weather["daily"]

        code = current["code"]
        emoji, color = self.get_weather_emoji(code, current["is_day"])
        temp = current["temp"]
        feels = current["feels"]
        precip = current["precip"]
        wind = current["wind"]
        humidity = current["humidity"]

        e = Embed(
            title=f"{emoji}  |  {temp}°F",
            description=f"Feels like {feels}°F",
            color=color,
        )

        _ = e.add_field(name="Precip.", value=f"{precip}%")
        _ = e.add_field(name="Wind", value=f"{wind} mph")
        _ = e.add_field(name="humidity", value=f"{humidity}%")

        daily = weather["daily"]
        today = datetime.datetime.now(ZoneInfo(get_timezone())).date()
        forecast: list[str] = []

        for i, entry in enumerate(daily.values()):
            day_name = (today + datetime.timedelta(days=i)).strftime("%a")
            day_emoji, _ = self.get_weather_emoji(entry["code"], is_day=True)
            line = f"{day_name} {day_emoji} {entry['high']:>3}° /{entry['low']:>3}°"
            if entry["precip"] > 10:
                line += f"  💧{entry['precip']}%"
            forecast.append(line)

        _ = e.add_field(
            name="Forecast",
            value="```\n" + "\n".join(forecast) + "\n```",
            inline=False,
        )

        return e

    def get_weather_emoji(self, code: int, is_day: bool) -> tuple[str, int]:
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
            return "🌨️", 0xFFFFFF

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
