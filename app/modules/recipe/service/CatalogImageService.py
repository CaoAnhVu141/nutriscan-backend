import asyncio
import logging
import time
from collections.abc import Sequence

from app.common.config import settings
from app.modules.recipe.dto.RecipeCatalogResponse import RecipeCatalogItem
from app.modules.recipe.service.RecipeImageService import (
    RecipeImageService,
    isCloudinaryConfigured,
)

logger = logging.getLogger(__name__)

CATALOG_IMAGE_FOLDER = "nutriscan/catalog"
RETRY_COOLDOWN_SECONDS = 300.0

_catalogImageUrls: dict[str, str] = {}
_warmupTask: asyncio.Task[None] | None = None
_lastAttemptAt: float = 0.0


def applyCatalogImages(items: Sequence[RecipeCatalogItem]) -> list[RecipeCatalogItem]:
    return [
        item.model_copy(update={"imageUrl": _catalogImageUrls.get(item.id)})
        if item.id in _catalogImageUrls
        else item
        for item in items
    ]


def ensureCatalogImagesWarmup(items: Sequence[RecipeCatalogItem]) -> None:
    global _warmupTask, _lastAttemptAt
    if not isCloudinaryConfigured():
        return
    if all(item.id in _catalogImageUrls for item in items):
        return
    if _warmupTask is not None and not _warmupTask.done():
        return
    now = time.monotonic()
    if _lastAttemptAt > 0 and (now - _lastAttemptAt) < RETRY_COOLDOWN_SECONDS:
        return
    _lastAttemptAt = now
    snapshot = tuple(items)
    _warmupTask = asyncio.create_task(_warmupCatalogImages(snapshot))


async def _warmupCatalogImages(items: Sequence[RecipeCatalogItem]) -> None:
    imageService = RecipeImageService()
    for item in items:
        if item.id in _catalogImageUrls:
            continue
        try:
            existingUrl = await imageService.findExistingUrl(CATALOG_IMAGE_FOLDER, item.id)
        except Exception as error:
            logger.warning(
                "Không kiểm tra được ảnh catalog %s trên Cloudinary: %s: %s",
                item.id,
                type(error).__name__,
                error,
            )
            continue
        if existingUrl:
            _catalogImageUrls[item.id] = existingUrl
            continue
        if not settings.OPENAI_API_KEY:
            logger.info("Catalog %s chưa có ảnh trên Cloudinary và thiếu OPENAI_API_KEY.", item.id)
            continue
        generatedUrl = await imageService.generate(
            title=item.name,
            description=item.description,
            ingredients=item.ingredients,
            folder=CATALOG_IMAGE_FOLDER,
            publicId=item.id,
            overwrite=False,
        )
        if generatedUrl:
            _catalogImageUrls[item.id] = generatedUrl
    readyCount = sum(1 for item in items if item.id in _catalogImageUrls)
    logger.info("Catalog images ready: %s/%s", readyCount, len(items))


def resetCatalogImageCache() -> None:
    global _warmupTask, _lastAttemptAt
    _catalogImageUrls.clear()
    _warmupTask = None
    _lastAttemptAt = 0.0
