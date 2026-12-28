"""Các luật hồ sơ áp dụng sau khi AI tạo công thức.

Tên nguyên liệu do AI trả về là văn bản tự do. Chỉ kết luận với những tên
nhận diện được; prompt vẫn phải yêu cầu liệt kê đầy đủ cả gia vị và nước dùng.
"""

import re
import unicodedata

from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe
from app.modules.user.enums.DietStyle import DietStyle


def normalize_food(value: str) -> str:
    return " ".join(re.sub(r"[^\w]+", " ", value.casefold()).split())


def contains_phrase(text: str, phrase: str) -> bool:
    return f" {normalize_food(phrase)} " in f" {normalize_food(text)} "


MEAT_AND_SEAFOOD = (
    "thịt", "bò", "heo", "lợn", "gà", "vịt", "ngan", "cừu", "dê",
    "xúc xích", "lạp xưởng", "giăm bông", "thịt nguội", "chả lụa", "pate gan",
    "mỡ lợn", "mỡ heo", "nước hầm xương", "nước dùng xương",
    "cá", "tôm", "cua", "ghẹ", "mực", "bạch tuộc", "sò", "nghêu",
    "hàu", "ốc", "hải sản", "nước mắm", "mắm tôm", "dầu hào",
    "fish sauce", "oyster sauce", "fish", "shrimp", "prawn", "crab",
    "squid", "salmon", "tuna", "anchovy", "beef", "pork", "chicken",
    "duck", "sausage", "bacon", "ham", "gelatin", "gelatine",
)

VEGAN_ONLY_EXCLUSIONS = (
    "trứng", "sữa", "phô mai", "pho mát", "bơ", "kem", "mật ong",
    "mayonnaise", "egg", "milk", "cheese", "butter", "cream", "honey",
    "whey", "ghee", "yogurt", "yoghurt",
)

PLANT_MARKERS = ("chay", "thuần chay", "vegan", "thực vật", "plant based")
PLANT_DAIRY = (
    "sữa dừa", "sữa hạt", "sữa đậu", "sữa yến mạch", "coconut milk",
    "oat milk", "soy milk", "almond milk",
)
PLANT_BUTTER = ("quả bơ", "trái bơ", "bơ đậu phộng", "bơ lạc", "avocado", "peanut butter")
PLANT_CREAM = ("kem dừa", "coconut cream")
PLANT_STOCK = ("nước dùng rau củ", "nước dùng nấm", "hạt nêm rau củ", "hạt nêm nấm")


def violates_diet(recipe: GeneratedRecipe, diet: DietStyle | None) -> bool:
    if diet not in (DietStyle.VEGETARIAN, DietStyle.VEGAN):
        return False

    texts = [text for item in recipe.ingredients for text in (item.name, item.note) if text]
    texts.extend(step.instruction for step in recipe.steps)
    for name in texts:
        if any(contains_phrase(name, marker) for marker in PLANT_MARKERS):
            continue
        if any(contains_phrase(name, term) for term in ("nước dùng", "hạt nêm")) and not any(
            contains_phrase(name, plant) for plant in PLANT_STOCK
        ):
            return True
        if any(
            contains_phrase(name, term)
            and not (
                diet == DietStyle.VEGETARIAN
                and ((term == "gà" and contains_phrase(name, "trứng gà"))
                     or (term == "vịt" and contains_phrase(name, "trứng vịt"))
                     or (term == "bò" and contains_phrase(name, "sữa bò")))
            )
            for term in MEAT_AND_SEAFOOD
        ):
            return True
        if diet != DietStyle.VEGAN:
            continue
        for term in VEGAN_ONLY_EXCLUSIONS:
            if not contains_phrase(name, term):
                continue
            if term in ("sữa", "milk") and any(contains_phrase(name, plant) for plant in PLANT_DAIRY):
                continue
            if term in ("bơ", "butter") and any(contains_phrase(name, plant) for plant in PLANT_BUTTER):
                continue
            if term in ("kem", "cream") and any(contains_phrase(name, plant) for plant in PLANT_CREAM):
                continue
            return True
    return False


