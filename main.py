"""
main.py — Milliarderlar Klubi Bot
────────────────────────────────────
Aiogram 3 · aiosqlite · aiohttp · Railway ready

ARXITEKTURA:
  ┌─────────────────────────────────────────┐
  │  aiohttp (health check — Railway uchun) │
  │  :PORT /health → 200 OK                 │
  └─────────────────────────────────────────┘
           ↕
  ┌─────────────────────────────────────────┐
  │  aiogram Dispatcher (polling)           │
  │  Middlewares: RateLimit, Logging        │
  │  Routers: start → admin → menu → ...   │
  └─────────────────────────────────────────┘
           ↕
  ┌─────────────────────────────────────────┐
  │  aiosqlite (Railway /data/bot.db)       │
  └─────────────────────────────────────────┘

ROUTER TARTIBI (o'zgartirmang!):
  1. start      — /start, /admin, parol FSM
  2. admin      — admin tugmalari (IsAdmin() per-handler)
  3. fsm_router — admin FSM state handlers
  4. menu       — 💎 🤝 📢 📦 🔗
  5. shorts     — 🔥
  6. videos     — 🎬 🎙 🔍 + kod regex (oxirda!)
  7. fallback   — log unhandled

MUHIM: admin.router da router.message.filter(IsAdmin()) YO'Q —
aks holda user xabarlari menu/videos ga yetmaydi.
"""

import asyncio
import json
import logging
import signal
import sys
from datetime import datetime

from aiohttp import web
from aiogram import Bot, Dispatcher, Router, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, ErrorEvent

from config import cfg
from database.db import init_db, close_db, get_db
from middlewares.rate_limit import RateLimitMiddleware
from middlewares.logging_mw import LoggingMiddleware
from utils.exceptions import global_error_handler
from handlers import start, menu, videos, shorts, marketing, admin

# ─── LOGGING ──────────────────────────────────────────────────────────────────

LOG_FORMAT = "%(asctime)s [%(levelname)-8s] %(name)-20s | %(message)s"
LOG_LEVEL  = logging.DEBUG if cfg.ENV == "development" else logging.INFO

logging.basicConfig(
    level=LOG_LEVEL,
    format=LOG_FORMAT,
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)

# Tashqi kutubxona loglarini susaytirish
logging.getLogger("aiogram").setLevel(logging.WARNING)
logging.getLogger("aiosqlite").setLevel(logging.WARNING)
logging.getLogger("aiohttp").setLevel(logging.WARNING)

logger = logging.getLogger("MK.Main")


# ─── HEALTH SERVER ────────────────────────────────────────────────────────────

_start_time = datetime.utcnow()

async def handle_health(_req: web.Request) -> web.Response:
    uptime = (datetime.utcnow() - _start_time).total_seconds()
    try:
        db = get_db()
        async with db.execute("SELECT COUNT(*) as c FROM users") as cur:
            row = await cur.fetchone()
        users = row["c"] if row else 0
        db_ok = True
    except Exception:
        users = 0
        db_ok = False

    data = {
        "status":    "ok" if db_ok else "degraded",
        "uptime_s":  round(uptime),
        "env":       cfg.ENV,
        "db":        "ok" if db_ok else "error",
        "users":     users,
    }
    status = 200 if db_ok else 503
    return web.Response(
        text=json.dumps(data, ensure_ascii=False),
        content_type="application/json",
        status=status,
    )


async def handle_root(_req: web.Request) -> web.Response:
    return web.Response(text="✅ Milliarderlar Klubi Bot ishlamoqda")


async def start_health_server() -> web.AppRunner:
    app = web.Application()
    app.router.add_get("/",       handle_root)
    app.router.add_get("/health", handle_health)
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", cfg.PORT)
    await site.start()
    logger.info("🌐 Health server: http://0.0.0.0:%s/health", cfg.PORT)
    return runner


# ─── FALLBACK ROUTER ──────────────────────────────────────────────────────────

