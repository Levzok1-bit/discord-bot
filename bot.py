import discord
from discord.ext import commands
import os
import asyncio

# Токен берём из переменной окружения DISCORD_TOKEN
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"✅ Бот запущен как {bot.user}")

    # Синхронизация slash-команд
    try:
        synced = await bot.tree.sync()
        print(f"🔧 Синхронизировано {len(synced)} slash-команд")
    except Exception as e:
        print(e)


async def load_cogs():
    for file in os.listdir("./cogs"):
        if file.endswith(".py"):
            await bot.load_extension(f"cogs.{file[:-3]}")
            print(f"📦 Загружен модуль: {file}")


async def main():
    async with bot:
        await load_cogs()
        await bot.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
