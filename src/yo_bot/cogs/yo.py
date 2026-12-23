import builtins
import datetime
from zoneinfo import ZoneInfo

from discord import Embed
from discord.ext import commands, tasks

from yo_bot.utils.env import (
    get_channel_id,
    get_no_emoji,
    get_timezone,
    get_yo_emoji,
    get_yo_schedule_hour,
    get_yo_schedule_minute,
)

yo_time = datetime.time(
    hour=get_yo_schedule_hour(),
    minute=get_yo_schedule_minute(),
    tzinfo=ZoneInfo(get_timezone()),
)


def check_reaction(reaction, user) -> bool:
    return str(reaction.emoji) in [get_yo_emoji(), get_no_emoji()]


class YoCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.say_yo.start()

    async def cog_unload(self):
        self.say_yo.cancel()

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
