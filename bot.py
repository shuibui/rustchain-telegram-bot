#!/usr/bin/env python3
"""
RustChain Telegram Bot - Check wallet balance and miner status
Reward: 10 RTC for shuibui
"""

import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    AIORateLimiter,
)

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Config
NODE_URL = os.environ.get("NODE_URL", "https://50.28.86.131")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")

# Rate limiter: 1 request per 5 seconds per user
user_timestamps = {}
RATE_LIMIT = 5  # seconds


def rate_limit_check(user_id: int) -> bool:
    """Check if user is rate limited. Returns True if allowed."""
    import time
    now = time.time()
    if user_id in user_timestamps:
        if now - user_timestamps[user_id] < RATE_LIMIT:
            return False
    user_timestamps[user_id] = now
    return True


async def fetch_json(endpoint: str):
    """Fetch data from RustChain node."""
    import urllib.request
    import json
    try:
        url = f"{NODE_URL}{endpoint}"
        with urllib.request.urlopen(url, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        logger.error(f"API error: {e}")
        return None


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "RustChain Bot\n"
        "/balance <wallet> - Check RTC balance\n"
        "/miners - List active miners\n"
        "/epoch - Current epoch info\n"
        "/price - RTC reference rate\n"
        "/help - Show this help"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start_command(update, context)


async def balance_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not rate_limit_check(update.message.from_user.id):
        await update.message.reply_text("Rate limited. Wait 5 seconds.")
        return

    if not context.args:
        await update.message.reply_text("Usage: /balance <wallet_name>")
        return

    wallet = context.args[0]
    data = await fetch_json(f"/wallet/balance?wallet_id={wallet}")

    if data is None:
        await update.message.reply_text("Node offline or error. Try again later.")
        return

    balance = data.get("balance", "unknown")
    await update.message.reply_text(f"Wallet: {wallet}\nBalance: {balance} RTC")


async def miners_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not rate_limit_check(update.message.from_user.id):
        await update.message.reply_text("Rate limited. Wait 5 seconds.")
        return

    data = await fetch_json("/api/miners")

    if data is None:
        await update.message.reply_text("Node offline or error. Try again later.")
        return

    miners = data.get("miners", []) if isinstance(data, dict) else data
    if not miners:
        await update.message.reply_text("No active miners.")
        return

    count = len(miners) if isinstance(miners, list) else "?"
    await update.message.reply_text(f"Active miners: {count}\nNode: {NODE_URL}")


async def epoch_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not rate_limit_check(update.message.from_user.id):
        await update.message.reply_text("Rate limited. Wait 5 seconds.")
        return

    data = await fetch_json("/epoch")

    if data is None:
        await update.message.reply_text("Node offline or error. Try again later.")
        return

    epoch = data.get("epoch", "?")
    progress = data.get("progress", "?")
    await update.message.reply_text(f"Epoch: {epoch}\nProgress: {progress}%")


async def price_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("RTC Reference Rate: $0.10 USD")


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.warning(f"Update {update} caused error {context.error}")


def main():
    if not BOT_TOKEN:
        print("ERROR: BOT_TOKEN not set")
        return

    # Build application
    app = Application.builder().token(BOT_TOKEN).build()

    # Add handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("balance", balance_command))
    app.add_handler(CommandHandler("miners", miners_command))
    app.add_handler(CommandHandler("epoch", epoch_command))
    app.add_handler(CommandHandler("price", price_command))

    # Error handler
    app.add_error_handler(error_handler)

    print(f"RustChain Bot starting... Node: {NODE_URL}")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
