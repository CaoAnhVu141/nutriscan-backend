from enum import StrEnum


class DietStyle(StrEnum):
    NORMAL = "normal"
    VEGETARIAN = "vegetarian"   # ăn chay, vẫn dùng trứng/sữa
    VEGAN = "vegan"             # thuần chay
    KETO = "keto"
