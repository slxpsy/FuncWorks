"""Demonstrate variant 12: cache a pure data conversion."""

from __future__ import annotations

from closures import make_converter
from decorators import cached, count_calls, timed


def _convert_celsius(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    converter = make_converter(9 / 5, 32)
    return converter(celsius)


cached_fahrenheit = cached(ttl=60.0)(_convert_celsius)
fahrenheit = timed("convert Celsius to Fahrenheit", unit="ms")(cached_fahrenheit)
counted_fahrenheit = count_calls()(fahrenheit)


def main() -> None:
    print(f"0 °C -> {counted_fahrenheit(0):.1f} °F")
    print(f"20 °C -> {counted_fahrenheit(20):.1f} °F")
    print(f"0 °C again -> {counted_fahrenheit(0):.1f} °F")
    print(f"Calls: {counted_fahrenheit.call_count()}")
    hits, misses, size = cached_fahrenheit.cache_info()
    print(f"Cache hits: {hits}, misses: {misses}, entries: {size}")
    removed = cached_fahrenheit.cache_invalidate(lambda args, _: args == (0,))
    print(f"Invalidated entries: {removed}")
    cached_fahrenheit.cache_clear()
    print("Cache cleared")


if __name__ == "__main__":
    main()
