from typing import Protocol, runtime_checkable

from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe
from app.modules.recipe.integration.RecipeGenerationInput import (
    RecipeGenerationInput,
)


@runtime_checkable
class RecipeClient(Protocol):
    """
    Hợp đồng chung cho mọi nguồn sinh công thức.
    MockRecipeClient và OpenAiRecipeClient đều phải thoả interface này,
    nhờ vậy đổi nguồn chỉ cần đổi cấu hình, không sửa RecipeService.
    """

    async def generateRecipes(
        self,
        generationInput: RecipeGenerationInput,
    ) -> list[GeneratedRecipe]:
        ...
