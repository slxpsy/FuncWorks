"""Functional pipelines and ranking operations for online course records."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from functools import partial, reduce
from operator import attrgetter, methodcaller
from typing import Any, TypeVar, cast

from models import Course, CourseRank

T = TypeVar("T")


def pipeline(value: T, *functions: Callable[[Any], Any]) -> Any:
    """Apply a sequence of functions from left to right using reduce."""
    return reduce(lambda current, function: function(current), functions, value)


def normalize_courses(records: Iterable[Course | dict[str, Any]]) -> list[Course]:
    """Normalize text fields while preserving immutable course records."""
    output: list[Course] = []
    strip = methodcaller("strip")
    for record in records:
        if isinstance(record, Course):
            course = record
        else:
            course = Course(
                str(record["title"]),
                str(record["category"]),
                int(record["students"]),
                float(record["rating"]),
                float(record["price"]),
            )
        output.append(
            Course(
                strip(course.title),
                strip(course.category),
                course.students,
                course.rating,
                course.price,
            )
        )
    return output


def filter_by_rating(courses: Iterable[Course], minimum: float) -> list[Course]:
    """Keep courses whose rating reaches ``minimum``."""
    return [course for course in courses if course.rating >= minimum]


def rank_courses(courses: Iterable[Course]) -> list[Course]:
    """Order by rating descending, students descending, and title ascending."""
    course_fields = attrgetter("rating", "students", "title")
    prepared = normalize_courses(courses)

    def rank_key(course: Course) -> CourseRank:
        return CourseRank(*course_fields(course))

    return sorted(
        prepared,
        key=rank_key,
    )


def top_courses(courses: Sequence[Course], count: int) -> list[Course]:
    """Return the first ``count`` courses, rejecting negative limits."""
    if count < 0:
        raise ValueError("count must be non-negative")
    return list(courses[:count])


def build_course_ranking(
    records: Iterable[Course | dict[str, Any]], minimum_rating: float, count: int
) -> list[Course]:
    """Run normalization, rating filtering, ordering, and Top-N as a pipeline."""
    result = pipeline(
        list(records),
        normalize_courses,
        partial(filter_by_rating, minimum=minimum_rating),
        rank_courses,
        partial(top_courses, count=count),
    )
    return cast(list[Course], result)
