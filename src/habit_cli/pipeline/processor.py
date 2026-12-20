"""Класс-конвейер HabitPipeline (ЛР 8): последовательная обработка + логи."""
import logging
from typing import Iterator, List

from ..decorators.tools import measure_time
from ..factories.transformers import Habit, HabitFilter

logger = logging.getLogger("habit_cli")


class HabitPipeline:
    """Применяет список фильтров к привычкам последовательно."""

    def __init__(self, filters: List[HabitFilter]) -> None:
        self._filters = list(filters)

    @measure_time
    def process(self, habits: List[Habit]) -> List[Habit]:
        """Применяет все фильтры слева направо, логирует каждый шаг."""
        current = list(habits)
        for f in self._filters:
            name = getattr(f, "__name__", str(f))
            current = f(current)
            logger.debug("[%s] осталось привычек: %d", name, len(current))
        logger.debug("[FINAL] итог: %d привычек", len(current))
        return current

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self) -> Iterator[HabitFilter]:
        return iter(self._filters)