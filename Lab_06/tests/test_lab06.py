from __future__ import annotations

import pytest

from closures import make_converter, make_counter
from decorators import cached, count_calls, retries, timed


def test_closures_capture_state_and_conversion_parameters() -> None:
    counter = make_counter(4)
    assert [counter(), counter(), counter()] == [5, 6, 7]
    assert make_converter(2.0, 3.0)(5.0) == 13.0


def test_timed_preserves_metadata_and_logs_injected_duration() -> None:
    ticks = iter([1.0, 1.012345])
    messages: list[str] = []

    @timed("square", logger=messages.append, clock=lambda: next(ticks))
    def square(value: int) -> int:
        """Return a square."""
        return value * value

    assert square(4) == 16
    assert square.__name__ == "square"
    assert square.__doc__ == "Return a square."
    assert square.__wrapped__(3) == 9  # type: ignore[attr-defined]
    assert "12.345 ms" in messages[0]


def test_timed_logs_even_when_function_raises() -> None:
    ticks = iter([0.0, 0.5])
    messages: list[str] = []

    @timed(logger=messages.append, clock=lambda: next(ticks))
    def fail() -> None:
        raise RuntimeError("failed")

    with pytest.raises(RuntimeError, match="failed"):
        fail()
    assert len(messages) == 1


def test_retries_injects_sleep_and_returns_after_success() -> None:
    attempts = 0
    waits: list[float] = []

    @retries(attempts=3, delay=0.1, backoff=2, sleep=waits.append)
    def sometimes_fails() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise TimeoutError("temporary")
        return "ok"

    assert sometimes_fails() == "ok"
    assert attempts == 3
    assert waits == [0.1, 0.2]


def test_retries_raises_after_last_attempt_and_validates_count() -> None:
    calls = 0

    @retries(attempts=2, sleep=lambda _: None)
    def always_fails() -> None:
        nonlocal calls
        calls += 1
        raise ValueError("invalid")

    with pytest.raises(ValueError, match="invalid"):
        always_fails()
    assert calls == 2
    with pytest.raises(ValueError, match="attempts"):
        retries(attempts=0)


def test_cached_hit_expiry_and_invalidation() -> None:
    now = 10.0
    calls = 0

    @count_calls()
    @cached(ttl=2.0, time_fn=lambda: now)
    def convert(value: int, *, offset: int = 0) -> int:
        nonlocal calls
        calls += 1
        return value * 2 + offset

    assert convert(3, offset=1) == 7
    assert convert(3, offset=1) == 7
    assert calls == 1
    assert convert.call_count() == 2
    assert convert.cache_info() == (1, 1, 1)
    removed = convert.cache_invalidate(lambda args, kwargs: args == (3,) and kwargs["offset"] == 1)
    assert removed == 1
    assert convert(3, offset=1) == 7
    assert calls == 2
    assert convert.cache_info() == (1, 2, 1)
    now += 3.0
    assert convert(3, offset=1) == 7
    assert calls == 3
    assert convert.cache_info() == (1, 3, 1)
    convert.cache_clear()
    assert convert(3, offset=1) == 7
    assert calls == 4


def test_cached_does_not_store_failed_calls_and_checks_hashability() -> None:
    calls = 0

    @cached()
    def parse(value: object) -> str:
        nonlocal calls
        calls += 1
        if value == "bad":
            raise ValueError("bad input")
        return str(value)

    with pytest.raises(ValueError):
        parse("bad")
    with pytest.raises(ValueError):
        parse("bad")
    assert calls == 2
    with pytest.raises(TypeError):
        parse([])


def test_count_calls_can_reset() -> None:
    @count_calls()
    def identity(value: str) -> str:
        return value

    assert identity("x") == "x"
    assert identity.call_count() == 1
    identity.reset_call_count()
    assert identity.call_count() == 0
