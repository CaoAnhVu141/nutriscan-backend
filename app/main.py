from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

import app.common.EntityRegistry  
from app.common.config import settings
from app.common.dependency import DbSession
from app.common.dto.ApiResponse import ApiResponse
from app.common.exception.exception import registerExceptionHandlers
from app.modules.auth.controller.AuthController import router as authRouter
from app.modules.user.controller.UserController import router as userRouter
from app.modules.pantry.controller.IngredientController import router as ingredientRouter
from app.modules.pantry.controller.KitchenToolController import router as kitchenToolRouter
from app.modules.pantry.controller.ShoppingItemController import router as shoppingItemRouter
from app.modules.pantry.controller.PantryController import router as pantryRouter
from app.modules.recipe.controller.RecipeController import router as recipeRouter
from app.modules.nutrition.controller.NutritionController import router as nutritionRouter
from app.modules.pantry.controller.ScanController import router as scanRouter
from app.modules.mealplan.controller.MealPlanController import router as mealPlanRouter
from app.modules.recipe.dto.RecipeCatalog import RECIPE_CATALOG
from app.modules.recipe.service.CatalogImageService import ensureCatalogImagesWarmup


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensureCatalogImagesWarmup(RECIPE_CATALOG)
    yield


app = FastAPI(title=settings.APP_NAME, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.corsOrigins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

registerExceptionHandlers(app)

for apiRouter in (
    authRouter,
    userRouter,
    pantryRouter,
    scanRouter,
    ingredientRouter,
    kitchenToolRouter,
    shoppingItemRouter,
    recipeRouter,
    nutritionRouter,
    mealPlanRouter,
):
    app.include_router(apiRouter, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["system"], response_model=ApiResponse[dict])
async def health() -> ApiResponse[dict]:
    return ApiResponse.ok({"status": "ok"})


@app.get("/health/db", tags=["system"], response_model=ApiResponse[dict])
async def healthDb(db: DbSession) -> ApiResponse[dict]:
    version = (await db.execute(text("select version()"))).scalar_one()
    return ApiResponse.ok({"status": "ok", "database": version}, "Kết nối database thành công")
