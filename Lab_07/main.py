"""Demonstrate the course-ranking pipeline for variant 12."""

from __future__ import annotations

from functools import partial

from core import build_course_ranking, filter_by_rating, normalize_courses, pipeline, rank_courses
from loaders import load_courses


SAMPLE_COURSES = [
    {"title": " Python Foundations ", "category": "Programming", "students": 1200, "rating": 4.8, "price": 25},
    {"title": "Data Analysis", "category": "Data", "students": 2500, "rating": 4.9, "price": 40},
    {"title": "Web APIs", "category": "Programming", "students": 900, "rating": 4.7, "price": 35},
    {"title": "Intro to SQL", "category": "Data", "students": 3300, "rating": 4.6, "price": 20},
]


def main() -> None:
    courses = load_courses(SAMPLE_COURSES)
    ranking = build_course_ranking(courses, minimum_rating=4.7, count=3)
    print("Top online courses:")
    for position, course in enumerate(ranking, start=1):
        print(f"{position}. {course.title} - {course.rating:.1f}/5, {course.students} students")

    stages = (
        normalize_courses,
        partial(filter_by_rating, minimum=4.7),
        rank_courses,
    )
    print(f"Pipeline stages: {len(stages)}")
    print(f"Courses selected: {len(pipeline(courses, *stages))}")


if __name__ == "__main__":
    main()
