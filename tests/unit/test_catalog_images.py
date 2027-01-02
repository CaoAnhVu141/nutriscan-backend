import asyncio
from unittest.mock import AsyncMock, patch

from app.modules.recipe.dto.RecipeCatalogResponse import RecipeCatalogItem
from app.modules.recipe.service import CatalogImageService as catalog_mod


def _item(item_id: str, name: str) -> RecipeCatalogItem:
    return RecipeCatalogItem(
        id=item_id,
        name=name,
        description="Mô tả",
        minutes=15,
        servings=2,
        category=["quick"],
        ingredients=["Trứng"],
        steps=["Nấu"],
        tone="peach",
    )


def test_warmup_reuses_existing_cloudinary_url_without_generating():
    catalog_mod.resetCatalogImageCache()
    items = [_item("trung-ca-chua", "Trứng sốt cà chua")]
    existing = "https://res.cloudinary.com/demo/image/upload/nutriscan/catalog/trung-ca-chua.png"

    async def run():
        with (
            patch.object(catalog_mod.RecipeImageService, "findExistingUrl", new=AsyncMock(return_value=existing)),
            patch.object(catalog_mod.RecipeImageService, "generate", new=AsyncMock()) as gen_mock,
        ):
            await catalog_mod._warmupCatalogImages(items)
            gen_mock.assert_not_awaited()

    asyncio.run(run())
    applied = catalog_mod.applyCatalogImages(items)
    assert applied[0].imageUrl == existing
    assert items[0].imageUrl is None


def test_warmup_generates_only_when_missing_from_cloudinary():
    catalog_mod.resetCatalogImageCache()
    items = [_item("dau-hu-nam", "Đậu hũ xào nấm")]
    generated = "https://res.cloudinary.com/demo/image/upload/nutriscan/catalog/dau-hu-nam.png"

    async def run():
        with (
            patch.object(catalog_mod.settings, "OPENAI_API_KEY", "test-key"),
            patch.object(catalog_mod.RecipeImageService, "findExistingUrl", new=AsyncMock(return_value=None)),
            patch.object(catalog_mod.RecipeImageService, "generate", new=AsyncMock(return_value=generated)) as gen_mock,
        ):
            await catalog_mod._warmupCatalogImages(items)
            gen_mock.assert_awaited_once_with(
                title="Đậu hũ xào nấm",
                description="Mô tả",
                ingredients=["Trứng"],
                folder=catalog_mod.CATALOG_IMAGE_FOLDER,
                publicId="dau-hu-nam",
                overwrite=False,
            )

    asyncio.run(run())
    assert catalog_mod.applyCatalogImages(items)[0].imageUrl == generated


def test_warmup_skips_generation_when_cloudinary_lookup_fails():
    catalog_mod.resetCatalogImageCache()
    items = [_item("com-chien-trung", "Cơm chiên trứng")]

    async def run():
        with (
            patch.object(catalog_mod.settings, "OPENAI_API_KEY", "test-key"),
            patch.object(catalog_mod.RecipeImageService, "findExistingUrl", new=AsyncMock(side_effect=RuntimeError("boom"))),
            patch.object(catalog_mod.RecipeImageService, "generate", new=AsyncMock()) as gen_mock,
        ):
            await catalog_mod._warmupCatalogImages(items)
            gen_mock.assert_not_awaited()

    asyncio.run(run())
    assert catalog_mod.applyCatalogImages(items)[0].imageUrl is None
