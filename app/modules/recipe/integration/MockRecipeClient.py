from decimal import Decimal
from typing import Annotated

from fastapi import Depends

from app.modules.recipe.dto.GeneratedRecipe import (
    GeneratedRecipe,
    GeneratedRecipeIngredient,
    GeneratedRecipeStep,
    StepIngredientUse,
)
from app.modules.recipe.enums.RecipeDifficulty import RecipeDifficulty
from app.modules.recipe.integration.RecipeGenerationInput import (
    RecipeGenerationInput,
)

MOCK_TEMPLATES: list[dict] = [
    {
        "title": "Cơm chiên thập cẩm",
        "description": "Món nhanh gọn, tận dụng được đồ còn trong tủ lạnh.",
        "cuisine": "vietnamese",
        "difficulty": RecipeDifficulty.EASY,
        "prepMinutes": 10,
        "cookMinutes": 15,
        "estimatedCost": Decimal("55000"),
        "requiredTools": ["chảo", "bếp"],
        "extraIngredients": [("Cơm nguội", Decimal("2"), "chén"), ("Trứng gà", Decimal("2"), "quả")],
        "steps": [
            ("Sơ chế và thái nhỏ toàn bộ nguyên liệu.", 8),
            ("Phi thơm hành, cho nguyên liệu chính vào xào chín.", 7),
            ("Cho cơm vào đảo đều, nêm nếm vừa ăn rồi tắt bếp.", 5),
        ],
        "completionCues": [
            "Nguyên liệu đã được rửa sạch và cắt đều.",
            "Hành dậy mùi, nguyên liệu được đảo đều trong chảo.",
            "Cơm tơi và nóng đều, không còn vón cục.",
        ],
    },
    {
        "title": "Canh rau củ thanh mát",
        "description": "Canh ngọt nước, cân bằng bữa ăn, ít dầu mỡ.",
        "cuisine": "vietnamese",
        "difficulty": RecipeDifficulty.EASY,
        "prepMinutes": 8,
        "cookMinutes": 20,
        "estimatedCost": Decimal("40000"),
        "requiredTools": ["nồi", "bếp"],
        "extraIngredients": [("Hành lá", Decimal("1"), "bó")],
        "steps": [
            ("Rửa sạch rau củ, cắt miếng vừa ăn.", 8),
            ("Đun sôi nước, cho nguyên liệu lâu chín vào trước.", 12),
            ("Nêm muối, hạt nêm, rắc hành lá rồi tắt bếp.", 3),
        ],
        "completionCues": [
            "Rau củ được rửa sạch và cắt thành miếng vừa ăn.",
            "Nước sôi đều và rau củ đã mềm theo ý muốn.",
            "Gia vị hoà đều trong nước canh.",
        ],
    },
    {
        "title": "Món xào tổng hợp",
        "description": "Đậm đà, hợp ăn với cơm trắng.",
        "cuisine": "vietnamese",
        "difficulty": RecipeDifficulty.MEDIUM,
        "prepMinutes": 15,
        "cookMinutes": 15,
        "estimatedCost": Decimal("70000"),
        "requiredTools": ["chảo", "bếp"],
        "extraIngredients": [("Tỏi", Decimal("3"), "tép"), ("Dầu ăn", Decimal("2"), "muỗng")],
        "steps": [
            ("Ướp nguyên liệu chính với gia vị khoảng 10 phút.", 10),
            ("Phi thơm tỏi, xào nguyên liệu chính trên lửa lớn.", 8),
            ("Cho phần rau vào đảo nhanh, nêm lại rồi dọn ra đĩa.", 7),
        ],
        "completionCues": [
            "Nguyên liệu đã được sơ chế, cắt thành miếng đều nhau.",
            "Tỏi dậy mùi và nguyên liệu được đảo đều.",
            "Rau vừa mềm, món được nêm nếm xong.",
        ],
    },
]


class MockRecipeClient:
    """
    Nguồn công thức giả lập, dùng khi chưa có OPENAI_API_KEY.
    Vẫn lấy nguyên liệu thật trong tủ của user để ghép vào công thức,
    nhờ vậy test được trọn luồng Rule Engine mà không tốn tiền API.
    """

    async def generateRecipes(
        self,
        generationInput: RecipeGenerationInput,
    ) -> list[GeneratedRecipe]:

        banned = {
            name.strip().lower()
            for name in generationInput.allergicIngredients
        }

        usableIngredients = [
            name
            for name in generationInput.availableIngredients
            if name.strip().lower() not in banned
        ]

        recipes: list[GeneratedRecipe] = []
        stock_by_name = {
            item.name.strip().casefold(): item
            for item in generationInput.pantryStock
        }

        for template in MOCK_TEMPLATES[: generationInput.recipeCount]:

            ingredients = [
                GeneratedRecipeIngredient(
                    name=name,
                    quantity=stock_by_name[name.strip().casefold()].quantity if name.strip().casefold() in stock_by_name else None,
                    unit=stock_by_name[name.strip().casefold()].unit if name.strip().casefold() in stock_by_name else None,
                )
                for name in usableIngredients[:4]
            ]

            ingredients.extend(
                GeneratedRecipeIngredient(name=name, quantity=quantity, unit=unit)
                for name, quantity, unit in template["extraIngredients"]
            )

            recipes.append(
                GeneratedRecipe(
                    title=template["title"],
                    description=template["description"],
                    cuisine=template["cuisine"],
                    difficulty=template["difficulty"],
                    servings=generationInput.servings,
                    prepMinutes=template["prepMinutes"],
                    cookMinutes=template["cookMinutes"],
                    estimatedCost=template["estimatedCost"],
                    requiredTools=template["requiredTools"],
                    ingredients=ingredients,
                    steps=[
                        GeneratedRecipeStep(
                            stepNumber=index,
                            instruction=instruction,
                            durationMinutes=duration,
                            ingredientUses=[
                                StepIngredientUse(name=item.name, quantity=item.quantity, unit=item.unit)
                                for item in ingredients if index == 1 and item.quantity is not None and item.unit
                            ],
                            completionCue=template["completionCues"][index - 1],
                        )
                        for index, (instruction, duration) in enumerate(
                            template["steps"], start=1
                        )
                    ],
                )
            )

        return recipes


MockRecipeClientDep = Annotated[MockRecipeClient, Depends(MockRecipeClient)]
