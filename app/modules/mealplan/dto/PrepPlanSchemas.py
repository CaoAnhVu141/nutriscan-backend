from typing import Literal
from pydantic import BaseModel, Field

PrepPhase = Literal["wash", "cut", "marinate", "cook", "finish"]

class PrepPlanTask(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    phase: PrepPhase
    title: str = Field(min_length=1, max_length=120)
    instruction: str = Field(min_length=1, max_length=400)
    minutes: int = Field(ge=1, le=240)
    mealTitles: list[str] = Field(default_factory=list, max_length=8)
    parallelizable: bool = False
    timerMinutes: int | None = Field(default=None, ge=1, le=240)

class PrepPlanResponse(BaseModel):
    tasks: list[PrepPlanTask] = Field(min_length=1, max_length=30)
    totalMinutes: int = Field(ge=1)
    note: str = Field(min_length=1, max_length=300)
