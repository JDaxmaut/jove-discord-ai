import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import os


class SearchCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="search", description="Search Google")
    async def search_command(self, interaction: discord.Interaction, query: str):
        api_key = os.getenv("GOOGLE_API_KEY")
        cse_id = os.getenv("GOOGLE_CSE_ID")
        if not api_key or not cse_id:
            await interaction.response.send_message("Search is not configured (missing API key or CSE ID).")
            return
        results = await self.google_search(query, api_key, cse_id)
        response_message = "\n\n".join(results)
        if len(response_message) > 2000:
            response_message = response_message[:1990] + "... (truncated)"
        await interaction.response.send_message(response_message)

    async def google_search(self, query, api_key, cse_id, num=3):
        search_url = "https://www.googleapis.com/customsearch/v1"
        params = {
            "q": query,
            "key": api_key,
            "cx": cse_id,
            "num": num,
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(search_url, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    results = []
                    for item in data.get("items", []):
                        title = item.get("title")
                        link = item.get("link")
                        snippet = item.get("snippet")
                        results.append(f"**{title}**\n{snippet}\n{link}")
                    return results
                else:
                    return [f"Search error: {resp.status}"]


async def setup(bot):
    await bot.add_cog(SearchCog(bot))