"""Профилирование через cProfile: топ функций проекта habit-cli."""
import cProfile
import pstats
import sys
from pathlib import Path

# Добавляем корень проекта в путь поиска, чтобы работал импорт src
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.habit_cli import (HabitPipeline, HabitTracker, create_done_filter,
                           create_streak_filter, load_habits)

# Берём данные и увеличиваем их в 2000 раз, чтобы замеры были заметны
habits = load_habits(Path("data/input.json")) * 2000
pipe = HabitPipeline([create_streak_filter(3), create_done_filter(True)])
tracker = HabitTracker(habits)

pr = cProfile.Profile()
pr.enable()
for _ in range(20):
    pipe.process(habits)
    tracker.analyze()
    tracker.stats()
pr.disable()

pr.dump_stats("profiling/habit.prof")
print(f"Профилирование на {len(habits)} привычках, 20 прогонов каждого режима")
print("Топ-15 функций по суммарному времени (cumulative):")
pstats.Stats(pr).sort_stats("cumulative").print_stats(15)