# Jove Remote Bot

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Discord.py](https://img.shields.io/badge/discord.py-powered-7289DA.svg)
![Gemini](https://img.shields.io/badge/Gemini%20AI-integrated-orange.svg)
![Google](https://img.shields.io/badge/Google%20Search-integrated-blue.svg)
![Status](https://img.shields.io/badge/status-draft-yellow.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

<p align="center">
  <img src="jove.jpg" alt="Jove" width="200">
</p>

A Discord AI assistant bot powered by Google Gemini with chat mode, Google search, and auto-ping features.

## Features

### Talk Mode
- `/talk` — Activate conversation mode. The bot replies to all your messages in the channel with AI-generated responses
- `/stoptalking` — Deactivate and clear chat history
- `/delete_chat` — Delete all messages since talk mode was activated
- `/splitters` — Toggle human-like message splitting (typing delays, punctuation breaks)

### AI Personality
The bot uses Google Gemini 2.0 Flash with a custom personality. It's slightly toxic, sarcastic, and writes in lowercase with minimal punctuation. Personality evolves through conversation.

### Google Search
- `/search <query>` — Search Google directly from Discord. Returns top 3 results with snippets.

### Auto-Ping
Every hour with ~33% chance, the bot pings a random online member with a Gemini-generated message like "what are you up to?" or "im bored".

### Chat History
Per-user conversation history is stored in `history/history.json`. History is limited to 50 messages per user and cleared on `/stoptalking`.

## Setup

### Requirements
- Python 3.8+
- Discord bot token
- Google Gemini API key (free tier available)
- (Optional) Google Custom Search API key + CSE ID

### Installation

```bash
git clone <repo-url>
cd jove-remote-bot
pip install -r requirements.txt
```

### Configuration

1. Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

2. Fill in your tokens:
```env
DISCORD_TOKEN=your_discord_bot_token
GEMINI_API_KEY=your_gemini_api_key
GOOGLE_API_KEY=your_google_custom_search_api_key
GOOGLE_CSE_ID=your_google_custom_search_engine_id
```

### Running

```bash
python bot.py
```

## Commands

| Command | Description |
|---|---|
| `/talk` | Activate AI chat mode |
| `/stoptalking` | Deactivate chat mode |
| `/delete_chat` | Delete talk mode messages |
| `/splitters <bool>` | Toggle message splitting |
| `/search <query>` | Google search |
| `/ping` | Test the auto-ping feature |

## Project Structure

```
jove-remote-bot/
├── bot.py              # Main entry point
├── cogs/
│   ├── __init__.py
│   ├── ai.py           # Gemini AI integration
│   ├── talk.py         # Talk mode commands
│   ├── search.py       # Google search
│   └── admin.py        # Auto-ping system
├── .env.example        # Environment config template
├── .gitignore
├── requirements.txt
└── README.md
```