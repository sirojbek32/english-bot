from aiogram.fsm.state import State, StatesGroup

class Registration(StatesGroup):
    choosing_language = State()
    entering_name = State()
    placement_test = State()

class QuizStates(StatesGroup):
    in_progress = State()
    waiting_answer = State()

class QuestStates(StatesGroup):
    active_quest = State()
    in_step = State()
