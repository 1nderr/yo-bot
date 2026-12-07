import asyncio

import discord
from discord.ext import commands

from yo_bot.cogs.weather import WeatherCog
from yo_bot.cogs.yo import YoCog
from yo_bot.utils.env import get_token

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="?", description="Tyrese Maxey", intents=intents)


async def main():
    async with bot:
        await bot.add_cog(YoCog(bot))
        await bot.add_cog(WeatherCog(bot))
        await bot.start(get_token())


asyncio.run(main())
