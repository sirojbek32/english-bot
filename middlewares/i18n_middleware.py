import os
import json
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from utils.logger import logger

# Absolute path to locales directory (relative to this file)
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class I18nMiddleware(BaseMiddleware):
    def __init__(self, locales_dir: str = None):
        super().__init__()
        self.locales_dir = locales_dir or os.path.join(_BASE_DIR, "locales")
        self.translations: Dict[str, Dict[str, str]] = {}
        self.load_translations()

    def load_translations(self):
        if not os.path.exists(self.locales_dir):
            os.makedirs(self.locales_dir, exist_ok=True)
            
        for lang in ["uz", "ru", "en"]:
            file_path = os.path.join(self.locales_dir, f"{lang}.json")
            if os.path.exists(file_path):
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        self.translations[lang] = json.load(f)
                    logger.info(f"Loaded {lang} translations ({len(self.translations[lang])} keys)")
                except Exception as e:
                    logger.error(f"Error loading translation for {lang}: {e}")
                    self.translations[lang] = {}
            else:
                logger.warning(f"Translation file not found: {file_path}")
                self.translations[lang] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Get language from cached user or default to UZ
        db_user = data.get("db_user")
        lang = "uz"
        if db_user and hasattr(db_user, "interface_lang") and db_user.interface_lang:
            lang = db_user.interface_lang
            
        # Also check state data if user is registering and hasn't saved to DB yet
        state = data.get("state")
        if state:
            try:
                state_data = await state.get_data()
                if "interface_lang" in state_data:
                    lang = state_data["interface_lang"]
            except Exception:
                pass

        def translate(key: str, **kwargs) -> str:
            lang_dict = self.translations.get(lang, self.translations.get("uz", {}))
            text = lang_dict.get(key, key)
            if kwargs:
                try:
                    return text.format(**kwargs)
                except (KeyError, IndexError):
                    return text
            return text

        data["_"] = translate
        data["interface_lang"] = lang
        return await handler(event, data)
