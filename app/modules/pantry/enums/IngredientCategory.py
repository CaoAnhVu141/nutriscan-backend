
from enum import Enum


class IngredientCategory(str, Enum):
    VEGETABLE = "vegetable"
    FRUIT = "fruit"
    MEAT = "meat"
    SEAFOOD = "seafood"
    DAIRY = "dairy"
    EGG = "egg"
    GRAIN = "grain"
    LEGUME = "legume"
    NUT = "nut"
    SPICE = "spice"
    BEVERAGE = "beverage"
    OTHER = "other"
