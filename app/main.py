

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text


import app.common.EntityRegistry


from app.common.config import settings
from app.common.dependency import DbSession
from app.common.dto.ApiResponse import ApiResponse
from app.common.exception.exception import registerExceptionHandlers


from app.modules.auth.controller.AuthController import router as authRouter
from fastapi.middleware.cors import CORSMiddleware
from app.modules.user.controller.UserController import router as userRouter


from app.modules.pantry.controller.IngredientController import (
    router as ingredientRouter,
)
from app.modules.pantry.controller.KitchenToolController import (
    router as kitchenToolRouter,
)
from app.modules.pantry.controller.ShoppingItemController import (
    router as shoppingItemRouter,
)


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.corsOrigins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

registerExceptionHandlers(app)


# Auth Router
app.include_router(
    authRouter,
    prefix=settings.API_V1_PREFIX,
)

# Pantry - Ingredient Router
app.include_router(
    ingredientRouter,
    prefix=settings.API_V1_PREFIX,
)

# Pantry - Kitchen Tool Router
app.include_router(
    kitchenToolRouter,
    prefix=settings.API_V1_PREFIX,
)

# Pantry - Shopping Item Router
app.include_router(
    shoppingItemRouter,
    prefix=settings.API_V1_PREFIX,
)



# Auth Router
app.include_router(
    authRouter,
    prefix=settings.API_V1_PREFIX,
)

# Pantry - Ingredient Router
app.include_router(
    ingredientRouter,
    prefix=settings.API_V1_PREFIX,
)

# Pantry - Kitchen Tool Router
app.include_router(
    kitchenToolRouter,
    prefix=settings.API_V1_PREFIX,
)

# Pantry - Shopping Item Router
app.include_router(
    shoppingItemRouter,
    prefix=settings.API_V1_PREFIX,
)


@app.get(
    "/health",
    tags=["system"],
    response_model=ApiResponse[dict],
)
async def health() -> ApiResponse[dict]:
    return ApiResponse.ok({"status": "ok"})

@app.get(
    "/health/db",
    tags=["system"],
    response_model=ApiResponse[dict],
)
async def healthDb(db: DbSession) -> ApiResponse[dict]:
    version = (
        await db.execute(text("select version()"))
    ).scalar_one()

    return ApiResponse.ok(
        {"status": "ok", "database": version},
        "Kết nối database thành công",
    )
