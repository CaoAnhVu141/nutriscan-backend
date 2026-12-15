from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.common.config import settings
from app.modules.recipe.integration.MockRecipeClient import MockRecipeClient
from app.modules.recipe.integration.OpenAiRecipeClient import OpenAiRecipeClient
from app.modules.recipe.integration.RecipeClient import RecipeClient


@lru_cache(maxsize=1)
def getRecipeClient() -> RecipeClient:

    if settings.OPENAI_API_KEY.strip():
        return OpenAiRecipeClient()

    return MockRecipeClient()


RecipeClientDep = Annotated[RecipeClient, Depends(getRecipeClient)]
