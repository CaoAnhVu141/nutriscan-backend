from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from typing import Annotated

from fastapi import Depends

from app.common.exception.base import BadRequestError, DomainError, NotFoundError
from app.modules.mealplan.dto.MealPlanSchemas import (
    MealPlanCreateRequest, MealPlanResponse, MealPlanSlotUpdate,
    PlannedIngredient, PlannedMeal, ShoppingNeed,
)
from app.modules.mealplan.entity.MealPlan import MealPlan
from app.modules.mealplan.repository.MealPlanRepository import MealPlanRepositoryDep
from app.modules.recipe.dto.GeneratedRecipe import GeneratedRecipe, GeneratedRecipeIngredient, GeneratedRecipeStep
from app.modules.recipe.dto.RecipeGenerateRequest import RecipeGenerateRequest
from app.modules.recipe.entity.Recipe import Recipe
from app.modules.recipe.repository.RecipeRepository import RecipeRepositoryDep
from app.modules.recipe.service.RecipeProfileRules import matches_allergen, violates_diet
from app.modules.recipe.service.RecipeService import RecipeServiceDep
from app.modules.recipe.service.RuleEngine import normalize_stock_name, unit_spec
from app.modules.user.entity.User import User
from app.modules.user.enums.DietStyle import DietStyle
from app.modules.user.enums.RestrictionType import RestrictionType


def eligible(recipe: Recipe, user: User, request: MealPlanCreateRequest) -> bool:
    names = [part.name for part in recipe.ingredients]
    allergic = [item.ingredientName for item in user.restrictions if item.restrictionType == RestrictionType.ALLERGIC]
    if any(matches_allergen(name, allergen) for name in names for allergen in allergic):
        return False
    diet = user.profile.dietStyle if user.profile else None
    if diet in (DietStyle.VEGETARIAN, DietStyle.VEGAN):
        candidate = GeneratedRecipe(
            title=recipe.title,
            servings=recipe.servings,
            ingredients=[GeneratedRecipeIngredient(name=item.name, quantity=item.quantity, unit=item.unit, note=item.note) for item in recipe.ingredients],
            steps=[GeneratedRecipeStep(stepNumber=item.stepNumber, instruction=item.instruction) for item in recipe.steps],
        )
        if violates_diet(candidate, diet):
            return False
    if diet == DietStyle.KETO and (recipe.carbsG is None or recipe.carbsG > 30):
        return False
    minutes = (recipe.prepMinutes or 0) + (recipe.cookMinutes or 0)
    if request.maxMinutes is not None and (minutes == 0 or minutes > request.maxMinutes):
        return False
    budget = request.budgetPerMeal
    if budget is not None and recipe.estimatedCost is not None:
        scaledCost = recipe.estimatedCost * Decimal(request.servings) / Decimal(recipe.servings)
        if scaledCost > budget * request.servings:
            return False
    return bool(recipe.ingredients and recipe.steps)


