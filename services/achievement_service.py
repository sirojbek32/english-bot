from sqlalchemy.ext.asyncio import AsyncSession
from database.models import User
from database.requests.achievement_repo import get_all_achievements, unlock_achievement
from utils.logger import logger

async def check_and_unlock_achievements(session: AsyncSession, user: User) -> list:
    """
    Checks all achievements conditions and unlocks them if satisfied.
    Returns list of newly unlocked Achievement objects.
    """
    unlocked_list = []
    try:
        achievements = await get_all_achievements(session)
        for ach in achievements:
            satisfied = False
            cond = ach.condition_type
            val = ach.condition_value
            
            if cond == "streak":
                if user.streak_count >= val:
                    satisfied = True
            elif cond == "xp":
                if user.xp >= val:
                    satisfied = True
            elif cond == "coins":
                if user.coins >= val:
                    satisfied = True
                    
            if satisfied:
                unlocked = await unlock_achievement(session, user.id, ach.id)
                if unlocked:
                    unlocked_list.append(ach)
    except Exception as e:
        logger.error(f"Error checking achievements: {e}")
        
    return unlocked_list
