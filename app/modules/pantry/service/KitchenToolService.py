from typing import Annotated

from fastapi import Depends

from app.common.exception.base import BadRequestError, NotFoundError
from app.modules.pantry.dto.KitchenToolCreateRequest import KitchenToolCreateRequest
from app.modules.pantry.dto.KitchenToolUpdateRequest import KitchenToolUpdateRequest
from app.modules.pantry.entity.KitchenTool import KitchenTool
from app.modules.pantry.enums.PantryError import PantryError
from app.modules.pantry.repository.KitchenToolRepository import KitchenToolRepositoryDep


class KitchenToolService:

    def __init__(self, kitchenToolRepository: KitchenToolRepositoryDep) -> None:
        self.kitchenToolRepository = kitchenToolRepository

    async def createKitchenTool(
        self,
        userId: int,
        request: KitchenToolCreateRequest,
    ) -> KitchenTool:
        kitchenTool = KitchenTool(
            userId=userId,
            name=request.name,
            toolType=request.toolType.value,
        )
        return await self.kitchenToolRepository.save(kitchenTool)

    async def getAllKitchenTools(
        self,
        userId: int,
        offset: int = 0,
        limit: int = 20,
    ) -> list[KitchenTool]:
        return await self.kitchenToolRepository.findAllByUserId(
            userId=userId, offset=offset, limit=limit
        )

    async def getKitchenToolById(
        self,
        kitchenToolId: int,
        userId: int,
    ) -> KitchenTool:
        kitchenTool = await self.kitchenToolRepository.findByIdAndUserId(
            kitchenToolId=kitchenToolId, userId=userId
        )

        if kitchenTool is None:
            raise NotFoundError(PantryError.KITCHEN_TOOL_NOT_FOUND)

        return kitchenTool

    async def updateKitchenTool(
        self,
        kitchenToolId: int,
        userId: int,
        request: KitchenToolUpdateRequest,
    ) -> KitchenTool:
        kitchenTool = await self.getKitchenToolById(
            kitchenToolId=kitchenToolId, userId=userId
        )

        updateData = request.model_dump(exclude_unset=True)

        if not updateData:
            raise BadRequestError(PantryError.NO_UPDATE_DATA)

        for field, value in updateData.items():
            if field == "toolType" and value is not None:
                value = value.value
            setattr(kitchenTool, field, value)

        return await self.kitchenToolRepository.update(kitchenTool)

    async def deleteKitchenTool(self, kitchenToolId: int, userId: int) -> None:
        kitchenTool = await self.getKitchenToolById(
            kitchenToolId=kitchenToolId, userId=userId
        )
        await self.kitchenToolRepository.delete(kitchenTool)


KitchenToolServiceDep = Annotated[KitchenToolService, Depends(KitchenToolService)]
