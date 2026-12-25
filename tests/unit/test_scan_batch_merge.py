from datetime import date
from decimal import Decimal

import pytest

from app.common.exception.base import BadRequestError, NotFoundError
from app.modules.pantry.dto.IngredientBulkCreateRequest import IngredientBulkCreateRequest
from app.modules.pantry.entity.Ingredient import Ingredient
from app.modules.pantry.service.ScanService import ScanService


class FakeIngredientRepository:
    def __init__(self, existing: Ingredient | None = None):
        self.existing = existing
        self.saved: list[Ingredient] = []

    async def findByIdAndUserIdForUpdate(self, ingredientId: int, userId: int):
        if self.existing and self.existing.id == ingredientId and self.existing.userId == userId:
            return self.existing
        return None

    async def update(self, ingredient: Ingredient):
        return ingredient

    async def save(self, ingredient: Ingredient):
        self.saved.append(ingredient)
        return ingredient


def request(expiry: str, merge_id: int | None = None):
    item = {
        "name": " Cà chua ", "quantity": "2.500", "unit": "quả",
        "expiryDate": expiry, "category": "vegetable",
    }
    if merge_id is not None:
        item["mergeIntoId"] = merge_id
    return IngredientBulkCreateRequest.model_validate({"ingredients": [item]})


def existing():
    return Ingredient(
        id=7, userId=1, name="cà chua", quantity=Decimal("3.000"),
        unit="quả", expiryDate=date(2027, 1, 1), category="vegetable",
    )


@pytest.mark.asyncio
async def test_merge_adds_quantity_to_the_chosen_batch():
    repo = FakeIngredientRepository(existing())
    result = await ScanService(None, repo).createIngredientsBulk(1, request("2027-01-01", 7))
    assert result[0].id == 7
    assert result[0].quantity == Decimal("5.500")
    assert repo.saved == []


@pytest.mark.asyncio
async def test_different_expiry_cannot_be_merged_but_can_be_saved_as_new_batch():
    repo = FakeIngredientRepository(existing())
    service = ScanService(None, repo)
    with pytest.raises(BadRequestError):
        await service.createIngredientsBulk(1, request("2027-01-02", 7))
    result = await service.createIngredientsBulk(1, request("2027-01-02"))
    assert result[0].expiryDate == date(2027, 1, 2)
    assert repo.existing.quantity == Decimal("3.000")
    assert len(repo.saved) == 1


@pytest.mark.asyncio
async def test_cannot_merge_into_another_users_batch():
    repo = FakeIngredientRepository(existing())
    with pytest.raises(NotFoundError):
        await ScanService(None, repo).createIngredientsBulk(2, request("2027-01-01", 7))
