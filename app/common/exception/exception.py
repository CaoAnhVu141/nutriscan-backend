from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.common.exception.base import DomainError

def buildErrorBody(errorCode: str, message: str, details: object = None) -> dict:
    payload: dict = {"success": False, "error": {"code": errorCode, "message": message}}
    if details is not None:
        payload["error"]["details"] = details
    return payload


def registerExceptionHandlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def handleDomainError(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.statusCode,
            content=buildErrorBody(exc.errorCode, exc.message),
        )

    @app.exception_handler(RequestValidationError)
    async def handleValidationError(_: Request, exc: RequestValidationError) -> JSONResponse:
        details = [
            {"field": ".".join(str(x) for x in err["loc"][1:]), "message": err["msg"]}
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=buildErrorBody("VALIDATION_ERROR", "Dữ liệu gửi lên không hợp lệ", details),
        )