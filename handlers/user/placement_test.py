from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from states.registration import Registration
from database.requests.user_repo import get_user_by_telegram_id
from keyboards.reply import get_main_menu
from utils.logger import logger

router = Router()

QUESTIONS = [
    {
        "text": "1. She <b>___</b> a teacher. She works at a local school.",
        "options": ["am", "is", "are", "be"],
        "correct": 1,
        "level": "A1"
    },
    {
        "text": "2. Yesterday, we <b>___</b> to the new museum in the city center.",
        "options": ["go", "went", "gone", "going"],
        "correct": 1,
        "level": "A2"
    },
    {
        "text": "3. If I <b>___</b> enough money, I would buy a trip to London.",
        "options": ["have", "has", "had", "will have"],
        "correct": 2,
        "level": "B1"
    },
    {
        "text": "4. By next year, they <b>___</b> building the new bridge.",
        "options": ["will finish", "will have finished", "finish", "finished"],
        "correct": 1,
        "level": "B2"
    },
    {
        "text": "5. I'd rather you <b>___</b> tell anyone about this conversation.",
        "options": ["don't", "didn't", "shouldn't", "not"],
        "correct": 1,
        "level": "C1"
    }
]


@router.callback_query(Registration.placement_test, F.data == "start_placement_test")
async def start_test(callback: CallbackQuery, state: FSMContext, _):
    await state.update_data(current_q=0, score=0)
    await callback.message.delete()
    await send_question(callback.message, 0)
    await callback.answer()


async def send_question(message, q_idx: int):
    q = QUESTIONS[q_idx]
    kb = InlineKeyboardBuilder()
    for opt_idx, opt in enumerate(q["options"]):
        kb.add(InlineKeyboardButton(text=opt, callback_data=f"place_ans_{opt_idx}"))
    kb.adjust(2)

    total = len(QUESTIONS)
    await message.answer(
        f"📝 <b>Savol {q_idx + 1}/{total}:</b>\n\n{q['text']}",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )


@router.callback_query(Registration.placement_test, F.data.startswith("place_ans_"))
async def process_answer(callback: CallbackQuery, state: FSMContext, session, _):
    # Answer callback immediately so Telegram doesn't show loading spinner
    await callback.answer()

    try:
        data = await state.get_data()
        q_idx = data.get("current_q", 0)
        score = data.get("score", 0)

        ans_idx = int(callback.data.split("_")[2])

        if ans_idx == QUESTIONS[q_idx]["correct"]:
            score += 1

        await state.update_data(score=score)

        # Delete current question message safely
        try:
            await callback.message.delete()
        except Exception:
            pass

        next_q = q_idx + 1
        if next_q < len(QUESTIONS):
            await state.update_data(current_q=next_q)
            await send_question(callback.message, next_q)
        else:
            # Test finished — determine level based on score
            level = "A1"
            if score == 2:
                level = "A2"
            elif score == 3:
                level = "B1"
            elif score == 4:
                level = "B2"
            elif score >= 5:
                level = "C1"

            full_name = data.get("full_name", callback.from_user.full_name)
            lang = data.get("interface_lang", "uz")

            # Upsert: update existing user or create new one
            existing = await get_user_by_telegram_id(session, callback.from_user.id)
            if existing:
                existing.level = level
                existing.interface_lang = lang
                existing.xp = max(existing.xp, score * 50)
                await session.commit()
            else:
                from datetime import datetime
                from database.models import User
                new_user = User(
                    telegram_id=callback.from_user.id,
                    full_name=full_name,
                    username=callback.from_user.username,
                    interface_lang=lang,
                    level=level,
                    xp=score * 50,
                    hearts=5,
                    last_hearts_update=datetime.utcnow()
                )
                session.add(new_user)
                await session.commit()

            await state.clear()

            # Build translate function with the correct language
            from middlewares.i18n_middleware import I18nMiddleware
            _i18n = I18nMiddleware()

            def lang_translate(key, **kwargs):
                lang_dict = _i18n.translations.get(lang, _i18n.translations.get("uz", {}))
                text = lang_dict.get(key, key)
                if kwargs:
                    try:
                        return text.format(**kwargs)
                    except (KeyError, IndexError):
                        return text
                return text

            level_names = {
                "A1": "A1 — Beginner (Boshlang'ich)",
                "A2": "A2 — Elementary",
                "B1": "B1 — Intermediate",
                "B2": "B2 — Upper Intermediate",
                "C1": "C1 — Advanced",
            }
            level_display = level_names.get(level, level)

            finish_texts = {
                "uz": (
                    f"🎉 <b>Test yakunlandi!</b>\n\n"
                    f"✅ To'g'ri javoblar: <b>{score}/{len(QUESTIONS)}</b>\n\n"
                    f"🎓 Sizning darajangiz: <b>{level_display}</b>\n\n"
                    f"Darslarni boshlashingiz mumkin! 🚀"
                ),
                "ru": (
                    f"🎉 <b>Тест завершён!</b>\n\n"
                    f"✅ Правильных ответов: <b>{score}/{len(QUESTIONS)}</b>\n\n"
                    f"🎓 Ваш уровень: <b>{level_display}</b>\n\n"
                    f"Можете начинать уроки! 🚀"
                ),
                "en": (
                    f"🎉 <b>Test completed!</b>\n\n"
                    f"✅ Correct answers: <b>{score}/{len(QUESTIONS)}</b>\n\n"
                    f"🎓 Your level: <b>{level_display}</b>\n\n"
                    f"You can start lessons now! 🚀"
                ),
            }
            finish_text = finish_texts.get(lang, finish_texts["uz"])

            await callback.message.answer(
                finish_text,
                parse_mode="HTML",
                reply_markup=get_main_menu(lang_translate)
            )

    except Exception as e:
        logger.error(f"Error in process_answer: {e}", exc_info=True)
        await callback.message.answer(
            "❌ Xatolik yuz berdi. /start bilan qayta boshlang."
        )
