"""Граничные случаи и исключения (часть 4 ЛР 12)."""
import pytest
from src.habit_cli import HabitTracker, create_streak_filter, load_habits


def test_empty_input_returns_empty_result():
    assert create_streak_filter(5)([]) == []


def test_missing_key_uses_default_not_keyerror():
    assert create_streak_filter(1)([{"name": "Без серии"}]) == []


def test_single_element_works():
    assert len(create_streak_filter(5)([{"name": "A", "streak": 5}])) == 1


def test_no_elements_pass_filter(sample_habits):
    assert create_streak_filter(100)(sample_habits) == []


def test_missing_file_raises_filenotfound(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_habits(tmp_path / "nope.json")


def test_invalid_json_raises_valueerror(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError):
        load_habits(path)


def test_stats_empty_no_division_by_zero():
    s = HabitTracker([]).stats()
    assert s["count"] == 0 and s["avg_streak"] == 0.0 and s["completion"] == 0.0