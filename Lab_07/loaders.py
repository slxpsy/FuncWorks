"""Polymorphic JSON, CSV, path, stream, and collection course loaders."""

from __future__ import annotations

import csv
import json
from collections.abc import Mapping
from functools import singledispatch
from io import StringIO, TextIOBase
from operator import itemgetter
from pathlib import Path
from typing import Any

from models import Course


def _course_from_record(record: Mapping[str, Any]) -> Course:
    """Validate and normalize a mapping into an immutable course record."""
    raw_title, raw_category, raw_students, raw_rating, raw_price = itemgetter(
        "title", "category", "students", "rating", "price"
    )(record)
    title = str(raw_title).strip()
    category = str(raw_category).strip()
    students = int(raw_students)
    rating = float(raw_rating)
    price = float(raw_price)
    if not title or not category:
        raise ValueError("title and category must be non-empty")
    if students < 0 or not 0.0 <= rating <= 5.0 or price < 0.0:
        raise ValueError("students, rating, or price is outside its valid range")
    return Course(title, category, students, rating, price)


def _records_from_text(text: str, file_format: str | None) -> list[Course]:
    """Parse JSON or CSV text according to an explicit or inferred format."""
    stripped = text.lstrip()
    chosen = (file_format or ("json" if stripped.startswith(("[", "{")) else "csv"))
    if chosen == "json":
        raw: Any = json.loads(text)
        if isinstance(raw, dict):
            raw = raw.get("courses", [raw])
        if not isinstance(raw, list):
            raise ValueError("JSON input must contain a course object or list")
        records = raw
    elif chosen == "csv":
        records = list(csv.DictReader(StringIO(text)))
    else:
        raise ValueError("format must be 'json' or 'csv'")
    if any(not isinstance(record, Mapping) for record in records):
        raise ValueError("each course record must be an object")
    return [_course_from_record(record) for record in records]


@singledispatch
def load_courses(source: object, file_format: str | None = None) -> list[Course]:
    """Load courses from JSON/CSV text, a path, a text stream, or records."""
    raise TypeError(f"unsupported course source: {type(source).__name__}")


@load_courses.register
def _(source: str, file_format: str | None = None) -> list[Course]:
    """Parse serialized JSON/CSV content or a path supplied as text."""
    if file_format is not None or source.lstrip().startswith(("[", "{")):
        return _records_from_text(source, file_format)
    path = Path(source)
    if path.exists():
        return load_courses(path, file_format)
    return _records_from_text(source, file_format)


@load_courses.register
def _(source: Path, file_format: str | None = None) -> list[Course]:
    """Read JSON or CSV from a file path."""
    text = source.read_text(encoding="utf-8")
    inferred = file_format or source.suffix.lower().lstrip(".") or None
    return _records_from_text(text, inferred)


@load_courses.register
def _(source: TextIOBase, file_format: str | None = None) -> list[Course]:
    """Read a text stream and infer its format from its name or contents."""
    text = source.read()
    filename = getattr(source, "name", "")
    inferred = file_format or Path(str(filename)).suffix.lower().lstrip(".") or None
    return _records_from_text(text, inferred)


@load_courses.register(list)
def _(source: list[object], file_format: str | None = None) -> list[Course]:
    """Normalize an already loaded list of courses or course mappings."""
    del file_format
    return _normalize_records(source)


@load_courses.register(tuple)
def _(source: tuple[object, ...], file_format: str | None = None) -> list[Course]:
    """Normalize a tuple of courses or course mappings."""
    del file_format
    return _normalize_records(source)


def _normalize_records(source: list[object] | tuple[object, ...]) -> list[Course]:
    """Convert a collection of raw records to validated course models."""
    output: list[Course] = []
    for item in source:
        if isinstance(item, Course):
            output.append(item)
        elif isinstance(item, Mapping):
            output.append(_course_from_record(item))
        else:
            raise ValueError("course lists must contain Course objects or mappings")
    return output
