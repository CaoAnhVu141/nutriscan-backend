from enum import Enum


class RecipeSource(str, Enum):
    AI_GENERATED = "ai_generated"
    MANUAL = "manual"
