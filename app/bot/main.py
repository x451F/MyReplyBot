from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.bot.config import Settings, configure_logging
from app.bot.db.session import create_engine, create_session_factory, init_db
from app.bot.handlers import business, callbacks, rules, start
from app.bot.middlewares.database import DatabaseMiddleware

logger = logging.getLogger(__name__)


async def main() -> None:
    settings = Settings()
    settings.ensure_runtime_dirs()
    configure_logging(settings.log_level)

    engine = create_engine(settings.database_url)
    session_factory = create_session_factory(engine)
    await init_db(engine)

    bot = Bot(token=settings.bot_token.get_secret_value())
    dp = Dispatcher(storage=MemoryStorage())
    dp.update.outer_middleware(DatabaseMiddleware(session_factory))
    dp.include_routers(start.router, rules.router, business.router, callbacks.router)

    allowed_updates = dp.resolve_used_update_types()
    logger.info("Starting polling allowed_updates=%s", allowed_updates)
    try:
        await dp.start_polling(bot, allowed_updates=allowed_updates)
    finally:
        await bot.session.close()
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
