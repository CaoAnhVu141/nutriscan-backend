from fastapi import FastAPI
from sqlalchemy import text

from app.common.config import settings
from app.common.dependency import DbSession
from app.common.exception.exception import registerExceptionHandlers

app = FastAPI(title=settings.APP_NAME, version="0.1.0")
registerExceptionHandlers(app)


@app.get("/health", tags=["system"])
async def health() -> dict:
    return {"status": "ok"}


@app.get("/health/db", tags=["system"])
async def healthDb(db: DbSession) -> dict:
    version = (await db.execute(text("select version()"))).scalar_one()
    return {"status": "ok", "database": version}