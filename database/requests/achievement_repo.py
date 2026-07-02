from typing import Optional, Sequence
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Achievement, UserAchievement

async def get_all_achievements(session: AsyncSession) -> Sequence[Achievement]:
    stmt = select(Achievement)
    result = await session.execute(stmt)
    return result.scalars().all()

async def get_user_achievements(session: AsyncSession, user_id: int) -> Sequence[Achievement]:
    stmt = select(Achievement).join(
        UserAchievement, UserAchievement.achievement_id == Achievement.id
    ).where(UserAchievement.user_id == user_id)
    result = await session.execute(stmt)
    return result.scalars().all()

async def unlock_achievement(session: AsyncSession, user_id: int, achievement_id: int) -> bool:
    # Check if already unlocked
    stmt = select(UserAchievement).where(
        UserAchievement.user_id == user_id,
        UserAchievement.achievement_id == achievement_id
    )
    res = await session.execute(stmt)
    if res.scalar_one_or_none():
        return False  # Already unlocked
        
    ua = UserAchievement(
        user_id=user_id,
        achievement_id=achievement_id,
        unlocked_at=datetime.utcnow()
    )
    session.add(ua)
    await session.commit()
    return True
