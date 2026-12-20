"""Декораторы: log_calls, count_calls, retry (ЛР 8) + НОВЫЙ measure_time."""
import functools
import logging
import time
from typing import Callable

logger = logging.getLogger("habit_cli")


def log_calls(func: Callable) -> Callable:
    """Логирует вызов и результат через logger.debug."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        logger.debug("[LOG] %s(args=%s, kwargs=%s) -> %s",
                     func.__name__, args, kwargs, result)
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считает вызовы функции (атрибут call_count)."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        logger.debug("[COUNT] %s: вызов №%d", func.__name__, wrapper.call_count)
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Повторяет вызов до times раз при исключении, затем пробрасывает его."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
                    logger.warning("[RETRY] Попытка %d/%d не удалась: %s",
                                   attempt + 1, times, exc)
            logger.error("[RETRY] Все %d попыток исчерпаны: %s", times, last_exception)
            raise last_exception
        return wrapper
    return decorator


def measure_time(func: Callable) -> Callable:
    """НОВЫЙ декоратор: замеряет время выполнения и пишет в DEBUG."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        logger.debug("[TIME] %s выполнена за %.6f сек", func.__name__, elapsed)
        return result
    return wrapper