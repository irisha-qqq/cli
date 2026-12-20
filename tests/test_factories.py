"""Тесты фабрик (часть 1 ЛР 12): фикстура + параметризация."""
import pytest
from src.habit_cli import (create_category_filter, create_done_filter,
                           create_pipeline, create_streak_filter)


def test_streak_filter_leaves_long_streaks(sample_habits):
    assert len(create_streak_filter(5)(sample_habits)) == 2


@pytest.mark.parametrize("threshold, expected", [(0, 4), (3, 3), (5, 2), (7, 1), (8, 0)])
def test_streak_filter_boundary(sample_habits, threshold, expected):
    assert len(create_streak_filter(threshold)(sample_habits)) == expected


def test_category_filter_ignores_case_and_spaces(sample_habits):
    sample_habits[0]["category"] = " Здоровье "
    assert len(create_category_filter("здоровье")(sample_habits)) == 2


def test_done_filter_splits_by_today(sample_habits):
    assert len(create_done_filter(True)(sample_habits)) == 2
    assert len(create_done_filter(False)(sample_habits)) == 2


def test_empty_input_returns_empty():
    assert create_streak_filter(5)([]) == []


def test_factories_are_independent(sample_habits):
    f5, f7 = create_streak_filter(5), create_streak_filter(7)
    assert len(f5(sample_habits)) == 2 and len(f7(sample_habits)) == 1


def test_pipeline_applies_left_to_right():
    order = []
    def f1(hs): order.append("f1"); return hs
    def f2(hs): order.append("f2"); return hs
    create_pipeline([f1, f2])([])
    assert order == ["f1", "f2"]