ALLERGEN_ALIASES = {
    "đậu phộng": ("đậu phộng", "lạc", "peanut", "groundnut"),
    "lạc": ("đậu phộng", "lạc", "peanut", "groundnut"),
    "peanut": ("đậu phộng", "lạc", "peanut", "groundnut"),
    "tôm": ("tôm", "shrimp", "prawn", "mắm tôm"),
    "shrimp": ("tôm", "shrimp", "prawn", "mắm tôm"),
    "cá": ("cá", "fish", "salmon", "tuna", "anchovy", "nước mắm", "fish sauce"),
    "fish": ("cá", "fish", "salmon", "tuna", "anchovy", "nước mắm", "fish sauce"),
    "hải sản": ("cá", "fish", "tôm", "shrimp", "prawn", "cua", "ghẹ", "mực", "sò", "nghêu", "hàu", "ốc", "nước mắm", "dầu hào", "seafood"),
    "seafood": ("cá", "fish", "tôm", "shrimp", "prawn", "cua", "ghẹ", "mực", "sò", "nghêu", "hàu", "ốc", "nước mắm", "dầu hào", "seafood"),
    "trứng": ("trứng", "egg", "mayonnaise"),
    "egg": ("trứng", "egg", "mayonnaise"),
    "sữa": ("sữa", "milk", "phô mai", "pho mát", "cheese", "yogurt", "yoghurt", "whey"),
    "milk": ("sữa", "milk", "phô mai", "pho mát", "cheese", "yogurt", "yoghurt", "whey"),
    "đậu nành": ("đậu nành", "đậu tương", "đậu phụ", "tofu", "soy", "nước tương", "xì dầu"),
    "đậu tương": ("đậu nành", "đậu tương", "đậu phụ", "tofu", "soy", "nước tương", "xì dầu"),
    "soy": ("đậu nành", "đậu tương", "đậu phụ", "tofu", "soy", "nước tương", "xì dầu"),
}


def matches_allergen(ingredient: str, allergen: str) -> bool:
    target = normalize_food(allergen)
    name = normalize_food(ingredient)
    if not target or not name:
        return False
    if target in ("sữa", "milk") and any(
        name == normalize_food(plant) or name.startswith(normalize_food(plant) + " ")
        for plant in PLANT_DAIRY
    ) and not any(contains_phrase(name, dairy) for dairy in ("sữa bò", "sữa đặc", "kem sữa", "bơ sữa", "phô mai", "pho mát", "cheese", "whey", "yogurt")):
        return False
    aliases = ALLERGEN_ALIASES.get(target)
    if aliases is not None:
        return any(contains_phrase(name, alias) for alias in aliases)
    if contains_phrase(name, target) or contains_phrase(target, name):
        return True
    # Cho phép hồ sơ nhập không dấu với tên dài; không gộp "cá" với "cà".
    if len(target) >= 5:
        def fold(value: str) -> str:
            decomposed = unicodedata.normalize("NFD", value)
            return "".join(char for char in decomposed if unicodedata.category(char) != "Mn").replace("đ", "d")
        return contains_phrase(fold(name), fold(target))
    return False


CUISINE_ALIASES = {
    "vietnamese": ("việt nam", "việt", "vietnamese", "vietnam"),
    "japanese": ("nhật bản", "nhật", "japanese", "japan"),
    "korean": ("hàn quốc", "hàn", "korean", "korea"),
    "chinese": ("trung hoa", "trung quốc", "chinese", "china"),
    "thai": ("thái lan", "thái", "thai", "thailand"),
    "indian": ("ấn độ", "indian", "india"),
    "italian": ("ý", "italian", "italy"),
    "french": ("pháp", "french", "france"),
    "mexican": ("mexico", "mexican"),
    "mediterranean": ("địa trung hải", "mediterranean"),
    "western": ("âu mỹ", "âu - mỹ", "western", "american"),
    "vegetarian": ("chay", "vegetarian", "vegan"),
}


def cuisine_key(value: str | None) -> str:
    if not value:
        return ""
    normalized = normalize_food(value)
    for key, aliases in CUISINE_ALIASES.items():
        if normalized == key or any(normalized == normalize_food(alias) for alias in aliases):
            return key
    return normalized


def matches_favorite_cuisine(recipe: GeneratedRecipe, favorites: list[str]) -> bool:
    cuisine = cuisine_key(recipe.cuisine)
    return bool(cuisine) and any(cuisine == cuisine_key(favorite) for favorite in favorites)
