from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from database.requests.user_repo import get_user_by_telegram_id, create_user
from states.registration import Registration
from keyboards.inline import get_language_keyboard, get_placement_start_keyboard
from keyboards.reply import get_main_menu

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db_user, _):
    await state.clear()
    if db_user:
        await message.answer(
            _("welcome_back", name=db_user.full_name),
            reply_markup=get_main_menu(_)
        )
    else:
        await state.set_state(Registration.choosing_language)
        await message.answer(
            "Tilni tanlang / Выберите язык / Choose language:",
            reply_markup=get_language_keyboard()
        )

@router.callback_query(Registration.choosing_language, F.data.startswith("lang_"))
async def process_language(callback: CallbackQuery, state: FSMContext, _):
    lang = callback.data.split("_")[1]
    await state.update_data(interface_lang=lang)
    
    welcome_text = {
        "uz": "Salom! English Quest botiga xush kelibsiz. Keling, ingliz tilini o'yin shaklida o'rganamiz! 🚀\n\nIsmingizni yuboring:",
        "ru": "Привет! Добро пожаловать в English Quest. Давай учить английский в игровой форме! 🚀\n\nПришли свое имя:",
        "en": "Hi! Welcome to English Quest. Let's learn English in a gamified way! 🚀\n\nPlease send your name:"
    }.get(lang, "Salom! Ismingizni yuboring:")

    await callback.message.delete()
    await state.set_state(Registration.entering_name)
    await callback.message.answer(welcome_text)
    await callback.answer()

@router.message(Registration.entering_name)
async def process_name(message: Message, state: FSMContext, _):
    name = message.text.strip()
    await state.update_data(full_name=name)
    
    state_data = await state.get_data()
    lang = state_data.get("interface_lang", "uz")
    
    intro_text = {
        "uz": "Keling, hozirgi ingliz tili darajangizni aniqlash uchun test topshiramiz. Bu keyingi darslarni to'g'ri tanlashga yordam beradi. \nTayyormisiz?",
        "ru": "Давай определим твой уровень английского! Мы подготовили короткий тест.\nГотов?",
        "en": "Let's check your current English level! We prepared a quick placement test.\nAre you ready?"
    }.get(lang, "Placement test?")
    
    start_btn_text = {
        "uz": "🚀 Testni boshlash",
        "ru": "🚀 Начать тест",
        "en": "🚀 Start Test"
    }.get(lang, "Start Test")
    
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from aiogram.types import InlineKeyboardButton
    
    kb = InlineKeyboardBuilder()
    kb.add(InlineKeyboardButton(text=start_btn_text, callback_data="start_placement_test"))
    
    await state.set_state(Registration.placement_test)
    await message.answer(intro_text, reply_markup=kb.as_markup())

