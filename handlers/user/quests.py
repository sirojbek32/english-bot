from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.requests.quest_repo import get_quests_by_level, get_quest_steps, get_user_progress, save_progress
from database.requests.lesson_repo import get_lesson_by_id
from database.requests.quiz_repo import get_quiz_by_lesson_id, get_quiz_questions, get_question_answers
from database.requests.user_repo import add_xp_and_coins
from keyboards.reply import get_main_menu
from states.registration import QuestStates, QuizStates
from services.xp_service import check_level_up
from services.achievement_service import check_and_unlock_achievements
from sqlalchemy.ext.asyncio import AsyncSession
from utils.logger import logger

router = Router()

def get_quests_markup(quests) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for q in quests:
        builder.row(InlineKeyboardButton(text=q.title, callback_data=f"quest_select_{q.id}"))
    return builder.as_markup()

@router.message(F.text.in_({"🏆 Questlar", "🏆 Квесты", "🏆 Quests"}))
async def show_quests(message: Message, db_user, session: AsyncSession, _):
    if not db_user:
        await message.answer("Siz ro'yxatdan o'tmagansiz. /start bilan boshlang.")
        return
    level = db_user.level or "A1"
    quests = await get_quests_by_level(session, level)
    if not quests:
        await message.answer(_("no_quests"), reply_markup=get_main_menu(_))
        return
    
    markup = get_quests_markup(quests)
    await message.answer(_("quests_title"), reply_markup=markup)

@router.callback_query(F.data.startswith("quest_select_"))
async def select_quest(callback: CallbackQuery, db_user, session: AsyncSession, _):
    quest_id = int(callback.data.split("_")[2])
    
    # Fetch quest and steps
    from sqlalchemy import select
    from database.models import Quest
    q_stmt = select(Quest).where(Quest.id == quest_id)
    quest = (await session.execute(q_stmt)).scalar_one_or_none()
    
    if not quest:
        await callback.answer("Quest topilmadi.")
        return
        
    steps = await get_quest_steps(session, quest_id)
    
    # Calculate progress
    completed_steps = 0
    for step in steps:
        prog = await get_user_progress(session, db_user.id, "quest_step", step.id)
        if prog and prog.status == "completed":
            completed_steps += 1
            
    text = _(
        "quest_details",
        title=quest.title,
        description=quest.description,
        steps=len(steps),
        xp=quest.xp_reward,
        coins=quest.coin_reward,
        completed_steps=completed_steps,
        total_steps=len(steps)
    )
    
    builder = InlineKeyboardBuilder()
    if completed_steps < len(steps):
        builder.add(InlineKeyboardButton(text=_("quest_start_btn"), callback_data=f"quest_run_{quest_id}"))
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data.startswith("quest_run_"))
async def run_quest(callback: CallbackQuery, state: FSMContext, db_user, session: AsyncSession, _):
    quest_id = int(callback.data.split("_")[2])
    await state.update_data(active_quest_id=quest_id)
    await process_next_step(callback.message, state, db_user, session, _)
    await callback.answer()

