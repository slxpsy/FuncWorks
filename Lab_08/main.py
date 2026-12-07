from __future__ import annotations

from menu import available_actions, render_menu
from model import Action, MenuItem, Role, Separator, Submenu

MENU: tuple[MenuItem, ...] = (
    Action("Dashboard"),
    Separator(),
    Submenu(
        "Courses",
        (
            Action("Browse courses", frozenset({"guest", "student", "instructor", "admin"})),
            Action("My enrollments", frozenset({"student", "instructor", "admin"})),
            Action("Manage courses", frozenset({"instructor", "admin"})),
        ),
    ),
    Separator(),
    Submenu(
        "Administration",
        (Action("User management", frozenset({"admin"})),),
        frozenset({"admin"}),
    ),
)


def main() -> None:
    role: Role = "student"
    print(f"Menu for role: {role}")
    print(render_menu(MENU, role))
    print("Available action paths:")
    for path in available_actions(MENU, role):
        print(" / ".join(path))


if __name__ == "__main__":
    main()
