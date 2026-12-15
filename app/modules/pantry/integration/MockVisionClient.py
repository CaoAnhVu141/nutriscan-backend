from app.modules.pantry.dto.DetectedIngredient import DetectedIngredient
from app.modules.pantry.enums.IngredientCategory import IngredientCategory

MOCK_DETECTED = [
    ("Cà chua", IngredientCategory.VEGETABLE, 94),
    ("Trứng gà", IngredientCategory.EGG, 91),
    ("Hành lá", IngredientCategory.VEGETABLE, 87),
    ("Thịt heo", IngredientCategory.MEAT, 82),
    ("Cà rốt", IngredientCategory.VEGETABLE, 76),
]


class MockVisionClient:

    async def detectIngredients(
        self,
        imageBytes: bytes,
        contentType: str,
    ) -> list[DetectedIngredient]:
        return [
            DetectedIngredient(name=name, category=category, confidence=confidence)
            for name, category, confidence in MOCK_DETECTED
        ]
