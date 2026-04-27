import os
import asyncio
import logging
from telegram import Update, BotCommand
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode
from news_fetcher import NewsFetcher
from ai_ranker import AIRanker

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

fetcher = NewsFetcher(NEWS_API_KEY)
ranker = AIRanker()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 *Welcome to your News Digest Bot!*\n\n"
        "Use these commands to get curated news:\n\n"
        "💰 /investment — Investment & funding news\n"
        "🚀 /startup — Startup & founder stories\n"
        "🧠 /insights — Professional insights\n"
        "🏢 /breakdown — Company & tech breakdowns\n"
        "📰 /news — All 4 topics at once\n\n"
        "_Powered by NewsAPI_"
    )
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


async def send_topic(update: Update, context: ContextTypes.DEFAULT_TYPE, topic: str):
    msg = await update.message.reply_text(f"⏳ Fetching {topic} news...")
    try:
        articles = fetcher.fetch(topic)
        if not articles:
            await msg.edit_text(f"😕 No articles found for *{topic}*.", parse_mode=ParseMode.MARKDOWN)
            return
        formatted = await ranker.rank_and_format(articles, topic)
        await msg.edit_text(formatted, parse_mode=ParseMode.MARKDOWN, disable_web_page_preview=True)
    except Exception as e:
        logger.error(f"Error fetching {topic}: {e}")
        await msg.edit_text(f"❌ Something went wrong fetching {topic} news. Please try again.")


async def investment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_topic(update, context, "investment")

async def startup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_topic(update, context, "startup")

async def insights(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_topic(update, context, "insights")

async def breakdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_topic(update, context, "breakdown")


async def news_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📰 Fetching all 4 topics, this may take a moment...")
    for topic in ["investment", "startup", "insights", "breakdown"]:
        await send_topic(update, context, topic)
        await asyncio.sleep(1)


async def post_init(application: Application):
    commands = [
        BotCommand("start", "Welcome message & help"),
        BotCommand("news", "All 4 topics at once"),
        BotCommand("investment", "Investment & funding news"),
        BotCommand("startup", "Startup & founder stories"),
        BotCommand("insights", "Professional insights"),
        BotCommand("breakdown", "Company & tech breakdowns"),
    ]
    await application.bot.set_my_commands(commands)


def main():
    if not all([TELEGRAM_TOKEN, NEWS_API_KEY]):
        raise ValueError("Missing env vars. Check TELEGRAM_TOKEN and NEWS_API_KEY")

    app = Application.builder().token(TELEGRAM_TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("news", news_all))
    app.add_handler(CommandHandler("investment", investment))
    app.add_handler(CommandHandler("startup", startup))
    app.add_handler(CommandHandler("insights", insights))
    app.add_handler(CommandHandler("breakdown", breakdown))

    logger.info("Bot started. Polling...")
    app.run_polling()


if __name__ == "__main__":
    main()