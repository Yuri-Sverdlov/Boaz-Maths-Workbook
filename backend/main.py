from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List, Optional
import os

from models import (
    ExampleResponse, AnswerRequest, AnswerResponse, 
    StatsResponse, SettingsResponse, RewardLevel, OperationType
)
from database import (
    init_db, save_answer, get_stats, get_settings, 
    update_settings as db_update_settings
)
from generator import generate_multiplication_example
from division import router as division_router

app = FastAPI(title="Math Trainer API")

# CORS для разработки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутер деления
app.include_router(division_router.router)

# Хранилище текущего streak и кэш примеров (в памяти для простоты)
current_streak = 0
example_cache = {}  # example_id -> данные примера


@app.on_event("startup")
async def startup():
    init_db()


@app.get("/api/example")
async def get_example(
    operation: OperationType = Query(default=OperationType.MULTIPLY),
    filters: Optional[List[int]] = Query(default=None)
) -> ExampleResponse:
    """Получить новый пример"""
    
    # Пока деление не реализовано — возвращаем умножение
    if operation == OperationType.DIVIDE:
        # Перенаправляем на заглушку деления
        example = {
            "expression": "35 ÷ 5",
            "correct_answer": 7,
            "options": [4, 5, 6, 7, 8, 9, 10],
            "example_id": "stub-division"
        }
    else:
        example_data = generate_multiplication_example(filters or [])
        example = {
            "expression": example_data["expression"],
            "correct_answer": example_data["correct_answer"],
            "options": example_data["options"],
            "example_id": example_data["example_id"]
        }
        # Сохраняем в кэш для последующей проверки ответа
        example_cache[example_data["example_id"]] = example_data

    return ExampleResponse(**example)


@app.post("/api/answer")
async def submit_answer(answer: AnswerRequest) -> AnswerResponse:
    """Отправить ответ"""
    global current_streak
    
    # Здесь нужно получить правильный ответ из БД или хранилища
    # Для простоты — пока просто считаем, что правильный ответ хранится где-то
    # В реальном приложении нужно хранить текущие примеры в памяти или Redis
    
    # Получаем настройки для определения уровня поощрения
    settings = get_settings()
    reward_levels = settings.get("reward_levels", [])

    # Проверяем ответ через кэш примеров
    cached = example_cache.get(answer.example_id)
    if cached:
        is_correct = answer.selected_answer == cached["correct_answer"]
        correct_answer = cached["correct_answer"]
        # Сохраняем в БД
        save_answer(
            example_id=answer.example_id,
            expression=cached["expression"],
            correct_answer=correct_answer,
            selected_answer=answer.selected_answer,
            is_correct=is_correct,
            time_spent_ms=answer.time_spent_ms,
            timer_enabled=answer.timer_enabled,
            timer_limit_sec=answer.timer_limit_sec,
            factor_1=cached["factor_1"],
            factor_2=cached["factor_2"],
            operation=cached["operation"]
        )
        # Удаляем из кэша
        del example_cache[answer.example_id]
    else:
        is_correct = False
        correct_answer = 0

    # Обновляем streak
    if is_correct:
        current_streak += 1
    else:
        current_streak = 0

    # Определяем уровень поощрения
    reward_level = 0
    for level in sorted(reward_levels, key=lambda x: x["streak_threshold"], reverse=True):
        if current_streak >= level["streak_threshold"]:
            reward_level = level["streak_threshold"]
            break

    return AnswerResponse(
        correct=is_correct,
        correct_answer=correct_answer,
        streak=current_streak,
        reward_level=reward_level
    )


@app.get("/api/stats")
async def get_statistics(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None
) -> StatsResponse:
    """Получить статистику"""
    stats = get_stats(date_from, date_to)
    return StatsResponse(**stats)


@app.get("/api/settings/rewards")
async def get_reward_settings() -> SettingsResponse:
    """Получить настройки поощрений"""
    settings = get_settings()
    return SettingsResponse(
        levels=[RewardLevel(**level) for level in settings.get("reward_levels", [])],
        sound_enabled=settings.get("sound_enabled", True)
    )


@app.put("/api/settings/rewards")
async def update_reward_settings(settings: SettingsResponse):
    """Обновить настройки поощрений"""
    db_update_settings("reward_levels", [level.model_dump() for level in settings.levels])
    db_update_settings("sound_enabled", settings.sound_enabled)
    return {"status": "ok"}


# Статические файлы фронтенда
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")

@app.get("/")
async def read_index():
    return FileResponse(os.path.join(frontend_path, "index.html"))


@app.get("/parent")
async def read_parent():
    return FileResponse(os.path.join(frontend_path, "parent.html"))


# Монтируем статические файлы
app.mount("/", StaticFiles(directory=frontend_path), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)