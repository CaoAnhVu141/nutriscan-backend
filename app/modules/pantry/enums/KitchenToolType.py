
from enum import Enum


class KitchenToolType(str, Enum):

    COOKING = "cooking"
    PREPARATION = "preparation"
    STORAGE = "storage"
    MEASURING = "measuring"
    ELECTRICAL = "electrical"
    OTHER = "other"