async def process_next_step(message, state: FSMContext, db_user, session: AsyncSession, _):
    data = await state.get_data()
    quest_id = data.get("active_quest_id")
    
    from sqlalchemy import select
    from database.models import Quest
    q_stmt = select(Quest).where(Quest.id == quest_id)
    quest = (await session.execute(q_stmt)).scalar_one_or_none()
    if not quest:
        await state.clear()
        return
        
    steps = await get_quest_steps(session, quest_id)
    
    next_step = None
    step_num = 0
    for idx, step in enumerate(steps, 1):
        prog = await get_user_progress(session, db_user.id, "quest_step", step.id)
        if not prog or prog.status != "completed":
            next_step = step
            step_num = idx
            break
            
    if not next_step:
        # Quest completed!
        # Give rewards
        await save_progress(session, db_user.id, "quest", quest_id, "completed", quest.xp_reward)
        await add_xp_and_coins(session, db_user.telegram_id, quest.xp_reward, quest.coin_reward)
        
        await message.answer(
            _("quest_completed_congrats", title=quest.title, xp=quest.xp_reward, coins=quest.coin_reward),
            reply_markup=get_main_menu(_)
        )
        
        # Check level up and achievements
        lvl_up, new_lvl = await check_level_up(session, db_user)
        if lvl_up:
            await message.answer(_("level_up", level=new_lvl))
        await check_and_unlock_achievements(session, db_user)
        await state.clear()
        return
        
    # We have a next step
    await state.update_data(current_step_id=next_step.id, current_step_num=step_num, total_steps=len(steps))
    await state.set_state(QuestStates.in_step)
    
    # Process based on type
    if next_step.step_type == "lesson":
        lesson = await get_lesson_by_id(session, next_step.reference_id)
        if not lesson:
            # Skip invalid step
            await save_progress(session, db_user.id, "quest_step", next_step.id, "completed")
            await process_next_step(message, state, db_user, session, _)
            return
            
        builder = InlineKeyboardBuilder()
        builder.add(InlineKeyboardButton(text="✅ " + _("btn_continue_quest"), callback_data="quest_step_next"))
        
        await message.answer(
            f"<b>{_('quest_step_title', step=step_num, total=len(steps))}</b>\n"
            f"<i>{_('quest_step_lesson', title=lesson.title)}</i>\n\n"
            f"{lesson.content}",
            reply_markup=builder.as_markup(),
            parse_mode="HTML"
        )
    elif next_step.step_type == "quiz":
        # Redirect to quiz or offer starting it
        builder = InlineKeyboardBuilder()
        builder.add(InlineKeyboardButton(text="📝 " + _("placement_test_start"), callback_data=f"quest_quiz_start_{next_step.reference_id}"))
        await message.answer(
            f"<b>{_('quest_step_title', step=step_num, total=len(steps))}</b>\n"
            f"<i>{_('quest_step_quiz', title='Quest Quiz')}</i>",
            reply_markup=builder.as_markup(),
            parse_mode="HTML"
        )
    else:
        # Unhandled step types, auto-complete
        await save_progress(session, db_user.id, "quest_step", next_step.id, "completed")
        await process_next_step(message, state, db_user, session, _)

@router.callback_query(QuestStates.in_step, F.data == "quest_step_next")
async def quest_step_next(callback: CallbackQuery, state: FSMContext, db_user, session: AsyncSession, _):
    data = await state.get_data()
    step_id = data.get("current_step_id")
    await save_progress(session, db_user.id, "quest_step", step_id, "completed")
    
    await callback.message.delete()
    await process_next_step(callback.message, state, db_user, session, _)
    await callback.answer()

@router.callback_query(QuestStates.in_step, F.data.startswith("quest_quiz_start_"))
async def quest_quiz_start(callback: CallbackQuery, state: FSMContext, session: AsyncSession, _):
    quiz_id = int(callback.data.split("_")[3])
    
    from database.models import Quiz
    from sqlalchemy import select
    q_stmt = select(Quiz).where(Quiz.id == quiz_id)
    quiz = (await session.execute(q_stmt)).scalar_one_or_none()
    if not quiz:
        await callback.answer("Quiz topilmadi.")
        return
        
    questions = await get_quiz_questions(session, quiz.id)
    if not questions:
        await callback.answer("Quiz savollari topilmadi.")
        return
        
    # We switch state to QuizStates but we keep the quest info in FSM data!
    await state.set_state(QuizStates.in_progress)
    await state.update_data(
        quiz_id=quiz.id,
        questions=[{"id": q.id, "text": q.question_text, "type": q.question_type} for q in questions],
        current_q_idx=0,
        score=0,
        is_quest_quiz=True  # flag to return to quest flow
    )
    
    await callback.message.delete()
    from handlers.user.lessons import send_quiz_question
    await send_quiz_question(callback.message, state, session)
    await callback.answer()
