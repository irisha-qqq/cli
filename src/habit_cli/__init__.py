"""habit-cli — трекер привычек (итоговый проект, 1 семестр)."""
from .logger import setup_logging
from .storage import load_habits, save_habits
from .factories.transformers import (
    create_streak_filter, create_category_filter, create_done_filter, create_pipeline,
)
from .decorators.tools import log_calls, count_calls, retry, measure_time
from .analyzers.analyzer import HabitTracker
from .pipeline.processor import HabitPipeline

__version__ = "1.0.0"
__all__ = [
    "setup_logging", "load_habits", "save_habits",
    "create_streak_filter", "create_category_filter", "create_done_filter", "create_pipeline",
    "log_calls", "count_calls", "retry", "measure_time",
    "HabitTracker", "HabitPipeline", "__version__",
]