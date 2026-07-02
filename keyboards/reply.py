from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def get_main_menu(translate_func) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    _ = translate_func
    
    builder.row(
        KeyboardButton(text=_("btn_lessons")),
        KeyboardButton(text=_("btn_quests"))
    )
    builder.row(
        KeyboardButton(text=_("btn_profile")),
        KeyboardButton(text=_("btn_leaderboard"))
    )
    builder.row(
        KeyboardButton(text=_("btn_settings"))
    )
    
    return builder.as_markup(resize_keyboard=True)
