from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from database.requests.achievement_repo import get_all_achievements, get_user_achievements
from keyboards.reply import get_main_menu

router = Router()

async def get_achievements_text(session, user_id, _) -> str:
    all_ach = await get_all_achievements(session)
    user_ach = await get_user_achievements(session, user_id)
    user_ach_ids = {a.id for a in user_ach}
    
    if not all_ach:
        return _("achievements_empty")
        
    text = _("achievements_title")
    for ach in all_ach:
        status = "✅" if ach.id in user_ach_ids else "🔒"
        text += f"{status} *{ach.title}*\n_{ach.description}_\n\n"
    return text

@router.message(Command("achievements"))
async def cmd_achievements(message: Message, db_user, session, _):
    if not db_user:
        return
    text = await get_achievements_text(session, db_user.id, _)
    await message.answer(text, reply_markup=get_main_menu(_), parse_mode="Markdown")

@router.callback_query(F.data == "view_achievements")
async def callback_achievements(callback: CallbackQuery, db_user, session, _):
    if not db_user:
        await callback.answer()
        return
    text = await get_achievements_text(session, db_user.id, _)
    await callback.message.answer(text, reply_markup=get_main_menu(_), parse_mode="Markdown")
    await callback.answer()
