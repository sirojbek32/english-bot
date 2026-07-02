from typing import Optional, Sequence
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Quest, QuestStep, UserProgress

async def get_quests_by_level(session: AsyncSession, level: str) -> Sequence[Quest]:
    stmt = select(Quest).where(Quest.required_level == level, Quest.is_active == True)
    result = await session.execute(stmt)
    return result.scalars().all()

async def get_quest_steps(session: AsyncSession, quest_id: int) -> Sequence[QuestStep]:
    stmt = select(QuestStep).where(QuestStep.quest_id == quest_id).order_by(QuestStep.step_order)
    result = await session.execute(stmt)
    return result.scalars().all()

async def get_user_progress(
    session: AsyncSession, user_id: int, entity_type: str, entity_id: int
) -> Optional[UserProgress]:
    stmt = select(UserProgress).where(
        UserProgress.user_id == user_id,
        UserProgress.entity_type == entity_type,
        UserProgress.entity_id == entity_id
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def save_progress(
    session: AsyncSession, user_id: int, entity_type: str, entity_id: int, status: str = "completed", score: int = 0
) -> UserProgress:
    progress = await get_user_progress(session, user_id, entity_type, entity_id)
    if not progress:
        progress = UserProgress(
            user_id=user_id,
            entity_type=entity_type,
            entity_id=entity_id,
            status=status,
            score=score,
            completed_at=datetime.utcnow() if status == "completed" else None
        )
        session.add(progress)
    else:
        progress.status = status
        progress.score = score
        if status == "completed":
            progress.completed_at = datetime.utcnow()
    await session.commit()
    await session.refresh(progress)
    return progress
