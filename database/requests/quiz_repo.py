from typing import Optional, Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Quiz, QuizQuestion, QuizAnswer

async def get_quiz_by_lesson_id(session: AsyncSession, lesson_id: int) -> Optional[Quiz]:
    stmt = select(Quiz).where(Quiz.lesson_id == lesson_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def get_quizzes_by_level(session: AsyncSession, level: str) -> Sequence[Quiz]:
    stmt = select(Quiz).where(Quiz.level == level)
    result = await session.execute(stmt)
    return result.scalars().all()

async def get_quiz_questions(session: AsyncSession, quiz_id: int) -> Sequence[QuizQuestion]:
    stmt = select(QuizQuestion).where(QuizQuestion.quiz_id == quiz_id)
    result = await session.execute(stmt)
    return result.scalars().all()

async def get_question_answers(session: AsyncSession, question_id: int) -> Sequence[QuizAnswer]:
    stmt = select(QuizAnswer).where(QuizAnswer.question_id == question_id)
    result = await session.execute(stmt)
    return result.scalars().all()
