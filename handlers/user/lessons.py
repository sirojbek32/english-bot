from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from database.requests.lesson_repo import get_lessons_by_level, get_lesson_by_id
from database.requests.quiz_repo import get_quiz_by_lesson_id, get_quiz_questions, get_question_answers
from database.requests.user_repo import add_xp_and_coins, deduct_heart
from keyboards.inline import get_lessons_keyboard, get_lesson_action_keyboard, get_quiz_options_keyboard
from keyboards.reply import get_main_menu
from states.registration import QuizStates
from services.xp_service import check_level_up
from services.achievement_service import check_and_unlock_achievements
import datetime

router = Router()

@router.message(F.text.in_({"📚 Darslar", "📚 Уроки", "📚 Lessons"}))
async def show_lessons(message: Message, db_user, session, _):
    if not db_user:
        await message.answer("Siz ro'yxatdan o'tmagansiz. /start bilan boshlang.")
        return
        
    level = db_user.level or "A1"
    lessons = await get_lessons_by_level(session, level)
    
    if not lessons:
        await message.answer(_("no_lessons"))
        return
        
    kb = get_lessons_keyboard(lessons)
    await message.answer(_("main_menu_title"), reply_markup=kb)

@router.callback_query(F.data.startswith("lesson_select_"))
async def select_lesson(callback: CallbackQuery, session, _):
    lesson_id = int(callback.data.split("_")[2])
    lesson = await get_lesson_by_id(session, lesson_id)
    if not lesson:
        await callback.answer("Dars topilmadi.", show_alert=True)
        return
        
    kb = get_lesson_action_keyboard(lesson_id)
    await callback.message.answer(
        _("lesson_title", title=lesson.title) + f"\n\n{lesson.content}",
        reply_markup=kb,
        parse_mode="HTML"
    )
    await callback.message.delete()
    await callback.answer()

@router.callback_query(F.data.startswith("lesson_quiz_"))
async def start_lesson_quiz(callback: CallbackQuery, state: FSMContext, session, db_user, _):
    lesson_id = int(callback.data.split("_")[2])
    quiz = await get_quiz_by_lesson_id(session, lesson_id)
    if not quiz:
        await callback.answer("Bu dars uchun test mavjud emas.", show_alert=True)
        return
        
    questions = await get_quiz_questions(session, quiz.id)
    if not questions:
        await callback.answer("Test savollari topilmadi.", show_alert=True)
        return
        
    await state.set_state(QuizStates.in_progress)
    await state.update_data(
        quiz_id=quiz.id,
        questions=[{"id": q.id, "text": q.question_text, "type": q.question_type} for q in questions],
        current_q_idx=0,
        score=0,
        lesson_xp=lesson_id
    )
    
    await callback.message.delete()
    await send_quiz_question(callback.message, state, session)
    await callback.answer()

async def send_quiz_question(message, state: FSMContext, session):
    data = await state.get_data()
    q_idx = data["current_q_idx"]
    questions = data["questions"]
    q_data = questions[q_idx]
    
    answers = await get_question_answers(session, q_data["id"])
    options = [a.answer_text for a in answers]
    correct_idx = next((i for i, a in enumerate(answers) if a.is_correct), 0)
    
    await state.update_data(correct_answer_idx=correct_idx)
    
    kb = get_quiz_options_keyboard(options)
    await message.answer(
        f"📝 <b>Savol {q_idx + 1}/{len(questions)}:</b>\n\n{q_data['text']}",
        reply_markup=kb,
        parse_mode="HTML"
    )

@router.callback_query(QuizStates.in_progress, F.data.startswith("quiz_ans_"))
async def handle_quiz_answer(callback: CallbackQuery, state: FSMContext, session, db_user, _):
    data = await state.get_data()
    correct_idx = data["correct_answer_idx"]
    ans_idx = int(callback.data.split("_")[2])
    q_idx = data["current_q_idx"]
    questions = data["questions"]
    
    await callback.message.delete()
    
    if ans_idx == correct_idx:
        # Correct answer
        await callback.message.answer(_("quiz_correct", xp=10, coins=2))
        await add_xp_and_coins(session, db_user.telegram_id, 10, 2)
        # Check achievements and levels
        lvl_up, new_lvl = await check_level_up(session, db_user)
        if lvl_up:
            await callback.message.answer(_("level_up", level=new_lvl))
        await check_and_unlock_achievements(session, db_user)
    else:
        # Incorrect answer, deduct a heart
        hearts_left = await deduct_heart(session, db_user.telegram_id)
        if hearts_left <= 0:
            await callback.message.answer(_("no_hearts"), reply_markup=get_main_menu(_))
            await state.clear()
            await callback.answer()
            return
        await callback.message.answer(_("quiz_incorrect", hearts=hearts_left))

    next_idx = q_idx + 1
    if next_idx < len(questions):
        await state.update_data(current_q_idx=next_idx)
        await send_quiz_question(callback.message, state, session)
    else:
        is_quest_quiz = data.get("is_quest_quiz", False)
        if is_quest_quiz:
            step_id = data.get("current_step_id")
            from database.requests.quest_repo import save_progress
            await save_progress(session, db_user.id, "quest_step", step_id, "completed")
            await callback.message.answer("Quest testi yakunlandi! 🎉")
            from handlers.user.quests import process_next_step
            await process_next_step(callback.message, state, db_user, session, _)
        else:
            await callback.message.answer("Dars testi muvaffaqiyatli yakunlandi! 🎉", reply_markup=get_main_menu(_))
            await state.clear()
    await callback.answer()
