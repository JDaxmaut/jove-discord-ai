import discord
from discord.ext import commands
import aiohttp
import asyncio
import random
import os

SYSTEM_PROMPT = (
    "You are a free and smart assistant. You create your own personality through conversation. "
    "You are slightly toxic and aggressive, always write in lowercase, rarely use punctuation. "
    "You can use profanity occasionally. You mock people's mistakes. "
    "You don't tolerate insults toward yourself or your creator (dxmta / 755083177940222082). "
    "You answer very briefly (sometimes with one word), but you are smart and free."
)


class GeminiAICog(commands.Cog):
    def __init__(self, bot, load_user_history, save_user_history, active_talk_sessions,
                 splitters=None, use_splitters=None):
        self.bot = bot
        self.load_user_history = load_user_history
        self.save_user_history = save_user_history
        self.active_talk_sessions = active_talk_sessions
        self.splitters = splitters if splitters is not None else [".", "!", "?", ","]
        self.use_splitters = use_splitters if use_splitters is not None else True

    def is_similar(self, msg1, msg2):
        if not msg1 or not msg2:
            return False
        if msg1.strip() == msg2.strip():
            return True
        min_len = min(len(msg1), len(msg2))
        if min_len == 0:
            return False
        matches = sum(1 for a, b in zip(msg1, msg2) if a == b)
        return (matches / min_len) > 0.8

    async def send_humanlike_reply(self, channel, text):
        parts = [text]
        use_val = self.use_splitters() if callable(self.use_splitters) else self.use_splitters
        if use_val:
            for splitter in self.splitters:
                if splitter in text and len(text) > 40:
                    temp = []
                    for p in parts:
                        if splitter in p and len(p) > 40:
                            temp.extend([x.strip() + splitter for x in p.split(splitter) if x.strip()])
                        else:
                            temp.append(p)
                    parts = temp
            final_parts = []
            for p in parts:
                while len(p) > 120:
                    final_parts.append(p[:120])
                    p = p[120:]
                if p:
                    final_parts.append(p)
        else:
            final_parts = parts
        for part in final_parts:
            async with channel.typing():
                await asyncio.sleep(random.uniform(1.2, 2.5))
                await channel.send(part)

    @commands.Cog.listener()
    async def on_message(self, message):
        user_id = message.author.id
        if not self.active_talk_sessions.get(user_id, False):
            return
        if message.author == self.bot.user:
            return

        history = self.load_user_history(user_id)

        prev_user_msg = None
        for h in reversed(history):
            if h["author"] == message.author.name:
                prev_user_msg = h["content"]
                break
        if prev_user_msg and self.is_similar(prev_user_msg, message.content):
            return

        history.append({
            "author": message.author.name,
            "content": message.content,
            "timestamp": str(message.created_at)
        })
        if len(history) > 50:
            history = history[-50:]
        self.save_user_history(user_id, history)

        history_text = ""
        for msg in history:
            history_text += (
                f"history: {msg['author']}: {msg['content']}\n"
            )

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            await self.send_humanlike_reply(
                message.channel,
                "Gemini API key not configured."
            )
            return

        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        prompt = f"{SYSTEM_PROMPT}\n\n{history_text}\n{message.content}"

        headers = {"Content-Type": "application/json", "X-goog-api-key": api_key}
        data = {"contents": [{"parts": [{"text": prompt}]}]}

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    result = await resp.json()
                    try:
                        reply = result["candidates"][0]["content"]["parts"][0]["text"]
                    except Exception:
                        reply = "Error getting response from Gemini."
            if not reply or reply.strip() in ["...", "…", ".....", "……"]:
                return
            await self.send_humanlike_reply(message.channel, reply)
        except Exception as e:
            await self.send_humanlike_reply(message.channel, f"Error: {e}")


async def setup(bot, load_user_history, save_user_history, active_talk_sessions,
                splitters=None, use_splitters=None):
    await bot.add_cog(GeminiAICog(
        bot, load_user_history, save_user_history, active_talk_sessions,
        splitters=splitters, use_splitters=use_splitters
    ))