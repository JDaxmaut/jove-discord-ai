import discord
from discord.ext import commands
import json
import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
if not DISCORD_TOKEN:
    raise ValueError("DISCORD_TOKEN not set in .env file")

TOKEN = DISCORD_TOKEN
HISTORY_DIR = "history"

os.makedirs(HISTORY_DIR, exist_ok=True)


def history_path():
    return os.path.join(HISTORY_DIR, "history.json")


def load_user_history(user_id):
    path = history_path()
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        all_histories = json.load(f)
    return all_histories.get(str(user_id), [])


def save_user_history(user_id, history):
    path = history_path()
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            all_histories = json.load(f)
    else:
        all_histories = {}
    all_histories[str(user_id)] = history
    with open(path, "w", encoding="utf-8") as f:
        json.dump(all_histories, f, ensure_ascii=False, indent=4)


def delete_user_history(user_id):
    path = history_path()
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        all_histories = json.load(f)
    if str(user_id) in all_histories:
        del all_histories[str(user_id)]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(all_histories, f, ensure_ascii=False, indent=4)


intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

active_talk_sessions = {}


@bot.event
async def on_ready():
    print(f"Bot connected as {bot.user}")
    await bot.tree.sync()


import asyncio
from cogs import talk, ai, search, admin


async def main():
    await talk.setup(bot, active_talk_sessions, load_user_history, save_user_history, delete_user_history)
    await search.setup(bot)
    talk_cog = None
    for cog in bot.cogs.values():
        if hasattr(cog, "splitters") and hasattr(cog, "use_splitters"):
            talk_cog = cog
            break
    if talk_cog:
        await ai.setup(bot, load_user_history, save_user_history, active_talk_sessions,
                       splitters=talk_cog.splitters, use_splitters=lambda: talk_cog.use_splitters)
    else:
        await ai.setup(bot, load_user_history, save_user_history, active_talk_sessions)
    await bot.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())