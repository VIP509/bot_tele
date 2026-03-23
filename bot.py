import os
import anthropic
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

FACT_CHECK_PROMPT = """You are a news fact-checker. Use web search to verify claims with current information.
Check Ground News (ground.news) as a priority source alongside Reuters, AP News, BBC, and other credible outlets.

Respond in this exact format using plain text (no markdown bold, use CAPS for labels):

VERDICT: [True / False / Misleading / Partially True / Mixed / Unverified]
CONFIDENCE: [0-100]%
KEY FINDING: [one sentence max]

ANALYSIS:
[2-3 sentences explaining the evidence]

SOURCES CHECKED:
- [source 1 and how they covered it]
- [source 2]
- [source 3]"""

BIAS_PROMPT = """You are a media bias analyst. Search how different outlets cover this topic.
Check Ground News (ground.news) for bias data. Search left, centrist, and right-leaning outlets.

Respond in this exact format using plain text (no markdown bold, use CAPS for labels):

VERDICT: [overall accuracy of the claim]
CONFIDENCE: [0-100]%

LEFT-LEANING COVERAGE (NYT, CNN, MSNBC):
[2 sentences on how they frame it]

CENTRIST COVERAGE (Reuters, AP, BBC):
[2 sentences on how they frame it]

RIGHT-LEANING COVERAGE (Fox News, NY Post):
[2 sentences on how they frame it]

GROUND NEWS BLIND SPOT:
[1-2 sentences — is one side ignoring this story?]

CONCLUSION:
[2 sentences — consensus vs what's disputed]"""

DEEP_PROMPT = """You are a thorough investigative fact-checker. Do a deep investigation using web search.
Check Ground News (ground.news), official sources, academic studies, and multiple news outlets.

Respond in this exact format using plain text:

VERDICT: [True / False / Misleading / Partially True / Mixed / Unverified]
CONFIDENCE: [0-100]%

WHAT'S TRUE:
[2 sentences]

WHAT'S FALSE OR MISLEADING:
[2 sentences]

IMPORTANT CONTEXT:
[2 sentences of background]

SOURCES CONSULTED:
- [list 4-5 sources with brief notes]"""


def run_claude(system_prompt: str, claim: str) -> str:
    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            tools=[{"type": "web_search_20250305", "name": "web_search"}],
            system=system_prompt,
            messages=[{"role": "user", "content": f'Analyze this claim: "{claim}"'}]
        )
        text_blocks = [b.text for b in response.content if hasattr(b, "text")]
        return "\n".join(text_blocks).strip() or "No response generated."
    except Exception as e:
        return f"Error contacting Claude API: {str(e)}"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to the News Fact-Checker bot!\n\n"
        "Just send me any news claim or headline and I'll verify it using live web search "
        "including Ground News, Reuters, AP, BBC and more.\n\n"
        "COMMANDS:\n"
        "/check [claim] — Standard fact-check\n"
        "/bias [claim] — Media bias analysis (left vs right vs center)\n"
        "/deep [claim] — Deep investigation\n"
        "/help — Show this message\n\n"
        "Or just type any claim directly and I'll fact-check it!"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "HOW TO USE:\n\n"
        "Just send a claim as a message, or use:\n\n"
        "/check [claim] — Fact-check with verdict, confidence & sources\n"
        "/bias [claim] — See how left, center & right outlets cover it\n"
        "/deep [claim] — In-depth investigation with full context\n\n"
        "EXAMPLES:\n"
        '• "The Great Wall is visible from space"\n'
        '• /bias Democrats caused airport long lines\n'
        '• /deep Iran peace deal 2026\n\n'
        "Sources always include Ground News, Reuters, AP, BBC and more."
    )


async def check_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    claim = " ".join(context.args)
    if not claim:
        await update.message.reply_text("Please provide a claim.\nExample: /check The moon is made of cheese")
        return
    await process_claim(update, claim, FACT_CHECK_PROMPT, "🔍 Fact-checking")


async def bias_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    claim = " ".join(context.args)
    if not claim:
        await update.message.reply_text("Please provide a topic.\nExample: /bias Democrats caused airport delays")
        return
    await process_claim(update, claim, BIAS_PROMPT, "⚖️ Analyzing media bias")


async def deep_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    claim = " ".join(context.args)
    if not claim:
        await update.message.reply_text("Please provide a claim.\nExample: /deep Iran peace deal 2026")
        return
    await process_claim(update, claim, DEEP_PROMPT, "🔬 Running deep investigation")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    claim = update.message.text.strip()
    await process_claim(update, claim, FACT_CHECK_PROMPT, "🔍 Fact-checking")


async def process_claim(update: Update, claim: str, prompt: str, action: str):
    msg = await update.message.reply_text(f"{action}...\n\nSearching Ground News, Reuters, AP and more. This takes 10-20 seconds.")
    result = run_claude(prompt, claim)
    await msg.edit_text(
        f'CLAIM: "{claim}"\n\n{result}\n\n─────────────\nPowered by Claude + Ground News',
        parse_mode=None
    )


def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("check", check_command))
    app.add_handler(CommandHandler("bias", bias_command))
    app.add_handler(CommandHandler("deep", deep_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
