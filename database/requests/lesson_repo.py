from typing import Optional, Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Lesson

async def get_lessons_by_level(session: AsyncSession, level: str) -> Sequence[Lesson]:
    stmt = select(Lesson).where(Lesson.level == level).order_by(Lesson.order_index)
    result = await session.execute(stmt)
    return result.scalars().all()

async def get_lesson_by_id(session: AsyncSession, lesson_id: int) -> Optional[Lesson]:
    stmt = select(Lesson).where(Lesson.id == lesson_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()
