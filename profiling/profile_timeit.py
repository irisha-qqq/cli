"""Профилирование через timeit: режимы, функции и эффект оптимизации."""
import sys
import timeit
from pathlib import Path

# Добавляем корень проекта в путь поиска, чтобы работал импорт src
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.habit_cli import (HabitPipeline, HabitTracker, create_done_filter,
                           create_streak_filter, load_habits)

habits = load_habits(Path("data/input.json")) * 2000
tracker = HabitTracker(habits)
pipe = HabitPipeline([create_streak_filter(3), create_done_filter(True)])
streak_filter = create_streak_filter(3)


def naive_analyze(hs):
    """Наивная группировка: отдельный проход по данным на каждую категорию."""
    categories = {h.get("category", "") for h in hs}
    return {c: sum(1 for h in hs if h.get("category", "") == c) for c in categories}


print(f"Данных: {len(habits)} привычек")

print("\n=== Сравнение режимов (20 прогонов каждый) ===")
for name, fn in [("process", lambda: pipe.process(habits)),
                 ("analyze", tracker.analyze),
                 ("stats", tracker.stats)]:
    t = timeit.timeit(fn, number=20)
    print(f"{name:10s}: {t:.4f} сек")

print("\n=== Замер отдельных функций ===")
t1 = timeit.timeit(lambda: streak_filter(habits), number=200)
t2 = timeit.timeit(tracker.analyze, number=20)
print(f"streak_filter, 200 вызовов: {t1:.4f} сек")
print(f"analyze, 20 вызовов:        {t2:.4f} сек")

print("\n=== Эффект оптимизации группировки ===")
t_naive = timeit.timeit(lambda: naive_analyze(habits), number=20)
t_fast = timeit.timeit(tracker.analyze, number=20)
print(f"naive_analyze O(n*k): {t_naive:.4f} сек")
print(f"analyze O(n):         {t_fast:.4f} сек")
print(f"Ускорение: {t_naive / t_fast:.1f}x")