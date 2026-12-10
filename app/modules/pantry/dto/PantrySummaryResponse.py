from pydantic import BaseModel

from app.modules.pantry.enums.IngredientCategory import IngredientCategory


class PantrySummaryResponse(BaseModel):

    totalIngredients: int
    expiredCount: int
    expiringSoonCount: int
    freshCount: int
    expiringInDays: int
    countByCategory: dict[IngredientCategory, int]
    totalKitchenTools: int
    pendingShoppingItems: int
