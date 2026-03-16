import random
import uuid
from typing import List


def generate_multiplication_example(filters: List[int]) -> dict:
    """Генератор примеров умножения"""
    
    # Если фильтры не заданы — используем все числа от 3 до 9
    available_numbers = filters if filters else list(range(3, 10))
    second_numbers = list(range(3, 10))
    
    # Выбираем первое число из фильтров
    factor_1 = random.choice(available_numbers)
    
    # Второе число — любое от 3 до 9
    factor_2 = random.choice(second_numbers)
    
    # Иногда меняем местами для разнообразия
    if random.choice([True, False]):
        factor_1, factor_2 = factor_2, factor_1
    
    correct_answer = factor_1 * factor_2
    
    # Генерируем неправильные ответы
    options = generate_options(correct_answer)
    
    return {
        "expression": f"{factor_1} × {factor_2}",
        "correct_answer": correct_answer,
        "options": options,
        "example_id": str(uuid.uuid4()),
        "factor_1": factor_1,
        "factor_2": factor_2,
        "operation": "multiply"
    }


def generate_options(correct_answer: int) -> List[int]:
    """Генерация 7 вариантов ответа (1 правильный + 6 неправильных)"""
    
    # Неправильные ответы: правильный ±1, ±2, ±3
    wrong_offsets = [-3, -2, -1, 1, 2, 3]
    wrong_answers = []
    
    for offset in wrong_offsets:
        wrong = correct_answer + offset
        if wrong > 0:
            wrong_answers.append(wrong)
        else:
            # Если получилось <= 0, заменяем на случайное положительное число
            wrong_answers.append(random.randint(3, 81))
    
    # Собираем все варианты и перемешиваем
    all_options = [correct_answer] + wrong_answers
    random.shuffle(all_options)
    
    return all_options
