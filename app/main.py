from fastapi import FastAPI
from sqlalchemy import text
import app.common.EntityRegistry
from app.common.config import settings
from app.common.dependency import DbSession
from app.common.dto.ApiResponse import ApiResponse
from app.common.exception.exception import registerExceptionHandlers
from app.modules.auth.controller.AuthController import router as authRouter
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title=settings.APP_NAME, version="0.1.0")
registerExceptionHandlers(app)

app = FastAPI(title=settings.APP_NAME, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.corsOrigins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

registerExceptionHandlers(app)

app.include_router(authRouter, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["system"], response_model=ApiResponse[dict])
async def health() -> ApiResponse[dict]:
    return ApiResponse.ok({"status": "ok"})


@app.get("/health/db", tags=["system"], response_model=ApiResponse[dict])
async def healthDb(db: DbSession) -> ApiResponse[dict]:
    version = (await db.execute(text("select version()"))).scalar_one()
    return ApiResponse.ok({"status": "ok", "database": version}, "Kết nối database thành công")
