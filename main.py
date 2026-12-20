"""CLI-точка входа трекера привычек (логика — в пакете src/habit_cli)."""
import argparse
import sys
from pathlib import Path

from src.habit_cli import (
    HabitPipeline, HabitTracker, create_category_filter, create_done_filter,
    create_streak_filter, load_habits, save_habits, setup_logging,
)

EXIT_OK, EXIT_FILE, EXIT_FORMAT, EXIT_EMPTY = 0, 1, 2, 3


def build_parser() -> argparse.ArgumentParser:
    """Собирает argparse с обязательными аргументами и режимами."""
    p = argparse.ArgumentParser(
        prog="habit-cli", description="Трекер привычек: фильтрация, анализ, статистика")
    p.add_argument("-i", "--input", type=Path, required=True, help="входной JSON")
    p.add_argument("-o", "--output", type=Path, help="выходной JSON (для mode=process)")
    p.add_argument("--mode", choices=("process", "analyze", "stats"),
                   required=True, help="режим работы")
    p.add_argument("--min-streak", type=int, default=0, help="минимальная серия дней")
    p.add_argument("--category", default="", help="категория привычек")
    p.add_argument("--done", action="store_true", help="только выполненные сегодня")
    p.add_argument("-v", "--verbose", action="store_true", help="DEBUG в консоли")
    return p


def main(argv=None) -> int:
    """Запускает режим; возвращает код выхода 0/1/2/3."""
    args = build_parser().parse_args(argv)
    logger = setup_logging(Path("data/app.log"), verbose=args.verbose)
    logger.debug("Аргументы запуска: %s", vars(args))
    try:
        habits = load_habits(args.input)
    except FileNotFoundError:
        logger.error("Файл не найден: %s", args.input)
        return EXIT_FILE
    except ValueError as exc:
        logger.error("%s", exc)
        return EXIT_FORMAT
    if not habits:
        logger.warning("Входные данные пусты")
        return EXIT_EMPTY

    if args.mode == "process":
        if not args.output:
            logger.error("Для mode=process нужен --output")
            return EXIT_FORMAT
        filters = [create_streak_filter(args.min_streak)]
        if args.category:
            filters.append(create_category_filter(args.category))
        if args.done:
            filters.append(create_done_filter(True))
        result = HabitPipeline(filters).process(habits)
        logger.info("Отобрано привычек: %d из %d", len(result), len(habits))
        save_habits(result, args.output)
    elif args.mode == "analyze":
        for cat, count in HabitTracker(habits).analyze().items():
            logger.info("Категория '%s': %d привычек", cat, count)
    else:
        s = HabitTracker(habits).stats()
        logger.info("Всего: %d | средняя серия: %.2f | выполнение: %.1f%% | сегодня: %d",
                    s["count"], s["avg_streak"], s["completion"] * 100, s["done_today"])
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())