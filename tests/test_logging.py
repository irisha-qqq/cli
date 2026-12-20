"""Тесты логирования (ЛР 11): уровни, файл, --verbose."""
import logging
from src.habit_cli import setup_logging


def _levels(logger):
    return {type(h).__name__: h.level for h in logger.handlers}


def test_verbose_switches_console_level(tmp_path):
    logger = setup_logging(tmp_path / "app.log", verbose=True)
    assert _levels(logger)["StreamHandler"] == logging.DEBUG
    for h in logger.handlers:
        h.close()
    logger = setup_logging(tmp_path / "app.log", verbose=False)
    assert _levels(logger)["StreamHandler"] == logging.INFO
    for h in logger.handlers:
        h.close()


def test_debug_written_to_file(tmp_path):
    log = tmp_path / "app.log"
    logger = setup_logging(log, verbose=False)
    logger.debug("секретное debug-сообщение")
    for h in logger.handlers:
        h.close()
    assert "DEBUG" in log.read_text(encoding="utf-8")