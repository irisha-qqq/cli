"""Тесты декораторов (часть 2 ЛР 12), включая functools.wraps."""
import logging
import pytest
from src.habit_cli import count_calls, log_calls, measure_time, retry


class _Collector(logging.Handler):
    def __init__(self):
        super().__init__(level=logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append(record)


def test_log_calls_returns_result_and_logs_debug():
    logger = logging.getLogger("habit_cli")
    old_level = logger.level
    logger.setLevel(logging.DEBUG)
    collector = _Collector()
    logger.addHandler(collector)
    try:
        @log_calls
        def add(a, b):
            return a + b
        assert add(2, 3) == 5
        assert any(r.levelno == logging.DEBUG and "add" in r.getMessage()
                   for r in collector.records)
    finally:
        logger.removeHandler(collector)
        logger.setLevel(old_level)


def test_count_calls_increments():
    @count_calls
    def ping():
        return "pong"
    ping(); ping(); ping()
    assert ping.call_count == 3


def test_count_calls_independent_per_function():
    @count_calls
    def a(): return 1
    @count_calls
    def b(): return 2
    a(); a(); b()
    assert (a.call_count, b.call_count) == (2, 1)


def test_retry_succeeds_after_failures():
    attempts = {"n": 0}
    @retry(times=3)
    def flaky():
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise ConnectionError("сеть упала")
        return "ok"
    assert flaky() == "ok" and attempts["n"] == 3


def test_retry_raises_after_all_attempts():
    @retry(times=2)
    def always_fail():
        raise ValueError("всегда падает")
    with pytest.raises(ValueError):
        always_fail()


def test_wraps_preserves_metadata():
    @log_calls
    def documented(x):
        """Документация функции."""
        return x
    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Документация функции."


def test_measure_time_returns_result():
    @measure_time
    def double(x):
        return x * 2
    assert double(4) == 8