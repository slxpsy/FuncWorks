"""Closures that keep configuration and state for laboratory work 6."""

from __future__ import annotations

from collections.abc import Callable


def make_counter(start: int = 0) -> Callable[[], int]:
    """Return a stateful closure that increments and returns its value."""
    value = start

    def increment() -> int:
        nonlocal value
        value += 1
        return value

    return increment


def make_converter(scale: float = 1.0, offset: float = 0.0) -> Callable[[float], float]:
    """Capture conversion parameters and return a pure converter."""

    def convert(value: float) -> float:
        return value * scale + offset

    return convert


def make_logger(prefix: str, sink: Callable[[str], None]) -> Callable[[str], None]:
    """Capture a label and output function in a lightweight logger closure."""

    def log(message: str) -> None:
        sink(f"[{prefix}] {message}")

    return log