def allocate_recipe(recipe: Recipe, day: date, servings: int, stock: list, remaining: dict[int, Decimal]) -> tuple[list[PlannedIngredient], int]:
    """Allocate only virtual stock. Pantry is never changed by planning."""
    allocations: list[PlannedIngredient] = []
    expiringUsed = 0
    ratio = Decimal(servings) / Decimal(recipe.servings)
    for ingredient in recipe.ingredients:
        required = ingredient.quantity * ratio if ingredient.quantity is not None else None
        if required is None or not ingredient.unit:
            allocations.append(PlannedIngredient(name=ingredient.name, unit=ingredient.unit, requiredQuantity=required, availableQuantity=None, missingQuantity=None, status="unknown"))
            continue
        kind, factor = unit_spec(ingredient.unit)
        sameName = [item for item in stock if normalize_stock_name(item.name) == normalize_stock_name(ingredient.name) and item.expiryDate is not None and item.expiryDate >= day]
        compatible = sorted((item for item in sameName if unit_spec(item.unit)[0] == kind), key=lambda item: (item.expiryDate, item.id or 0))
        if not compatible and sameName:
            allocations.append(PlannedIngredient(name=ingredient.name, unit=ingredient.unit, requiredQuantity=required, availableQuantity=None, missingQuantity=None, status="unknown"))
            continue
        need = required
        used = Decimal("0")
        for lot in compatible:
            if need <= 0:
                break
            lotKind, lotFactor = unit_spec(lot.unit)
            if lotKind != kind:
                continue
            availableInUnit = remaining.get(lot.id, Decimal("0")) * lotFactor / factor
            taken = min(need, availableInUnit)
            if taken <= 0:
                continue
            remaining[lot.id] -= taken * factor / lotFactor
            need -= taken
            used += taken
            if lot.expiryDate <= day + timedelta(days=3):
                expiringUsed += 1
        unknown = bool(need > 0 and len(compatible) < len(sameName))
        allocations.append(PlannedIngredient(
            name=ingredient.name, unit=ingredient.unit,
            requiredQuantity=required, availableQuantity=used,
            missingQuantity=None if unknown else max(Decimal("0"), need),
            status="unknown" if unknown else "enough" if need == 0 else "insufficient",
        ))
    return allocations, expiringUsed


def meal_score(recipe: Recipe, slot: dict, request: MealPlanCreateRequest, user: User, stock: list, remaining: dict[int, Decimal], usage: Counter, dayIds: set[int]) -> float:
    preview = remaining.copy()
    allocations, expiring = allocate_recipe(recipe, date.fromisoformat(slot["date"]), request.servings, stock, preview)
    missing = sum(1 for item in allocations if item.status == "insufficient")
    unknown = sum(1 for item in allocations if item.status == "unknown")
    score = 100 - missing * 22 - unknown * 12 - usage[recipe.id] * 18 + expiring * 3
    if recipe.id in dayIds:
        score -= 28
    if recipe.isFavorite:
        score += 8
    if recipe.cuisine and any(recipe.cuisine.casefold() == item.cuisineName.casefold() for item in user.favoriteCuisines):
        score += 9
    if any(matches_allergen(item.name, restriction.ingredientName) for item in recipe.ingredients for restriction in user.restrictions if restriction.restrictionType == RestrictionType.DISLIKED):
        score -= 15
    minutes = (recipe.prepMinutes or 0) + (recipe.cookMinutes or 0)
    if slot["mealType"] in ("breakfast", "snack"):
        score += max(0, 30 - minutes) / 3
    goal = user.profile.dailyCalorieGoal if user.profile else None
    if goal and recipe.caloriesPerServing is not None:
        target = goal / len(request.mealTypes)
        calories = float(recipe.caloriesPerServing)
        score -= min(12, abs(calories - target) / max(target, 1) * 8)
    return score


