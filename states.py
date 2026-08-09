from aiogram.fsm.state import State, StatesGroup

class UserState(StatesGroup):
    """User states during the onboarding process"""
    ONBOARDING = State()  # Collecting information about the user
    ACTIVE = State()      # User has completed onboarding and can chat
