from datetime import datetime, date as date_type
from typing import Optional
from sqlalchemy import BigInteger, ForeignKey, String, Text, DateTime, Date, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    username: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    interface_lang: Mapped[str] = mapped_column(String(10), default="uz")  # uz / ru / en
    level: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)  # A1–C2 (CEFR)
    xp: Mapped[int] = mapped_column(default=0)
    coins: Mapped[int] = mapped_column(default=0)
    hearts: Mapped[int] = mapped_column(default=5)  # Oddiy foydalanuvchida max 5
    last_hearts_update: Mapped[datetime] = mapped_column(default=datetime.utcnow)  # Jonlarni qayta tiklash uchun
    streak_count: Mapped[int] = mapped_column(default=0)
    last_active_date: Mapped[Optional[date_type]] = mapped_column(Date, nullable=True)
    is_premium: Mapped[bool] = mapped_column(default=False)
    premium_until: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    referral_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    is_banned: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)


class Lesson(Base):
    __tablename__ = "lessons"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    level: Mapped[str] = mapped_column(String(10), nullable=False)  # A1-C2
    content: Mapped[str] = mapped_column(Text, nullable=False)
    order_index: Mapped[int] = mapped_column(default=0)
    xp_reward: Mapped[int] = mapped_column(default=10)


class Vocabulary(Base):
    __tablename__ = "vocabulary"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    word: Mapped[str] = mapped_column(String(255), nullable=False)
    translation: Mapped[str] = mapped_column(String(255), nullable=False)
    example_sentence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    level: Mapped[str] = mapped_column(String(10), nullable=False)  # A1-C2
    topic: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    audio_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)


class Quiz(Base):
    __tablename__ = "quizzes"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_id: Mapped[Optional[int]] = mapped_column(ForeignKey("lessons.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    level: Mapped[str] = mapped_column(String(10), nullable=False)


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    quiz_id: Mapped[int] = mapped_column(ForeignKey("quizzes.id"), nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[str] = mapped_column(String(50), nullable=False)  # single, multiple, typing, audio


class QuizAnswer(Base):
    __tablename__ = "quiz_answers"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("quiz_questions.id"), nullable=False)
    answer_text: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(default=False)


class Quest(Base):
    __tablename__ = "quests"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    required_level: Mapped[str] = mapped_column(String(10), nullable=False)
    xp_reward: Mapped[int] = mapped_column(default=50)
    coin_reward: Mapped[int] = mapped_column(default=10)
    steps_count: Mapped[int] = mapped_column(default=1)
    is_active: Mapped[bool] = mapped_column(default=True)


class QuestStep(Base):
    __tablename__ = "quest_steps"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    quest_id: Mapped[int] = mapped_column(ForeignKey("quests.id"), nullable=False)
    step_order: Mapped[int] = mapped_column(default=1)
    step_type: Mapped[str] = mapped_column(String(50), nullable=False)  # lesson, quiz, vocab, speaking
    reference_id: Mapped[int] = mapped_column(nullable=False)  # lesson_id, quiz_id, vocabulary_id, speaking_id h.k.


class UserProgress(Base):
    __tablename__ = "user_progress"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)  # lesson, quiz, quest, vocab
    entity_id: Mapped[int] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="started")  # started, completed
    score: Mapped[int] = mapped_column(default=0)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class Achievement(Base):
    __tablename__ = "achievements"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    icon: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    condition_type: Mapped[str] = mapped_column(String(100), nullable=False)  # streak_7, level_up, xp_1000
    condition_value: Mapped[int] = mapped_column(default=0)


class UserAchievement(Base):
    __tablename__ = "user_achievements"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    achievement_id: Mapped[int] = mapped_column(ForeignKey("achievements.id"), nullable=False)
    unlocked_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)


class DailyTask(Base):
    __tablename__ = "daily_tasks"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    task_type: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    xp_reward: Mapped[int] = mapped_column(default=10)
    date: Mapped[date_type] = mapped_column(Date, nullable=False)


class UserDailyTask(Base):
    __tablename__ = "user_daily_tasks"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    task_id: Mapped[int] = mapped_column(ForeignKey("daily_tasks.id"), nullable=False)
    is_completed: Mapped[bool] = mapped_column(default=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class Referral(Base):
    __tablename__ = "referrals"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    inviter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    invited_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    bonus_given: Mapped[bool] = mapped_column(default=False)


class Payment(Base):
    __tablename__ = "payments"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    amount: Mapped[float] = mapped_column(nullable=False)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)  # Payme, Click, Stars
    status: Mapped[str] = mapped_column(String(50), default="pending")  # pending, completed, failed
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)


class Feedback(Base):
    __tablename__ = "feedback"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="open")  # open, closed
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
