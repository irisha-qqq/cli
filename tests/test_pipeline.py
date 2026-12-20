"""Тесты конвейера (часть 3 ЛР 12)."""
from src.habit_cli import HabitPipeline, create_done_filter, create_streak_filter


def test_process_applies_filters_sequentially(sample_habits):
    pipe = HabitPipeline([create_streak_filter(3), create_done_filter(True)])
    assert [h["name"] for h in pipe.process(sample_habits)] == ["Зарядка", "Медитация"]


def test_len_counts_filters():
    assert len(HabitPipeline([create_streak_filter(1), create_done_filter()])) == 2


def test_iter_yields_filters():
    filters = [create_streak_filter(1), create_done_filter()]
    assert list(HabitPipeline(filters)) == filters


def test_empty_pipeline_returns_copy(sample_habits):
    result = HabitPipeline([]).process(sample_habits)
    assert result == sample_habits and result is not sample_habits