fallback_router = Router()

@fallback_router.message()
async def unhandled_message(message: Message) -> None:
    uid  = message.from_user.id if message.from_user else "?"
    text = message.text or f"[{message.content_type}]"
    logger.warning("UNHANDLED | uid=%-10s | %r", uid, text[:80])


# ─── MAIN ─────────────────────────────────────────────────────────────────────

async def main() -> None:
    logger.info("=" * 60)
    logger.info("🚀  MILLIARDERLAR KLUBI BOT  |  env=%s", cfg.ENV)
    logger.info("=" * 60)
    logger.info("DB path : %s", cfg.DB_PATH)
    logger.info("Port    : %s", cfg.PORT)
    logger.info("Admins  : %s", cfg.ADMIN_IDS or "parol orqali kirish")
    logger.info("Referral: %s ta taklif → VIP", cfg.REFERRAL_VIP_THRESHOLD)

    # 1. Database
    await init_db()

    # 2. Health server (Railway restart qilmasligi uchun zarur)
    runner = await start_health_server()

    # 3. Bot
    bot = Bot(
        token=cfg.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    # 4. Dispatcher
    dp = Dispatcher(storage=MemoryStorage())

    # 5. Middlewares (tartib muhim)
    dp.message.middleware(LoggingMiddleware())
    dp.callback_query.middleware(LoggingMiddleware())
    dp.message.middleware(RateLimitMiddleware())

    # 6. Global error handler
    dp.errors.register(global_error_handler)

    # 7. Routers
    dp.include_router(start.router)       # /start, /admin, parol
    dp.include_router(admin.router)       # admin tugmalari
    dp.include_router(admin.fsm_router)   # admin FSM states
    dp.include_router(menu.router)        # 💎 🤝 📢 📦 🔗
    dp.include_router(shorts.router)      # 🔥
    dp.include_router(marketing.router)   # rezerv
    dp.include_router(videos.router)      # 🎬 🎙 🔍 + kod regex
    dp.include_router(fallback_router)    # debug

    logger.info("✅ %d router ro'yxatdan o'tdi", 8)

    # 8. Startup xabari adminga
    async def on_startup(bot: Bot) -> None:
        logger.info("🤖 BOT JONLI — polling boshlandi")
        for admin_id in cfg.ADMIN_IDS:
            try:
                me = await bot.get_me()
                await bot.send_message(
                    admin_id,
                    f"🚀 <b>Bot ishga tushdi!</b>\n\n"
                    f"🤖 @{me.username}\n"
                    f"🌍 Muhit: <b>{cfg.ENV}</b>\n"
                    f"🗄 DB: <code>{cfg.DB_PATH}</code>",
                )
            except Exception:
                pass

    async def on_shutdown(bot: Bot) -> None:
        logger.info("⏹  Bot to'xtatilmoqda...")
        for admin_id in cfg.ADMIN_IDS:
            try:
                await bot.send_message(admin_id, "⏹ <b>Bot to'xtatildi.</b>")
            except Exception:
                pass

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # 9. Graceful shutdown
    stop_event = asyncio.Event()

    def _signal_handler(*_):
        logger.info("🛑 Signal qabul qilindi — to'xtamoqda...")
        stop_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _signal_handler)
        except NotImplementedError:
            pass  # Windows da signal_handler ishlamaydi

    # 10. Polling (drop_pending — restart da eski xabarlar yo'qotiladi)
    polling_task = asyncio.create_task(
        dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types(),
            drop_pending_updates=True,
        )
    )

    # To'xtatish signalini kutish
    try:
        await stop_event.wait()
    except (KeyboardInterrupt, asyncio.CancelledError):
        pass
    finally:
        polling_task.cancel()
        try:
            await polling_task
        except asyncio.CancelledError:
            pass

        await dp.emit_shutdown()
        await bot.session.close()
        await runner.cleanup()
        await close_db()
        logger.info("✅ Bot to'liq to'xtatildi")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
