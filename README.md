# News Fact-Checker Telegram Bot

A Telegram bot that fact-checks news claims using Claude AI + live web search,
with Ground News, Reuters, AP, BBC and more as priority sources.

---

## Commands

| Command | Description |
|---|---|
| `/check [claim]` | Standard fact-check with verdict, confidence & sources |
| `/bias [claim]` | Media bias analysis — left vs center vs right coverage |
| `/deep [claim]` | Deep investigation with full context |
| Just type anything | Auto fact-checks any plain message |

---

## Setup (5 minutes)

### Step 1 — Create your Telegram bot

1. Open Telegram and search for **@BotFather**
2. Send `/newbot`
3. Choose a name (e.g. "My Fact Checker")
4. Choose a username ending in `bot` (e.g. `myfactcheck_bot`)
5. Copy the **token** BotFather gives you — looks like `123456789:ABCdef...`

### Step 2 — Get your Anthropic API key

1. Go to https://console.anthropic.com
2. Click **API Keys** → **Create Key**
3. Copy your key — looks like `sk-ant-...`

### Step 3 — Deploy to Railway

1. Go to https://railway.app and sign up (free)
2. Click **New Project** → **Deploy from GitHub repo**
3. Push this folder to a GitHub repo first, then connect it
   — OR — use **Deploy from local** with the Railway CLI:
   ```
   npm install -g @railway/cli
   railway login
   railway init
   railway up
   ```

### Step 4 — Add environment variables in Railway

In your Railway project dashboard:
1. Click your service → **Variables**
2. Add these two variables:

```
TELEGRAM_TOKEN = your_telegram_bot_token_here
ANTHROPIC_API_KEY = your_anthropic_api_key_here
```

3. Railway will auto-redeploy. Your bot is live!

---

## Test it

Open Telegram, find your bot by its username, send `/start` — done!

Try:
- `The Great Wall of China is visible from space`
- `/bias Democrats caused airport long lines`
- `/deep Iran peace deal 2026`

---

## Cost estimate

- **Railway**: Free tier covers ~500 hours/month (enough for personal use)
- **Anthropic API**: ~$0.003 per fact-check with Claude Sonnet
- **Telegram Bot API**: Free

For heavy use (100+ checks/day), budget ~$5-10/month total.

---

## Files

```
factcheck-bot/
├── bot.py            # Main bot code
├── requirements.txt  # Python dependencies
├── railway.toml      # Railway deployment config
└── README.md         # This file
```
