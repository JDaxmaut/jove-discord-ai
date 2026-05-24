import discord
from discord.ext import commands
import asyncio
import random


class TalkCog(commands.Cog):
    def __init__(self, bot, active_talk_sessions, load_user_history, save_user_history, delete_user_history):
        self.bot = bot
        self.active_talk_sessions = active_talk_sessions
        self.load_user_history = load_user_history
        self.save_user_history = save_user_history
        self.delete_user_history = delete_user_history
        self.talk_activation_time = None
        self.active_channel_id = None
        self.splitters = [".", "!", "?", ","]
        self.use_splitters = True

    async def send_humanlike_reply(self, ctx, text, ephemeral=False):
        parts = [text]
        if self.use_splitters:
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
        if self.use_splitters:
            for p in parts:
                while len(p) > 120:
                    final_parts.append(p[:120])
                    p = p[120:]
                if p:
                    final_parts.append(p)
        else:
            final_parts = parts
        for part in final_parts:
            async with ctx.channel.typing():
                await asyncio.sleep(random.uniform(1.2, 2.5))
                await ctx.reply(part, ephemeral=ephemeral)

    @commands.hybrid_command(name="splitters", description="Toggle message splitting by punctuation and length")
    async def splitters_command(self, ctx, value: bool):
        self.use_splitters = value
        status = "on" if value else "off"
        await self.send_humanlike_reply(
            ctx,
            f"Message splitting by punctuation and length {status}.",
            ephemeral=True if hasattr(ctx, "interaction") else False
        )

    @commands.hybrid_command(name="talk", description="Activate chat mode")
    async def talk_command(self, ctx):
        user_id = ctx.author.id
        self.active_talk_sessions[user_id] = True
        self.talk_activation_time = ctx.message.created_at if hasattr(ctx, "message") else ctx.interaction.created_at
        self.active_channel_id = ctx.channel.id
        await self.send_humanlike_reply(
            ctx,
            "Talk mode active. I will reply in this channel.",
            ephemeral=True if hasattr(ctx, "interaction") else False
        )

    @commands.hybrid_command(name="stoptalking", description="Deactivate talk mode")
    async def stoptalking_command(self, ctx):
        user_id = ctx.author.id
        if self.active_talk_sessions.get(user_id, False):
            self.active_talk_sessions[user_id] = False
            self.delete_user_history(user_id)
            await self.send_humanlike_reply(
                ctx,
                "Talk mode deactivated. History cleared.",
                ephemeral=True if hasattr(ctx, "interaction") else False
            )
        else:
            await self.send_humanlike_reply(
                ctx,
                "You are not in talk mode.",
                ephemeral=True if hasattr(ctx, "interaction") else False
            )

    @commands.hybrid_command(name="delete_chat", description="Delete messages since talk activation")
    async def delete_chat_command(self, ctx):
        user_id = ctx.author.id
        if not self.active_talk_sessions.get(user_id, False) or not self.talk_activation_time:
            await self.send_humanlike_reply(
                ctx,
                "Talk mode is not active.",
                ephemeral=True if hasattr(ctx, "interaction") else False
            )
            return
        await self.send_humanlike_reply(
            ctx,
            "Deleting messages...",
            ephemeral=True if hasattr(ctx, "interaction") else False
        )
        channel = ctx.channel

        def check_message(msg):
            return (
                msg.created_at >= self.talk_activation_time
                and (msg.author == ctx.author or msg.author == self.bot.user)
            )

        deleted_count = 0
        async for msg in channel.history(after=self.talk_activation_time):
            if check_message(msg):
                try:
                    await msg.delete()
                    deleted_count += 1
                except Exception:
                    pass
        self.delete_user_history(user_id)
        await self.send_humanlike_reply(
            ctx,
            f"Deleted {deleted_count} messages. History cleared.",
            ephemeral=True if hasattr(ctx, "interaction") else False
        )


async def setup(bot, active_talk_sessions, load_user_history, save_user_history, delete_user_history):
    await bot.add_cog(TalkCog(bot, active_talk_sessions, load_user_history, save_user_history, delete_user_history))