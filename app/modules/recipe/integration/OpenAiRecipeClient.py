import logging
from typing import Annotated

from fastapi import Depends
from openai import AsyncOpenAI, OpenAIError
from pydantic import ValidationError

from app.common.config import settings
from app.common.exception.base import BadRequestError
from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe
from app.modules.recipe.enums.RecipeError import RecipeError
from app.modules.recipe.integration.RecipeGenerationInput import (
    RecipeGenerationInput,
)
from app.modules.recipe.integration.RecipePromptBuilder import RecipePromptBuilder

logger = logging.getLogger(__name__)

# Thấp để GPT bám sát ràng buộc nguyên liệu, không "sáng tác" thêm món lạ
TEMPERATURE = 0.7


class OpenAiRecipeClient:

    def __init__(self) -> None:
        self.client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            timeout=settings.OPENAI_TIMEOUT_SECONDS,
        )

    async def generateRecipes(
        self,
        generationInput: RecipeGenerationInput,
    ) -> list[GeneratedRecipe]:

        messages = RecipePromptBuilder.buildMessages(generationInput)

        try:
            completion = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                temperature=TEMPERATURE,
                response_format={"type": "json_object"},
            )
        except OpenAIError as error:
            # Hết quota, sai key, timeout... đều về đây
            logger.error("Gọi OpenAI thất bại: %s", error)
            raise BadRequestError(RecipeError.LLM_UNAVAILABLE) from error

        rawText = completion.choices[0].message.content or ""

        try:
            items = RecipePromptBuilder.parseResponseText(rawText)
        except ValueError as error:
            logger.error("GPT trả về JSON hỏng: %s", rawText[:500])
            raise BadRequestError(RecipeError.LLM_BAD_RESPONSE) from error

        recipes: list[GeneratedRecipe] = []

        for item in items:
            try:
                recipes.append(GeneratedRecipe.model_validate(item))
            except ValidationError as error:
                # Bỏ qua món lệch schema, giữ những món còn lại.
                # Loại cả mẻ chỉ vì 1 món hỏng thì phí tiền gọi API.
                logger.warning("Bỏ qua 1 công thức lệch schema: %s", error)

        if not recipes:
            raise BadRequestError(RecipeError.LLM_BAD_RESPONSE)

        return recipes


OpenAiRecipeClientDep = Annotated[
    OpenAiRecipeClient,
    Depends(OpenAiRecipeClient),
]
