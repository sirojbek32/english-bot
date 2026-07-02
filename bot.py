import asyncio
import sys
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import settings
from utils.logger import logger
from database.engine import engine, async_session_maker
from database.models import Base, Lesson, Quiz, QuizQuestion, QuizAnswer, Achievement, Quest, QuestStep

# Import Middlewares
from middlewares.db_middleware import DbSessionMiddleware
from middlewares.throttling import ThrottlingMiddleware
from middlewares.ban_check_middleware import BanCheckMiddleware
from middlewares.i18n_middleware import I18nMiddleware

# Import Handlers
from handlers.user import start, placement_test, profile, lessons, settings as settings_handler, quests, leaderboard, achievements

async def seed_data():
    """Barcha darajalar uchun darslar, questlar va achievementlarni seed qiladi."""
    from database.seed import seed_all_levels, seed_achievements
    async with async_session_maker() as session:
        try:
            await seed_achievements(session)
            await seed_all_levels(session)
        except Exception as e:
            logger.error(f"Seed xatosi: {e}", exc_info=True)

async def main():
    logger.info("Starting bot initialization...")
    
    # Create DB tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Seed DB tables
    await seed_data()

    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Register Middlewares
    # BanCheckMiddleware o'z sessionini yaratadi, tartib muhim emas
    dp.update.outer_middleware(DbSessionMiddleware(async_session_maker))
    dp.update.outer_middleware(BanCheckMiddleware())
    dp.update.outer_middleware(ThrottlingMiddleware(limit=0.5))
    dp.update.outer_middleware(I18nMiddleware())

    # Include Routers
    dp.include_router(start.router)
    dp.include_router(placement_test.router)
    dp.include_router(profile.router)
    dp.include_router(lessons.router)
    dp.include_router(settings_handler.router)
    dp.include_router(quests.router)
    dp.include_router(leaderboard.router)
    dp.include_router(achievements.router)

    logger.info("Bot is starting polling...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
