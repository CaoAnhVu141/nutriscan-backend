from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.config import settings
from app.common.database import get_db

app = FastAPI(title=settings.APP_NAME, version="0.1.0")


@app.get("/health", tags=["system"])
async def health() -> dict:
    return {"status": "ok"}


@app.get("/health/db", tags=["system"])
async def health_db(db: AsyncSession = Depends(get_db)) -> dict:
    """Kiểm tra kết nối tới Neon Postgres."""
    version = (await db.execute(text("select version()"))).scalar_one()
    return {"status": "ok", "database": version}
