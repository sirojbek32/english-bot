from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update, Message, CallbackQuery
from database.requests.user_repo import get_user_by_telegram_id
from utils.logger import logger


class BanCheckMiddleware(BaseMiddleware):
    """
    Middleware: har bir so'rovda Telegram foydalanuvchisini DB dan topib,
    data["db_user"] ga o'rnatadi. DbSessionMiddleware tartibiga bog'liq emas —
    o'z sessionini yaratadi.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # dp.update.outer_middleware da event = Update bo'ladi
        tg_user = None
        if isinstance(event, Update):
            if event.message and event.message.from_user:
                tg_user = event.message.from_user
            elif event.callback_query and event.callback_query.from_user:
                tg_user = event.callback_query.from_user
            elif event.inline_query and event.inline_query.from_user:
                tg_user = event.inline_query.from_user
        elif hasattr(event, "from_user") and event.from_user:
            tg_user = event.from_user

        user = None
        if tg_user:
            # O'z sessionini yaratadi — DbSessionMiddleware tartibiga bog'liq emas
            from database.engine import async_session_maker
            try:
                async with async_session_maker() as session:
                    user = await get_user_by_telegram_id(session, tg_user.id)
                    if user:
                        logger.debug(f"BanCheck ✅ tg={tg_user.id} → DB user id={user.id} ({user.full_name})")
                    else:
                        logger.debug(f"BanCheck ❌ tg={tg_user.id} → DB da yo'q")
            except Exception as e:
                logger.error(f"BanCheckMiddleware DB xato: {e}", exc_info=True)

        # Ban tekshiruvi
        if user and user.is_banned:
            if isinstance(event, Update):
                actual = event.message or event.callback_query
                if isinstance(actual, Message):
                    await actual.answer("🚫 Siz botdan foydalanishdan chetlatilgansiz.")
                elif isinstance(actual, CallbackQuery):
                    await actual.answer("🚫 Siz bloklangansiz!", show_alert=True)
            return

        # db_user ni handler uchun data ga qo'shamiz
        data["db_user"] = user
        return await handler(event, data)
