from __future__ import annotations

import pytest

from menu import available_actions, render_menu, visible_menu
from model import Action, MenuItem, Separator, Submenu

MENU: tuple[MenuItem, ...] = (
    Action("Home"),
    Separator(),
    Submenu(
        "Courses",
        (
            Action("Browse"),
            Action("Enroll", frozenset({"student", "admin"})),
            Action("Edit", frozenset({"instructor", "admin"})),
            Submenu("Advanced", (Action("Review", frozenset({"instructor"})),)),
        ),
    ),
    Separator(),
    Submenu("Admin", (Action("Users", frozenset({"admin"})),), frozenset({"admin"})),
)


def test_visible_menu_filters_roles_and_keeps_structure_immutable() -> None:
    filtered = visible_menu(MENU, "student")
    assert isinstance(filtered[0], Action)
    assert isinstance(filtered[1], Separator)
    assert isinstance(filtered[2], Submenu)
    assert [item.label for item in filtered[2].items if isinstance(item, Action)] == [
        "Browse",
        "Enroll",
    ]
    assert len(MENU) == 5


def test_available_actions_returns_nested_paths_for_student() -> None:
    assert available_actions(MENU, "student") == (
        ("Home",),
        ("Courses", "Browse"),
        ("Courses", "Enroll"),
    )


def test_instructor_and_admin_see_their_actions() -> None:
    instructor_paths = available_actions(MENU, "instructor")
    assert ("Courses", "Edit") in instructor_paths
    assert ("Courses", "Advanced", "Review") in instructor_paths
    admin_paths = available_actions(MENU, "admin")
    assert ("Admin", "Users") in admin_paths
    assert ("Courses", "Enroll") in admin_paths


def test_render_menu_has_indentation_and_no_hidden_items() -> None:
    rendered = render_menu(MENU, "guest")
    assert rendered == "- Home\n------------\nCourses:\n  - Browse"
    assert "Edit" not in rendered
    assert "Admin" not in rendered


def test_hidden_submenu_and_edge_separators_are_removed() -> None:
    items: tuple[MenuItem, ...] = (
        Separator(),
        Submenu("Restricted", (Action("Only admin", frozenset({"admin"})),), frozenset({"admin"})),
        Separator(),
        Action("Public"),
        Separator(),
    )
    assert render_menu(items, "guest") == "- Public"


def test_nodes_are_frozen() -> None:
    action = Action("Home")
    with pytest.raises(AttributeError):
        action.label = "Changed"  # type: ignore[misc]
