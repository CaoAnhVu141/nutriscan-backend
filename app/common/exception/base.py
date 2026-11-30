from app.modules.auth.enums.MessageCode import MessageCode


class DomainError(Exception):
    statusCode: int = 400
    errorCode: str = "DOMAIN_ERROR"

    def __init__(self, error: MessageCode | str, *, errorCode: str | None = None) -> None:
        if isinstance(error, MessageCode):
            self.message = error.message
            self.errorCode = error.code
        else:
            self.message = error
            if errorCode:
                self.errorCode = errorCode
        super().__init__(self.message)


class BadRequestError(DomainError):
    statusCode = 400
    errorCode = "BAD_REQUEST"


class UnauthorizedError(DomainError):
    statusCode = 401
    errorCode = "UNAUTHORIZED"


class ForbiddenError(DomainError):
    statusCode = 403
    errorCode = "FORBIDDEN"


class NotFoundError(DomainError):
    statusCode = 404
    errorCode = "NOT_FOUND"


class ConflictError(DomainError):
    statusCode = 409
    errorCode = "CONFLICT"
