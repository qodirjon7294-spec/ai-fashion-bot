import asyncio
import logging
import os
import sys
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.types import BotCommand

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

import config
import database as db
from handlers import start, catalog, cart, stylist, admin

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

async def handle_ping(request):
    return web.Response(text="24/7 AI Fashion Bot is Alive and Running!")

async def start_web_server():
    try:
        port = int(os.getenv("PORT", 8080))
        app = web.Application()
        app.router.add_get("/", handle_ping)
        app.router.add_get("/health", handle_ping)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "0.0.0.0", port)
        await site.start()
        logger.info(f"🌐 24/7 Web Server running on port {port}")
    except Exception as e:
        logger.warning(f"Web server error: {e}")

async def set_main_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="🚀 Ботни ишга тушириш"),
        BotCommand(command="catalog", description="🛍 Кийимлар каталоги"),
        BotCommand(command="cart", description="🛒 Саватча"),
        BotCommand(command="stylist", description="🤖 AI Стилист ва маслаҳат"),
        BotCommand(command="help", description="ℹ️ Дўкон ҳақида ва ёрдам"),
        BotCommand(command="admin", description="👑 Админ панель")
    ]
    await bot.set_my_commands(commands)

async def run_bot():
    if not config.BOT_TOKEN or config.BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("BOT_TOKEN ko'rsatilmagan! config.py yoki .env faylida bot tokenini sozlang.")
        sys.exit(1)
        
    db.init_db()
    
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )
    
    dp = Dispatcher()
    
    # Register routers in correct priority
    dp.include_router(admin.router)
    dp.include_router(start.router)
    dp.include_router(catalog.router)
    dp.include_router(cart.router)
    dp.include_router(stylist.router)
    
    await set_main_commands(bot)
    
    bot_info = await bot.get_me()
    logger.info(f"🚀 Bot muvaffaqiyatli ishga tushdi: @{bot_info.username} ({bot_info.first_name})")
    print(f"\n==========================================")
    print(f"  BOT ISHGA TUSHDI: @{bot_info.username}")
    print(f"  Telegramda ochib /start bosing!")
    print(f"==========================================\n")
    
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()

async def main():
    await asyncio.gather(
        start_web_server(),
        run_bot()
    )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot to'xtatildi.")