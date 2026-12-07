import asyncio

import discord
from discord.ext import commands

from yo_bot.cogs.schedule_cog import ScheduleCog
from yo_bot.env import get_token

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="?", description="Tyrese Maxey", intents=intents)


async def main():
    async with bot:
        await bot.add_cog(ScheduleCog(bot))
        await bot.start(get_token())


asyncio.run(main())
