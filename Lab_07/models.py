"""Course data and deterministic ranking for laboratory work 7."""

from __future__ import annotations

from dataclasses import dataclass
from functools import total_ordering
from typing import Any


@dataclass(frozen=True, slots=True)
class Course:
    """An immutable online-course record."""

    title: str
    category: str
    students: int
    rating: float
    price: float


@total_ordering
@dataclass(frozen=True, slots=True, eq=False)
class CourseRank:
    """Rank courses by rating, student count, then title."""

    rating: float
    students: int
    title: str

    def _key(self) -> tuple[float, int, str]:
        return (-self.rating, -self.students, self.title.casefold())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CourseRank):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: Any) -> bool:
        if not isinstance(other, CourseRank):
            return NotImplemented
        return self._key() < other._key()
