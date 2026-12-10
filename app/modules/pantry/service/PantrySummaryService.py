from typing import Annotated

from fastapi import Depends

from app.modules.pantry.dto.PantrySummaryResponse import PantrySummaryResponse
from app.modules.pantry.enums.IngredientCategory import IngredientCategory
from app.modules.pantry.enums.IngredientFreshness import IngredientFreshness
from app.modules.pantry.enums.ShoppingItemStatus import ShoppingItemStatus
from app.modules.pantry.repository.IngredientRepository import IngredientRepositoryDep
from app.modules.pantry.repository.KitchenToolRepository import KitchenToolRepositoryDep
from app.modules.pantry.repository.ShoppingItemRepository import (
    ShoppingItemRepositoryDep,
)


class PantrySummaryService:

    def __init__(
        self,
        ingredientRepository: IngredientRepositoryDep,
        kitchenToolRepository: KitchenToolRepositoryDep,
        shoppingItemRepository: ShoppingItemRepositoryDep,
    ) -> None:
        self.ingredientRepository = ingredientRepository
        self.kitchenToolRepository = kitchenToolRepository
        self.shoppingItemRepository = shoppingItemRepository

    async def getPantrySummary(
        self,
        userId: int,
        expiringInDays: int = 3,
    ) -> PantrySummaryResponse:

        totalIngredients = await self.ingredientRepository.countByUserId(userId)

        expiredCount = await self.ingredientRepository.countByFreshness(
            userId=userId,
            freshness=IngredientFreshness.EXPIRED,
            expiringInDays=expiringInDays,
        )

        expiringSoonCount = await self.ingredientRepository.countByFreshness(
            userId=userId,
            freshness=IngredientFreshness.EXPIRING_SOON,
            expiringInDays=expiringInDays,
        )

        rawCountByCategory = await self.ingredientRepository.countGroupByCategory(
            userId
        )

        return PantrySummaryResponse(
            totalIngredients=totalIngredients,
            expiredCount=expiredCount,
            expiringSoonCount=expiringSoonCount,
            freshCount=totalIngredients - expiredCount - expiringSoonCount,
            expiringInDays=expiringInDays,
            countByCategory={
                IngredientCategory(key): value
                for key, value in rawCountByCategory.items()
            },
            totalKitchenTools=await self.kitchenToolRepository.countByUserId(userId),
            pendingShoppingItems=await self.shoppingItemRepository.countByUserId(
                userId=userId,
                itemStatus=ShoppingItemStatus.PENDING.value,
            ),
        )


PantrySummaryServiceDep = Annotated[
    PantrySummaryService,
    Depends(PantrySummaryService),
]
