from fastapi import APIRouter, HTTPException
from typing import List
import uuid
import random

router = APIRouter(prefix="/division", tags=["division"])


@router.get("/example")
async def get_division_example(filters: List[int] = None):
    """Заглушка для генерации примера деления"""
    # Возвращаем тестовые данные
    dividend = 35
    divisor = 5
    correct = dividend // divisor
    
    return {
        "expression": f"{dividend} ÷ {divisor}",
        "correct_answer": correct,
        "options": generate_options_stub(correct),
        "example_id": str(uuid.uuid4()),
        "factor_1": dividend,
        "factor_2": divisor,
        "operation": "divide"
    }


def generate_options_stub(correct_answer: int) -> List[int]:
    """Генерация вариантов для заглушки"""
    wrong = [correct_answer + i for i in [-3, -2, -1, 1, 2, 3] if correct_answer + i > 0]
    options = [correct_answer] + wrong[:6]
    random.shuffle(options)
    return options