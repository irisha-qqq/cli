"""Тесты класса-анализатора (часть 3 ЛР 12)."""
import json
from src.habit_cli import HabitTracker, create_streak_filter


def test_len_counts_habits(sample_habits):
    assert len(HabitTracker(sample_habits)) == 4


def test_call_applies_filter_and_updates_history(sample_habits):
    tracker = HabitTracker(sample_habits)
    tracker(create_streak_filter(5))
    assert len(tracker) == 2
    assert tracker.history() == ["streak_filter(>=5)"]


def test_str_is_pretty_not_memory_address(sample_habits):
    text = str(HabitTracker(sample_habits))
    assert "Зарядка" in text and "object at 0x" not in text


def test_iter_yields_habits(sample_habits):
    assert [h["name"] for h in HabitTracker(sample_habits)][0] == "Зарядка"


def test_from_json_classmethod(tmp_path, sample_habits):
    path = tmp_path / "h.json"
    path.write_text(json.dumps(sample_habits, ensure_ascii=False), encoding="utf-8")
    assert len(HabitTracker.from_json(path)) == 4


def test_from_names_classmethod():
    tracker = HabitTracker.from_names(["Бег", "Йога"], category="спорт")
    assert len(tracker) == 2 and tracker.habits[0]["category"] == "спорт"


def test_analyze_groups_by_category(sample_habits):
    assert HabitTracker(sample_habits).analyze() == {"здоровье": 2, "саморазвитие": 2}


def test_habits_property_returns_copy(sample_habits):
    tracker = HabitTracker(sample_habits)
    tracker.habits.append({"name": "X"})
    assert len(tracker) == 4