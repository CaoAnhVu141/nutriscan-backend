from enum import Enum


class IngredientFreshness(str, Enum):
    FRESH = "fresh"                  # còn hạn dài
    EXPIRING_SOON = "expiring_soon"  # sắp hết hạn (trong N ngày)
    EXPIRED = "expired"              # đã quá hạn
