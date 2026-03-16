from pydantic import BaseModel
from typing import List, Optional
from enum import Enum


class OperationType(str, Enum):
    MULTIPLY = "multiply"
    DIVIDE = "divide"
    BOTH = "both"


class ExampleResponse(BaseModel):
    expression: str
    correct_answer: int
    options: List[int]
    example_id: str


class AnswerRequest(BaseModel):
    example_id: str
    selected_answer: int
    time_spent_ms: int
    timer_enabled: bool
    timer_limit_sec: Optional[int] = None


class AnswerResponse(BaseModel):
    correct: bool
    correct_answer: int
    streak: int
    reward_level: int


class StatsResponse(BaseModel):
    total_examples: int
    correct_count: int
    correct_percent: float
    incorrect_count: int
    incorrect_percent: float
    avg_time_correct_ms: int
    avg_time_incorrect_ms: int
    factor_distribution: dict
    best_streak: int


class RewardLevel(BaseModel):
    streak_threshold: int
    animation: str


class SettingsResponse(BaseModel):
    levels: List[RewardLevel]
    sound_enabled: bool


class ExampleFilters(BaseModel):
    operation: OperationType = OperationType.MULTIPLY
    filters: List[int] = []
    
    class Config:
        json_schema_extra = {
            "example": {
                "operation": "multiply",
                "filters": [3, 5, 7]
            }
        }