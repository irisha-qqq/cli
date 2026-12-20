"""Настройка логирования (ЛР 11: dictConfig + ротация, консоль + файл)."""
import logging
import logging.config
from pathlib import Path


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает логгер habit_cli: консоль (INFO/DEBUG) + файл (всё)."""
    log_file = Path(log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {"std": {
            "format": "[%(asctime)s] [%(levelname)s] %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S"}},
        "handlers": {
            "console": {"class": "logging.StreamHandler",
                        "level": "DEBUG" if verbose else "INFO",
                        "formatter": "std", "stream": "ext://sys.stdout"},
            "file": {"class": "logging.handlers.RotatingFileHandler",
                     "level": "DEBUG", "formatter": "std",
                     "filename": str(log_file), "mode": "a",
                     "maxBytes": 1_000_000, "backupCount": 5, "encoding": "utf-8"},
        },
        "loggers": {"habit_cli": {"level": "DEBUG",
                                  "handlers": ["console", "file"], "propagate": False}},
    })
    return logging.getLogger("habit_cli")