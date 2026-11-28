from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.common.config import settings
from app.common.dependency import DbSession
from app.common.dto.ApiResponse import ApiResponse
from app.common.exception.exception import registerExceptionHandlers

app = FastAPI(title=settings.APP_NAME, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.corsOrigins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

registerExceptionHandlers(app)


@app.get("/health", tags=["system"], response_model=ApiResponse[dict])
async def health() -> ApiResponse[dict]:
    return ApiResponse.ok({"status": "ok"})


@app.get("/health/db", tags=["system"], response_model=ApiResponse[dict])
async def healthDb(db: DbSession) -> ApiResponse[dict]:
    version = (await db.execute(text("select version()"))).scalar_one()
    return ApiResponse.ok({"status": "ok", "database": version}, "Kết nối database thành công")
