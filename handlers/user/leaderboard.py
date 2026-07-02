from aiogram import Router, F
from aiogram.types import Message
from database.requests.user_repo import get_leaderboard
from keyboards.reply import get_main_menu

router = Router()

@router.message(F.text.in_({"📊 Reyting", "📊 Рейтинг", "📊 Leaderboard"}))
async def show_leaderboard(message: Message, session, _):
    users = await get_leaderboard(session, limit=10)
    if not users:
        await message.answer(_("leaderboard_empty"), reply_markup=get_main_menu(_))
        return
        
    text = _("leaderboard_title")
    for idx, user in enumerate(users, 1):
        name = user.full_name
        if user.is_premium:
            name += " 👑"
        text += _("leaderboard_user", rank=idx, name=name, xp=user.xp)
        
    await message.answer(text, reply_markup=get_main_menu(_))
