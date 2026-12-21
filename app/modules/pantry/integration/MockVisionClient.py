from app.modules.pantry.dto.DetectedIngredient import DetectedIngredient
from app.modules.pantry.enums.IngredientCategory import IngredientCategory

MOCK_DETECTED = [
    ("Cà chua", IngredientCategory.VEGETABLE, 94, 3, "quả"),
    ("Trứng gà", IngredientCategory.EGG, 91, 4, "quả"),
    ("Hành lá", IngredientCategory.VEGETABLE, 87, None, None),
    ("Thịt heo", IngredientCategory.MEAT, 82, None, None),
    ("Cà rốt", IngredientCategory.VEGETABLE, 76, 2, "củ"),
]


class MockVisionClient:

    async def detectIngredients(
        self,
        imageBytes: bytes,
        contentType: str,
    ) -> list[DetectedIngredient]:
        return [
            DetectedIngredient(
                name=name, category=category, confidence=confidence,
                quantity=quantity, unit=unit,
            )
            for name, category, confidence, quantity, unit in MOCK_DETECTED
        ]
