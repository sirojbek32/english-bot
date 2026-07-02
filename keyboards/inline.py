from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_language_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz"),
        InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
        InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")
    )
    builder.adjust(2, 1)
    return builder.as_markup()

def get_placement_start_keyboard(translate_func) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    _ = translate_func
    builder.add(
        InlineKeyboardButton(text=_("placement_test_start"), callback_data="start_placement_test")
    )
    return builder.as_markup()

def get_quiz_options_keyboard(options: list, correct_index: int = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for idx, opt in enumerate(options):
        # We can pass index or value. Let's pass the index of option in callback data
        builder.add(InlineKeyboardButton(text=opt, callback_data=f"quiz_ans_{idx}"))
    builder.adjust(1)
    return builder.as_markup()

def get_lessons_keyboard(lessons: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for lesson in lessons:
        builder.add(InlineKeyboardButton(text=lesson.title, callback_data=f"lesson_select_{lesson.id}"))
    builder.adjust(1)
    return builder.as_markup()

def get_lesson_action_keyboard(lesson_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="📖 O'qish (Read)", callback_data=f"lesson_read_{lesson_id}"),
        InlineKeyboardButton(text="📝 Testni Boshlash (Start Quiz)", callback_data=f"lesson_quiz_{lesson_id}")
    )
    builder.adjust(1)
    return builder.as_markup()

def get_profile_keyboard(translate_func) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    _ = translate_func
    builder.add(
        InlineKeyboardButton(text=_("btn_achievements"), callback_data="view_achievements")
    )
    return builder.as_markup()
