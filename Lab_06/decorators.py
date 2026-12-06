"""Typed higher-order decorators for timing, retries, and conversion caching."""

from __future__ import annotations

import functools
import random
import time
from collections.abc import Callable
from typing import Any, Literal, ParamSpec, Protocol, TypeVar, cast

P = ParamSpec("P")
R = TypeVar("R")
R_co = TypeVar("R_co", covariant=True)
CacheKey = tuple[tuple[Any, ...], tuple[tuple[str, Any], ...]]
CachePredicate = Callable[[tuple[Any, ...], dict[str, Any]], bool]


class CacheWrapper(Protocol[P, R_co]):
    """Callable decorated with explicit cache-management operations."""

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R_co: ...

    cache_clear: Callable[[], None]
    cache_invalidate: Callable[[CachePredicate], int]
    cache_info: Callable[[], tuple[int, int, int]]


class CountedWrapper(Protocol[P, R_co]):
    """Callable decorated with a live call counter and reset operation."""

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R_co: ...

    call_count: Callable[[], int]
    reset_call_count: Callable[[], None]


def timed(
    label: str | None = None,
    *,
    unit: Literal["s", "ms", "us"] = "ms",
    logger: Callable[[str], None] = print,
    clock: Callable[[], float] = time.perf_counter,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Measure a call and log its duration, including when it raises."""
    factor = {"s": 1.0, "ms": 1_000.0, "us": 1_000_000.0}[unit]

    def decorate(func: Callable[P, R]) -> Callable[P, R]:
        name = label or func.__name__

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            started = clock()
            try:
                return func(*args, **kwargs)
            finally:
                elapsed = (clock() - started) * factor
                logger(f"[timed] {name} took {elapsed:.3f} {unit}")

        return wrapper

    return decorate


def retries(
    attempts: int = 3,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
    delay: float = 0.0,
    backoff: float = 1.0,
    jitter: float = 0.0,
    *,
    sleep: Callable[[float], None] = time.sleep,
    logger: Callable[[str], None] = lambda _: None,
    random_value: Callable[[], float] = random.random,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Retry selected failures with injectable waiting and jitter sources."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    if delay < 0 or backoff < 0 or jitter < 0:
        raise ValueError("delay, backoff, and jitter must be non-negative")

    def decorate(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:
                    if attempt == attempts:
                        logger(f"[retries] failed after {attempt} attempts: {error!r}")
                        raise
                    wait = delay * backoff ** (attempt - 1)
                    if jitter:
                        wait += random_value() * jitter
                    logger(f"[retries] attempt {attempt} failed; waiting {wait:.3f}s")
                    sleep(wait)
            raise AssertionError("unreachable retry state")

        return wrapper

    return decorate


def cached(
    *,
    ttl: float | None = None,
    time_fn: Callable[[], float] = time.monotonic,
) -> Callable[[Callable[P, R]], CacheWrapper[P, R]]:
    """Cache results by arguments and expose full and predicate invalidation."""
    if ttl is not None and ttl < 0:
        raise ValueError("ttl must be non-negative or None")

    def decorate(func: Callable[P, R]) -> CacheWrapper[P, R]:
        cache: dict[CacheKey, tuple[float | None, R]] = {}
        hits = 0
        misses = 0

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            nonlocal hits, misses
            key: CacheKey = (args, tuple(sorted(kwargs.items())))
            hash(key)
            now = time_fn()
            if key in cache:
                expiry, value = cache[key]
                if expiry is None or now < expiry:
                    hits += 1
                    return value
                del cache[key]
            misses += 1
            value = func(*args, **kwargs)
            expiry = None if ttl is None else now + ttl
            cache[key] = (expiry, value)
            return value

        def cache_clear() -> None:
            cache.clear()

        def cache_invalidate(predicate: CachePredicate) -> int:
            stale_keys = []
            for key in cache:
                positional, keywords = key
                if predicate(positional, dict(keywords)):
                    stale_keys.append(key)
            for key in stale_keys:
                del cache[key]
            return len(stale_keys)

        def cache_info() -> tuple[int, int, int]:
            return hits, misses, len(cache)

        managed = cast(CacheWrapper[P, R], wrapper)
        managed.cache_clear = cache_clear
        managed.cache_invalidate = cache_invalidate
        managed.cache_info = cache_info
        return managed

    return decorate


def count_calls() -> Callable[[Callable[P, R]], CountedWrapper[P, R]]:
    """Count calls using closure state and expose read/reset callbacks."""

    def decorate(func: Callable[P, R]) -> CountedWrapper[P, R]:
        calls = 0

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            nonlocal calls
            calls += 1
            return func(*args, **kwargs)

        def call_count() -> int:
            return calls

        def reset_call_count() -> None:
            nonlocal calls
            calls = 0

        counted = cast(CountedWrapper[P, R], wrapper)
        counted.call_count = call_count
        counted.reset_call_count = reset_call_count
        return counted

    return decorate
