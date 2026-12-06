from __future__ import annotations

import json
from functools import partial
from io import StringIO
from pathlib import Path

import pytest

from core import (
    build_course_ranking,
    filter_by_rating,
    normalize_courses,
    pipeline,
    rank_courses,
    top_courses,
)
from loaders import load_courses
from models import Course, CourseRank

COURSE_ROWS = [
    {"title": "  Python  ", "category": " Programming ", "students": "100", "rating": "4.8", "price": "30"},
    {"title": "Data", "category": "Data", "students": "500", "rating": "4.8", "price": "20"},
    {"title": "Algorithms", "category": "Programming", "students": "900", "rating": "4.9", "price": "45"},
    {"title": "Low rated", "category": "Other", "students": "2000", "rating": "3.9", "price": "10"},
]


def test_pipeline_normalizes_filters_ranks_and_limits() -> None:
    result = build_course_ranking(COURSE_ROWS, minimum_rating=4.0, count=2)
    assert [course.title for course in result] == ["Algorithms", "Data"]
    assert result[0].category == "Programming"


def test_pipeline_uses_reduce_and_partial_stages() -> None:
    courses = load_courses(COURSE_ROWS)
    stages = (
        normalize_courses,
        partial(filter_by_rating, minimum=4.0),
        rank_courses,
        partial(top_courses, count=1),
    )
    assert pipeline(courses, *stages)[0].title == "Algorithms"


def test_loads_json_text_and_mapping_json() -> None:
    serialized = json.dumps(COURSE_ROWS)
    assert load_courses(serialized) == load_courses(COURSE_ROWS)
    wrapped = json.dumps({"courses": COURSE_ROWS[:1]})
    assert len(load_courses(wrapped)) == 1


def test_loads_csv_text_and_stream() -> None:
    csv_text = "title,category,students,rating,price\nPython,Programming,100,4.8,30\n"
    assert load_courses(csv_text, "csv")[0].title == "Python"
    assert load_courses(StringIO(csv_text), "csv")[0].students == 100


def test_loads_json_and_csv_paths(tmp_path: Path) -> None:
    json_path = tmp_path / "courses.json"
    json_path.write_text(json.dumps(COURSE_ROWS[:1]), encoding="utf-8")
    csv_path = tmp_path / "courses.csv"
    csv_path.write_text(
        "title,category,students,rating,price\nSQL,Data,200,4.7,15\n",
        encoding="utf-8",
    )
    assert load_courses(json_path)[0].title == "Python"
    assert load_courses(str(csv_path))[0].title == "SQL"


def test_validates_course_data_and_unsupported_sources() -> None:
    with pytest.raises(ValueError, match="valid range"):
        load_courses([{"title": "Bad", "category": "X", "students": -1, "rating": 7, "price": -1}])
    with pytest.raises(TypeError, match="unsupported"):
        load_courses(42)
    with pytest.raises(ValueError, match="count"):
        top_courses([], -1)


def test_course_rank_orders_and_returns_not_implemented_for_other_types() -> None:
    assert CourseRank(4.9, 100, "B") < CourseRank(4.8, 500, "A")
    assert CourseRank(4.8, 500, "A") < CourseRank(4.8, 500, "B")
    assert CourseRank(4.8, 500, "A") == CourseRank(4.8, 500, "A")
    assert CourseRank(4.8, 500, "A").__lt__(object()) is NotImplemented
    assert CourseRank(4.8, 500, "A").__eq__(object()) is NotImplemented


def test_rank_courses_returns_immutable_course_models() -> None:
    ranked = rank_courses(load_courses(COURSE_ROWS))
    assert isinstance(ranked[0], Course)
    assert [course.title for course in ranked] == ["Algorithms", "Data", "Python", "Low rated"]
    with pytest.raises(AttributeError):
        ranked[0].title = "changed"  # type: ignore[misc]
