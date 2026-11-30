from typing import Generic, TypeVar

from pydantic import BaseModel

from app.modules.auth.enums.MessageCode import MessageCode

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):

    success: bool = True
    message: str | None = None
    data: T | None = None

    @classmethod
    def ok(
        cls,
        data: T | None = None,
        message: MessageCode | str | None = None,
    ) -> "ApiResponse[T]":
        text = message.message if isinstance(message, MessageCode) else message
        return cls(success=True, message=text, data=data)
