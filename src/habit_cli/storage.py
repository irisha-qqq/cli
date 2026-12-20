"""Чтение/запись данных через pathlib с логированием и валидацией."""
import json
import logging
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger("habit_cli")
Habit = Dict[str, Any]


def load_habits(path: Path) -> List[Habit]:
    """Загружает список привычек из JSON. FileNotFoundError / ValueError."""
    text = Path(path).read_text(encoding="utf-8")
    if not text.strip():
        logger.warning("Файл пуст: %s", path)
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        logger.error("Невалидный JSON в %s: %s", path, exc)
        raise ValueError(f"Невалидный JSON: {exc}") from exc
    if not isinstance(data, list) or not all(isinstance(h, dict) for h in data):
        logger.error("Ожидался список объектов в %s", path)
        raise ValueError("Ожидался список объектов (list[dict])")
    logger.info("Загружено привычек: %d", len(data))
    return data


def save_habits(habits: List[Habit], path: Path) -> None:
    """Сохраняет привычки в JSON (UTF-8, отступы)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(habits, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("Сохранено привычек: %d -> %s", len(habits), path)