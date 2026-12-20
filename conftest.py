"""Общие фикстуры pytest (ЛР 12)."""
import pytest


@pytest.fixture
def sample_habits():
    """Свежий набор привычек для каждого теста."""
    return [
        {"name": "Зарядка", "category": "здоровье", "streak": 5,
         "done_today": True, "days_done": 12, "days_total": 14},
        {"name": "Чтение", "category": "саморазвитие", "streak": 3,
         "done_today": False, "days_done": 8, "days_total": 14},
        {"name": "Медитация", "category": "здоровье", "streak": 7,
         "done_today": True, "days_done": 13, "days_total": 14},
        {"name": "Английский", "category": "саморазвитие", "streak": 0,
         "done_today": False, "days_done": 4, "days_total": 14},
    ]