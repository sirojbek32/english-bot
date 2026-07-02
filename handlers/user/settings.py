from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from keyboards.inline import get_language_keyboard
from database.requests.user_repo import update_user_lang
from keyboards.reply import get_main_menu
from middlewares.i18n_middleware import I18nMiddleware

router = Router()

# We keep a reference to the i18n instance to reload translations after language change
_i18n = I18nMiddleware()

@router.message(F.text.in_({"⚙️ Sozlamalar", "⚙️ Настройки", "⚙️ Settings"}))
async def show_settings(message: Message, _):
    await message.answer(
        _("choose_language"),
        reply_markup=get_language_keyboard()
    )

@router.callback_query(F.data.startswith("lang_"), F.data.in_({"lang_uz", "lang_ru", "lang_en"}))
async def change_language(callback: CallbackQuery, session, _):
    lang = callback.data.split("_")[1]
    await update_user_lang(session, callback.from_user.id, lang)
    
    await callback.message.delete()
    
    # Build translate function with new language immediately
    def new_translate(key, **kwargs):
        lang_dict = _i18n.translations.get(lang, _i18n.translations.get("uz", {}))
        text = lang_dict.get(key, key)
        if kwargs:
            try:
                return text.format(**kwargs)
            except (KeyError, IndexError):
                return text
        return text

    await callback.message.answer(
        new_translate("lang_changed"),
        reply_markup=get_main_menu(new_translate)
    )
    await callback.answer()

