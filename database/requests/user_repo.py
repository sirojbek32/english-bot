from datetime import datetime, date as date_type
from typing import Optional, Sequence
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import User

async def get_user_by_telegram_id(session: AsyncSession, telegram_id: int) -> Optional[User]:
    stmt = select(User).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def create_user(
    session: AsyncSession,
    telegram_id: int,
    full_name: str,
    username: Optional[str] = None,
    interface_lang: str = "uz",
    referral_id: Optional[int] = None
) -> User:
    user = User(
        telegram_id=telegram_id,
        full_name=full_name,
        username=username,
        interface_lang=interface_lang,
        referral_id=referral_id,
        hearts=5,
        last_hearts_update=datetime.utcnow()
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

async def update_user_lang(session: AsyncSession, telegram_id: int, lang: str) -> None:
    stmt = update(User).where(User.telegram_id == telegram_id).values(interface_lang=lang)
    await session.execute(stmt)
    await session.commit()

async def update_user_level(session: AsyncSession, telegram_id: int, level: str) -> None:
    stmt = update(User).where(User.telegram_id == telegram_id).values(level=level)
    await session.execute(stmt)
    await session.commit()

async def add_xp_and_coins(session: AsyncSession, telegram_id: int, xp_amount: int, coins_amount: int) -> User:
    user = await get_user_by_telegram_id(session, telegram_id)
    if user:
        user.xp += xp_amount
        user.coins += coins_amount
        await session.commit()
        await session.refresh(user)
    return user

async def get_leaderboard(session: AsyncSession, limit: int = 10) -> Sequence[User]:
    stmt = select(User).order_by(User.xp.desc()).limit(limit)
    result = await session.execute(stmt)
    return result.scalars().all()

async def update_streak(session: AsyncSession, telegram_id: int, current_date: date_type) -> None:
    user = await get_user_by_telegram_id(session, telegram_id)
    if not user:
        return
    
    if user.last_active_date is None:
        user.streak_count = 1
    else:
        delta = current_date - user.last_active_date
        if delta.days == 1:
            user.streak_count += 1
        elif delta.days > 1:
            user.streak_count = 1
            
    user.last_active_date = current_date
    await session.commit()

async def deduct_heart(session: AsyncSession, telegram_id: int) -> int:
    user = await get_user_by_telegram_id(session, telegram_id)
    if not user:
        return 0
    if user.is_premium:
        return user.hearts
        
    # Check if hearts need to be restored first
    await restore_hearts_if_needed(session, user)
    
    if user.hearts > 0:
        user.hearts -= 1
        await session.commit()
    return user.hearts

async def restore_hearts_if_needed(session: AsyncSession, user: User) -> None:
    if user.is_premium:
        user.hearts = 5
        await session.commit()
        return
        
    if user.hearts >= 5:
        return
        
    now = datetime.utcnow()
    diff = now - user.last_hearts_update
    hours = diff.total_seconds() / 3600
    hearts_to_add = int(hours / 4)  # 1 heart per 4 hours
    
    if hearts_to_add > 0:
        user.hearts = min(5, user.hearts + hearts_to_add)
        user.last_hearts_update = now
        await session.commit()
