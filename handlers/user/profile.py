from aiogram import Router, F
from aiogram.types import Message
from keyboards.reply import get_main_menu
from database.requests.user_repo import restore_hearts_if_needed

router = Router()

@router.message(F.text.in_({"👤 Profil", "👤 Профиль", "👤 Profile"}))
async def show_profile(message: Message, db_user, session, _):
    if not db_user:
        await message.answer("Siz ro'yxatdan o'tmagansiz. /start bilan boshlang.")
        return
        
    await restore_hearts_if_needed(session, db_user)
    
    text = _(
        "profile_text",
        name=db_user.full_name,
        level=db_user.level or "A1",
        xp=db_user.xp,
        coins=db_user.coins,
        streak=db_user.streak_count,
        hearts=db_user.hearts
    )
    
    from keyboards.inline import get_profile_keyboard
    await message.answer(text, reply_markup=get_profile_keyboard(_))
