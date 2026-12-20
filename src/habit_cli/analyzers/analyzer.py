"""Класс-анализатор HabitTracker: магия, инкапсуляция, @classmethod (ЛР 7, 9)."""
import logging
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List

from ..decorators.tools import measure_time
from ..storage import load_habits, save_habits

logger = logging.getLogger("habit_cli")
Habit = Dict[str, Any]


class HabitTracker:
    """Доска привычек: хранит список, применяет фильтры, ведёт историю."""

    def __init__(self, habits: List[Habit]) -> None:
        self._habits = list(habits)
        self._history: List[str] = []

    @classmethod
    def from_json(cls, path: Path) -> "HabitTracker":
        """Альтернативный конструктор №1: из JSON-файла."""
        return cls(load_habits(path))

    @classmethod
    def from_names(cls, names: List[str], category: str = "общее") -> "HabitTracker":
        """Альтернативный конструктор №2: из списка названий (новые привычки)."""
        return cls([{"name": n, "category": category, "streak": 0,
                     "done_today": False, "days_done": 0, "days_total": 0}
                    for n in names])

    def __call__(self, filter_func: Callable) -> None:
        """Применяет фильтр, мутирует объект, обновляет историю."""
        self._habits = filter_func(self._habits)
        name = getattr(filter_func, "__name__", str(filter_func))
        self._history.append(name)
        logger.debug("Применён %s, осталось: %d", name, len(self._habits))

    def __len__(self) -> int:
        return len(self._habits)

    def __iter__(self) -> Iterator[Habit]:
        return iter(self._habits)

    def __str__(self) -> str:
        lines = [f"  - {h.get('name', '?')} (серия: {h.get('streak', 0)}, "
                 f"{h.get('category', '?')})" for h in self._habits[:3]]
        result = "Трекер привычек:\n" + "\n".join(lines)
        if len(self._habits) > 3:
            result += f"\n  ... и ещё {len(self._habits) - 3}"
        return result

    def history(self) -> List[str]:
        """Возвращает копию истории применённых фильтров."""
        return list(self._history)

    @property
    def habits(self) -> List[Habit]:
        """Копия внутреннего списка (инкапсуляция)."""
        return list(self._habits)

    @measure_time
    def analyze(self) -> Dict[str, int]:
        """Группировка по категориям за один проход O(n) — оптимизация."""
        groups: Dict[str, int] = {}
        for h in self._habits:
            cat = h.get("category", "без категории").strip() or "без категории"
            groups[cat] = groups.get(cat, 0) + 1
        logger.debug("Категорий: %d", len(groups))
        return groups

    @measure_time
    def stats(self) -> Dict[str, float]:
        """Сводная статистика; пустые данные -> нули (без деления на ноль)."""
        n = len(self._habits)
        if n == 0:
            logger.warning("Статистика по пустым данным")
            return {"count": 0, "avg_streak": 0.0, "completion": 0.0, "done_today": 0}
        total_done = sum(h.get("days_done", 0) for h in self._habits)
        total_all = sum(h.get("days_total", 0) for h in self._habits)
        return {
            "count": n,
            "avg_streak": sum(h.get("streak", 0) for h in self._habits) / n,
            "completion": total_done / total_all if total_all else 0.0,
            "done_today": sum(1 for h in self._habits if h.get("done_today")),
        }

    def to_json(self, path: Path) -> None:
        """Сохраняет текущее состояние в JSON."""
        save_habits(self._habits, path)