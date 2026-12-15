from typing import Protocol, runtime_checkable

from app.modules.pantry.dto.DetectedIngredient import DetectedIngredient


@runtime_checkable
class VisionClient(Protocol):

    async def detectIngredients(
        self,
        imageBytes: bytes,
        contentType: str,
    ) -> list[DetectedIngredient]:
        ...
