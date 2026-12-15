from typing import Annotated

from fastapi import Depends, UploadFile

from app.common.exception.base import BadRequestError
from app.modules.pantry.dto.DetectedIngredient import ScanResultResponse
from app.modules.pantry.dto.IngredientBulkCreateRequest import (
    IngredientBulkCreateRequest,
)
from app.modules.pantry.entity.Ingredient import Ingredient
from app.modules.pantry.enums.PantryError import PantryError
from app.modules.pantry.integration.VisionClientProvider import VisionClientDep
from app.modules.pantry.repository.IngredientRepository import IngredientRepositoryDep

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5MB


class ScanService:

    def __init__(
        self,
        visionClient: VisionClientDep,
        ingredientRepository: IngredientRepositoryDep,
    ) -> None:
        self.visionClient = visionClient
        self.ingredientRepository = ingredientRepository

    async def scanImage(self, image: UploadFile) -> ScanResultResponse:

        contentType = image.content_type or ""
        if not contentType.startswith("image/"):
            raise BadRequestError(PantryError.IMAGE_REQUIRED)

        imageBytes = await image.read()

        if not imageBytes:
            raise BadRequestError(PantryError.IMAGE_REQUIRED)

        if len(imageBytes) > MAX_IMAGE_BYTES:
            raise BadRequestError(PantryError.IMAGE_TOO_LARGE)

        detected = await self.visionClient.detectIngredients(
            imageBytes=imageBytes, contentType=contentType
        )

        # Chắc chắn nhất lên đầu để user tick nhanh
        detected.sort(key=lambda item: item.confidence, reverse=True)

        return ScanResultResponse(
            detectedIngredients=detected,
            totalDetected=len(detected),
        )

    async def createIngredientsBulk(
        self,
        userId: int,
        request: IngredientBulkCreateRequest,
    ) -> list[Ingredient]:

        entities = [
            Ingredient(
                userId=userId,
                name=item.name,
                quantity=item.quantity,
                unit=item.unit,
                expiryDate=item.expiryDate,
                category=item.category.value,
            )
            for item in request.ingredients
        ]

        for entity in entities:
            await self.ingredientRepository.save(entity)

        return entities


ScanServiceDep = Annotated[ScanService, Depends(ScanService)]
