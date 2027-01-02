from typing import Annotated
from decimal import Decimal

from fastapi import Depends, UploadFile

from app.common.exception.base import BadRequestError, NotFoundError
from app.modules.pantry.dto.DetectedIngredient import ScanResultResponse
from app.modules.pantry.dto.IngredientBulkCreateRequest import (
    IngredientBulkCreateRequest,
)
from app.modules.pantry.entity.Ingredient import Ingredient
from app.modules.pantry.enums.PantryError import PantryError
from app.modules.pantry.integration.VisionClientProvider import VisionClientDep
from app.modules.pantry.repository.IngredientRepository import IngredientRepositoryDep

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5MB
MAX_QUANTITY = Decimal("999999999.999")


def normalizeBatchText(value: str) -> str:
    return " ".join(value.split()).casefold()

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

        results: list[Ingredient] = []
        for item in request.ingredients:
            if item.mergeIntoId is not None:
                existing = await self.ingredientRepository.findByIdAndUserIdForUpdate(
                    ingredientId=item.mergeIntoId, userId=userId
                )
                if existing is None:
                    raise NotFoundError(PantryError.INGREDIENT_NOT_FOUND)
                if (
                    normalizeBatchText(existing.name) != normalizeBatchText(item.name)
                    or normalizeBatchText(existing.unit) != normalizeBatchText(item.unit)
                ):
                    raise BadRequestError(PantryError.INGREDIENT_BATCH_MISMATCH)
                newQuantity = existing.quantity + item.quantity
                if newQuantity > MAX_QUANTITY:
                    raise BadRequestError(PantryError.INGREDIENT_QUANTITY_OVERFLOW)
                existing.quantity = newQuantity
                # Khi gộp cùng nguyên liệu, giữ hạn gần nhất để cảnh báo không bị trễ.
                existing.expiryDate = min(existing.expiryDate, item.expiryDate)
                results.append(await self.ingredientRepository.update(existing))
                continue

            entity = Ingredient(
                userId=userId,
                name=item.name,
                quantity=item.quantity,
                unit=item.unit,
                expiryDate=item.expiryDate,
                category=item.category.value,
            )
            results.append(await self.ingredientRepository.save(entity))

        return results


ScanServiceDep = Annotated[ScanService, Depends(ScanService)]