class MealPlanService:
    def __init__(self, repository: MealPlanRepositoryDep, recipes: RecipeRepositoryDep, recipeService: RecipeServiceDep) -> None:
        self.repository = repository
        self.recipes = recipes
        self.recipeService = recipeService

    async def candidates(self, userId: int) -> list[Recipe]:
        allRecipes: list[Recipe] = []
        for offset in range(0, 500, 100):
            page = await self.recipes.findAllByUserId(userId, offset=offset, limit=100)
            allRecipes.extend(page)
            if len(page) < 100:
                break
        return allRecipes

    async def create(self, user: User, request: MealPlanCreateRequest) -> MealPlanResponse:
        if request.startDate < date.today() or request.startDate > date.today() + timedelta(days=30):
            raise BadRequestError("Ngày bắt đầu phải trong 30 ngày tới")
        if request.budgetPerMeal is None and user.profile and user.profile.budgetPerMeal is not None:
            request = request.model_copy(update={"budgetPerMeal": Decimal(str(user.profile.budgetPerMeal))})
        slots = [
            {"date": (request.startDate + timedelta(days=day)).isoformat(), "mealType": mealType, "recipeId": None, "locked": False}
            for day in range(request.days) for mealType in request.mealTypes
        ]
        candidates = [item for item in await self.candidates(user.id) if eligible(item, user, request)]
        pantry = await self.recipeService.getPantryStock(user.id)
        if len(candidates) < min(6, len(slots)) and pantry:
            try:
                generated = await self.recipeService.generateRecipes(user, RecipeGenerateRequest(servings=request.servings, recipeCount=5))
                candidates.extend(recipe for recipe, _, _ in generated if eligible(recipe, user, request))
            except DomainError:
                if not candidates:
                    raise
        if not candidates:
            raise BadRequestError("Chưa có công thức phù hợp. Hãy thêm nguyên liệu hoặc tạo món trong Công thức trước khi lên thực đơn.")
        self.fill(slots, request, user, candidates, pantry)
        plan = await self.repository.save(MealPlan(userId=user.id, startDate=request.startDate, days=request.days, config=request.model_dump(mode="json"), slots=slots))
        return await self.render(plan, user, candidates=candidates)

    @staticmethod
    def fill(slots: list[dict], request: MealPlanCreateRequest, user: User, candidates: list[Recipe], stock: list, *, avoidCurrent: bool = False) -> None:
        remaining = {item.id: item.quantity for item in stock}
        usage: Counter = Counter()
        byId = {recipe.id: recipe for recipe in candidates}
        for slot in slots:
            dayIds = {item["recipeId"] for item in slots if item["date"] == slot["date"] and item["recipeId"] is not None}
            if slot["locked"] and slot["recipeId"] in byId:
                recipe = byId[slot["recipeId"]]
            else:
                choices = [item for item in candidates if item.id != slot["recipeId"]] if avoidCurrent else candidates
                recipe = max(choices or candidates, key=lambda item: meal_score(item, slot, request, user, stock, remaining, usage, dayIds))
                slot["recipeId"] = recipe.id
            allocate_recipe(recipe, date.fromisoformat(slot["date"]), request.servings, stock, remaining)
            usage[recipe.id] += 1

    async def render(self, plan: MealPlan, user: User, *, candidates: list[Recipe] | None = None) -> MealPlanResponse:
        recipes = candidates if candidates is not None else await self.candidates(user.id)
        byId = {item.id: item for item in recipes}
        stock = await self.recipeService.getPantryStock(user.id)
        remaining = {item.id: item.quantity for item in stock}
        request = MealPlanCreateRequest.model_validate(plan.config)
        meals: list[PlannedMeal] = []
        shopping: dict[tuple[str, str | None], ShoppingNeed] = {}
        warnings: list[str] = []
        costs: list[Decimal] = []
        for slot in plan.slots:
            recipe = byId.get(slot["recipeId"])
            day = date.fromisoformat(slot["date"])
            if recipe is None:
                warnings.append("Một công thức trong thực đơn đã bị xóa. Hãy đổi món hoặc tạo lại thực đơn.")
                meals.append(PlannedMeal(date=day, mealType=slot["mealType"], recipeId=None, title="Công thức đã xóa", servings=request.servings, minutes=None, estimatedCost=None, calories=None, locked=False, availability="unknown", ingredients=[]))
                continue
            allocations, _ = allocate_recipe(recipe, day, request.servings, stock, remaining)
            for item in allocations:
                if item.status == "enough":
                    continue
                key = (normalize_stock_name(item.name), item.unit)
                existing = shopping.get(key)
                if existing is None:
                    shopping[key] = ShoppingNeed(name=item.name, unit=item.unit, quantity=item.missingQuantity, needsReview=item.status == "unknown")
                else:
                    existing.needsReview = existing.needsReview or item.status == "unknown"
                    existing.quantity = None if existing.quantity is None or item.missingQuantity is None else existing.quantity + item.missingQuantity
            status = "unknown" if any(item.status == "unknown" for item in allocations) else "insufficient" if any(item.status == "insufficient" for item in allocations) else "enough"
            ratio = Decimal(request.servings) / Decimal(recipe.servings)
            cost = recipe.estimatedCost * ratio if recipe.estimatedCost is not None else None
            calories = recipe.caloriesPerServing * request.servings if recipe.caloriesPerServing is not None else None
            if cost is not None:
                costs.append(cost)
            if cost is None or calories is None:
                warnings.append("Một số món thiếu dữ liệu chi phí hoặc dinh dưỡng; các tổng số chỉ là ước tính.")
            meals.append(PlannedMeal(date=day, mealType=slot["mealType"], recipeId=recipe.id, title=recipe.title, servings=request.servings, minutes=(recipe.prepMinutes or 0) + (recipe.cookMinutes or 0) or None, estimatedCost=cost, calories=calories, locked=bool(slot["locked"]), availability=status, ingredients=allocations))
        return MealPlanResponse(id=plan.id, startDate=plan.startDate, days=plan.days, servings=request.servings, mealTypes=request.mealTypes, maxMinutes=request.maxMinutes, budgetPerMeal=request.budgetPerMeal, meals=meals, shopping=list(shopping.values()), estimatedCost=sum(costs) if len(costs) == len(meals) else None, warnings=list(dict.fromkeys(warnings)))

    async def get(self, planId: int, user: User) -> MealPlanResponse:
        plan = await self.repository.get(planId, user.id)
        if plan is None:
            raise NotFoundError("Không tìm thấy thực đơn")
        return await self.render(plan, user)

    async def latest(self, user: User) -> MealPlanResponse | None:
        plan = await self.repository.latest(user.id)
        return await self.render(plan, user) if plan is not None else None

    async def eligibleCandidates(self, planId: int, user: User) -> list[dict]:
        plan = await self.repository.get(planId, user.id)
        if plan is None:
            raise NotFoundError("Không tìm thấy thực đơn")
        request = MealPlanCreateRequest.model_validate(plan.config)
        return [{"id": recipe.id, "title": recipe.title} for recipe in await self.candidates(user.id) if eligible(recipe, user, request)]

    async def updateSlot(self, planId: int, index: int, user: User, change: MealPlanSlotUpdate) -> MealPlanResponse:
        plan = await self.repository.get(planId, user.id)
        if plan is None:
            raise NotFoundError("Không tìm thấy thực đơn")
        if index < 0 or index >= len(plan.slots):
            raise NotFoundError("Không tìm thấy bữa ăn")
        request = MealPlanCreateRequest.model_validate(plan.config)
        slots = [dict(slot) for slot in plan.slots]
        if change.recipeId is not None:
            recipe = next((item for item in await self.candidates(user.id) if item.id == change.recipeId), None)
            if recipe is None or not eligible(recipe, user, request):
                raise BadRequestError("Món này không phù hợp với chế độ ăn, thời gian hoặc ngân sách đã chọn")
            slots[index]["recipeId"] = change.recipeId
        if change.locked is not None:
            slots[index]["locked"] = change.locked
        plan.slots = slots
        await self.repository.update(plan)
        return await self.render(plan, user)

    async def regenerate(self, planId: int, user: User) -> MealPlanResponse:
        plan = await self.repository.get(planId, user.id)
        if plan is None:
            raise NotFoundError("Không tìm thấy thực đơn")
        request = MealPlanCreateRequest.model_validate(plan.config)
        candidates = [item for item in await self.candidates(user.id) if eligible(item, user, request)]
        if not candidates:
            raise BadRequestError("Không còn công thức phù hợp để tạo lại thực đơn")
        slots = [dict(slot) for slot in plan.slots]
        self.fill(slots, request, user, candidates, await self.recipeService.getPantryStock(user.id), avoidCurrent=True)
        plan.slots = slots
        await self.repository.update(plan)
        return await self.render(plan, user, candidates=candidates)

    async def delete(self, planId: int, user: User) -> None:
        plan = await self.repository.get(planId, user.id)
        if plan is None:
            raise NotFoundError("Không tìm thấy thực đơn")
        await self.repository.delete(plan)


MealPlanServiceDep = Annotated[MealPlanService, Depends(MealPlanService)]
