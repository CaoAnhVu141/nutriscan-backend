from decimal import Decimal

from pydantic import BaseModel, Field

from app.modules.recipe.enums.RecipeDifficulty import RecipeDifficulty


class GeneratedRecipeIngredient(BaseModel):

    name: str = Field(min_length=1, max_length=255)
    quantity: Decimal | None = Field(default=None, gt=0)
    unit: str | None = Field(default=None, max_length=50)
    note: str | None = Field(default=None, max_length=255)


class StepIngredientUse(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    quantity: Decimal = Field(gt=0)
    unit: str = Field(min_length=1, max_length=50)


class GeneratedRecipeStep(BaseModel):

    stepNumber: int = Field(ge=1)
    instruction: str = Field(min_length=1)
    durationMinutes: int | None = Field(default=None, ge=0)
    ingredientUses: list[StepIngredientUse] = Field(default_factory=list)
    completionCue: str | None = Field(default=None, max_length=500)


class GeneratedRecipe(BaseModel):

    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    cuisine: str | None = Field(default=None, max_length=100)
    difficulty: RecipeDifficulty = RecipeDifficulty.MEDIUM
    servings: int = Field(default=2, ge=1, le=20)
    prepMinutes: int | None = Field(default=None, ge=0)
    cookMinutes: int | None = Field(default=None, ge=0)
    estimatedCost: Decimal | None = Field(default=None, ge=0)

    ingredients: list[GeneratedRecipeIngredient] = Field(min_length=1)
    steps: list[GeneratedRecipeStep] = Field(min_length=1)

    # Dụng cụ món này cần — Rule Engine đối chiếu với tủ dụng cụ của user
    requiredTools: list[str] = Field(default_factory=list)
