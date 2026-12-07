import builtins
import datetime
from zoneinfo import ZoneInfo

from discord import Embed
from discord.ext import commands, tasks

from yo_bot.cogs.weather import get_current_weather, get_weather_emoji
from yo_bot.env import (
    get_channel_id,
    get_no_emoji,
    get_timezone,
    get_weather_schedule_hour,
    get_weather_schedule_minute,
    get_yo_emoji,
    get_yo_schedule_hour,
    get_yo_schedule_minute,
)

yo_time = datetime.time(
    hour=get_yo_schedule_hour(),
    minute=get_yo_schedule_minute(),
    tzinfo=ZoneInfo(get_timezone()),
)

weather_time = datetime.time(
    hour=get_weather_schedule_hour(),
    minute=get_weather_schedule_minute(),
    tzinfo=ZoneInfo(get_timezone()),
)


def check_reaction(reaction):
    return str(reaction.emoji) in [get_yo_emoji(), get_no_emoji()]


class ScheduleCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.say_yo.start()
        self.send_daily_weather.start()

    async def cog_unload(self):
        self.say_yo.cancel()
        self.send_daily_weather.cancel()

    @commands.command("weather")
    async def send_current_weather(self, _):
        channel = self.bot.get_channel(get_channel_id())
        await channel.send(embed=self.build_current_weather_embed())

    @tasks.loop(time=weather_time)
    async def send_daily_weather(self):
        channel = self.bot.get_channel(get_channel_id())
        await channel.send(embed=self.build_current_weather_embed())

    def build_current_weather_embed(self):
        current = get_current_weather()
        code = current["code"]
        emoji, color = get_weather_emoji(code, current["is_day"])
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
        e.add_field(name="Precip.", value=f"{precip}%")
        e.add_field(name="Wind", value=f"{wind} mph")
        e.add_field(name="Humidity", value=f"{humidity}%")
        return e

    @tasks.loop(time=yo_time)
    async def say_yo(self):
        channel = self.bot.get_channel(get_channel_id())

        message = await channel.send(embed=Embed(title="Yo or No?", color=0x006BB6))
        await message.add_reaction(get_yo_emoji())
        await message.add_reaction(get_no_emoji())

        reacted_users = set()
        while True:
            try:
                reaction, user = await self.bot.wait_for(
                    "reaction_add", check=check_reaction, timeout=5400.0
                )

                if (
                    str(reaction.emoji) == get_no_emoji()
                    or str(reaction.emoji) == get_yo_emoji()
                ):
                    await channel.send("**%s:** %s" % (user, str(reaction.emoji)))
                    reacted_users.add(user)

                if len(reacted_users) == 3:
                    break

            except builtins.TimeoutError:
                break
