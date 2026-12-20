"""Фабрики-замыкания: фильтры привычек и конвейер (ЛР 8)."""
import logging
from typing import Any, Callable, Dict, List

logger = logging.getLogger("habit_cli")
Habit = Dict[str, Any]
HabitFilter = Callable[[List[Habit]], List[Habit]]


def create_streak_filter(min_streak: int) -> HabitFilter:
    """Оставляет привычки с текущей серией >= min_streak."""
    def streak_filter(habits: List[Habit]) -> List[Habit]:
        return [h for h in habits if h.get("streak", 0) >= min_streak]
    streak_filter.__name__ = f"streak_filter(>={min_streak})"
    return streak_filter


def create_category_filter(category: str) -> HabitFilter:
    """Оставляет привычки заданной категории (без учёта регистра/пробелов)."""
    def category_filter(habits: List[Habit]) -> List[Habit]:
        wanted = category.strip().lower()
        return [h for h in habits if h.get("category", "").strip().lower() == wanted]
    category_filter.__name__ = f"category_filter('{category}')"
    return category_filter


def create_done_filter(done: bool = True) -> HabitFilter:
    """Оставляет привычки, выполненные (или не выполненные) сегодня."""
    def done_filter(habits: List[Habit]) -> List[Habit]:
        return [h for h in habits if bool(h.get("done_today", False)) is done]
    done_filter.__name__ = f"done_filter({done})"
    return done_filter


def create_pipeline(filters: List[HabitFilter]) -> HabitFilter:
    """Возвращает функцию, применяющую фильтры слева направо."""
    def pipeline(habits: List[Habit]) -> List[Habit]:
        result = habits
        for f in filters:
            result = f(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline