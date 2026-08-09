import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage
import asyncio
from dotenv import load_dotenv

from handlers import register_handlers
from database import Database
import logging

# Logging setup
logging.basicConfig(level=logging.INFO)

load_dotenv()

BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

async def main():
    # Bot initialization
    bot = Bot(token=BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Database initialization
    db = Database()

    # Register handlers
    register_handlers(dp, db, OPENAI_API_KEY)

    # Start the bot
    await dp.start_polling(bot)

if __name__ == '__main__':
    print("Bot is running...")
    asyncio.run(main())
