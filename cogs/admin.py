import discord
from discord.ext import commands, tasks
import random
import aiohttp
import os


class PingerCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.ping_task.start()

    @tasks.loop(hours=1)
    async def ping_task(self):
        if random.random() < 0.33:
            for guild in self.bot.guilds:
                online_members = [m for m in guild.members if m.status == discord.Status.online and not m.bot]
                if online_members:
                    member = random.choice(online_members)
                    channel = guild.text_channels[0] if guild.text_channels else None
                    if channel:
                        msg = await self.generate_message()
                        await channel.send(f"{member.mention}, {msg}")

    async def generate_message(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return random.choice([
                "what are you up to?", "im bored", "tell me something new",
                "wanna chat?", "so, hows life?"
            ])
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        prompt = (
            "Generate a short Discord message to ping a friend and see what they're doing. "
            "Examples: 'what are you up to?', 'im bored', 'tell me something new', "
            "'wanna chat?', 'so, hows life?'. Be creative, dont repeat examples."
        )
        headers = {"Content-Type": "application/json", "X-goog-api-key": api_key}
        data = {"contents": [{"parts": [{"text": prompt}]}]}
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    result = await resp.json()
                    return result["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            return random.choice([
                "what are you up to?", "im bored", "tell me something new",
                "wanna chat?", "so, hows life?"
            ])

    @commands.hybrid_command(name="ping", description="Test the ping script")
    async def ping_command(self, ctx):
        guild = ctx.guild
        online_members = [m for m in guild.members if m.status == discord.Status.online and not m.bot]
        if not online_members:
            await ctx.reply("No online members to ping.")
            return
        member = random.choice(online_members)
        msg = await self.generate_message()
        await ctx.send(f"{member.mention}, {msg}")


async def setup(bot):
    await bot.add_cog(PingerCog(bot))