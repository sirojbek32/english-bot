from typing import Tuple
from database.models import User
from database.requests.user_repo import update_user_level

LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]
XP_THRESHOLDS = {
    "A1": 0,
    "A2": 200,
    "B1": 500,
    "B2": 1000,
    "C1": 2000,
    "C2": 4000
}

def get_level_by_xp(xp: int) -> str:
    current_level = "A1"
    for lvl in LEVELS:
        if xp >= XP_THRESHOLDS[lvl]:
            current_level = lvl
    return current_level

async def check_level_up(session, user: User) -> Tuple[bool, str]:
    """
    Checks if user's XP qualifies them for a higher level.
    Returns (levelled_up: bool, new_level: str)
    """
    if not user.level:
        user.level = "A1"
        
    expected_level = get_level_by_xp(user.xp)
    if expected_level != user.level:
        # Check if they went UP
        try:
            old_idx = LEVELS.index(user.level)
            new_idx = LEVELS.index(expected_level)
            if new_idx > old_idx:
                user.level = expected_level
                await update_user_level(session, user.telegram_id, expected_level)
                return True, expected_level
        except ValueError:
            # If current level is invalid, just set the expected one
            user.level = expected_level
            await update_user_level(session, user.telegram_id, expected_level)
            return True, expected_level
            
    return False, user.level
