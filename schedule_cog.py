import datetime
from asyncio import TimeoutError
from zoneinfo import ZoneInfo

from discord import Embed
from discord.ext import commands, tasks

from env import (
    CHANNEL_ID,
    NO_EMOJI,
    TZ_IDENTIFIER,
    WEATHER_SCHEDULE_HOUR,
    WEATHER_SCHEDULE_MINUTE,
    YO_EMOJI,
    YO_SCHEDULE_HOUR,
    YO_SCHEDULE_MINUTE,
)

yo_time = datetime.time(
    hour=YO_SCHEDULE_HOUR, minute=YO_SCHEDULE_MINUTE, tzinfo=ZoneInfo(TZ_IDENTIFIER)
)

weather_time = datetime.time(
    hour=WEATHER_SCHEDULE_HOUR,
    minute=WEATHER_SCHEDULE_MINUTE,
    tzinfo=ZoneInfo(TZ_IDENTIFIER),
)


def check_reaction(reaction, user):
    return str(reaction.emoji) in [YO_EMOJI, NO_EMOJI]


class ScheduleCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.say_yo.start()
        self.send_weather.start()

    def cog_unload(self):
        self.say_yo.cancel()
        self.send_weather.start()

    @tasks.loop(time=weather_time)
    async def send_weather(self):
        channel = self.bot.get_channel(CHANNEL_ID)
        condition = "Sunny"
        condition_emoji = "☀️"
        color = 0x006BB6
        high = 68
        low = 31
        precipitation = 85
        wind = 8
        humidity = 85
        e = Embed(title=f"{condition_emoji} {condition} {condition_emoji}", color=color)
        e.add_field(name="Temperature", value=f"{high}°F / {low}°F")
        e.add_field(name="Precipitation", value=f"{precipitation}%")
        e.add_field(name="Wind", value=f"{wind} mph")
        e.add_field(name="Humidity", value=f"{humidity}%")
        await channel.send(embed=e)

    @tasks.loop(time=yo_time)
    async def say_yo(self):
        channel = self.bot.get_channel(CHANNEL_ID)

        message = await channel.send(embed=Embed(title="Yo or No?", color=0x006BB6))
        await message.add_reaction(YO_EMOJI)
        await message.add_reaction(NO_EMOJI)

        reacted_users = set()
        while True:
            try:
                reaction, user = await self.bot.wait_for(
                    "reaction_add", check=check_reaction, timeout=5400.0
                )

                if str(reaction.emoji) == NO_EMOJI or str(reaction.emoji) == YO_EMOJI:
                    await channel.send("**%s:** %s" % (user, str(reaction.emoji)))
                    reacted_users.add(user)

                if len(reacted_users) == 3:
                    break

            except TimeoutError:
                break
