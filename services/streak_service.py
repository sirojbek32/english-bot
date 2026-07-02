from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import User
from database.requests.user_repo import update_streak

async def update_user_daily_streak(session: AsyncSession, user: User) -> None:
    today = date.today()
    await update_streak(session, user.telegram_id, today)
