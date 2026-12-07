from __future__ import annotations

from collections.abc import Iterable

from model import Action, MenuItem, Role, Separator, Submenu, allows


def visible_menu(items: Iterable[MenuItem], role: Role) -> tuple[MenuItem, ...]:
    """Return a filtered immutable menu without hidden or redundant separators."""
    visible: list[MenuItem] = []
    for item in items:
        match item:
            case Action() if allows(item, role):
                visible.append(item)
            case Submenu() if allows(item, role):
                children = visible_menu(item.items, role)
                if children:
                    visible.append(Submenu(item.label, children, item.roles))
            case Separator():
                visible.append(item)
            case _:
                continue

    compact: list[MenuItem] = []
    for item in visible:
        if isinstance(item, Separator) and (
            not compact or isinstance(compact[-1], Separator)
        ):
            continue
        compact.append(item)
    if compact and isinstance(compact[-1], Separator):
        compact.pop()
    return tuple(compact)


def available_actions(items: Iterable[MenuItem], role: Role) -> tuple[tuple[str, ...], ...]:
    """Return accessible action paths in depth-first menu order."""
    paths: list[tuple[str, ...]] = []

    def visit(current: Iterable[MenuItem], parents: tuple[str, ...]) -> None:
        for item in visible_menu(current, role):
            match item:
                case Action(label=label):
                    paths.append((*parents, label))
                case Submenu(label=label, items=children):
                    visit(children, (*parents, label))
                case Separator():
                    continue

    visit(items, ())
    return tuple(paths)


def render_menu(items: Iterable[MenuItem], role: Role) -> str:
    """Render the role-filtered tree as an indented text menu."""
    lines: list[str] = []

    def render(current: Iterable[MenuItem], depth: int) -> None:
        for item in visible_menu(current, role):
            prefix = "  " * depth
            match item:
                case Action(label=label):
                    lines.append(f"{prefix}- {label}")
                case Submenu(label=label, items=children):
                    lines.append(f"{prefix}{label}:")
                    render(children, depth + 1)
                case Separator():
                    lines.append(f"{prefix}------------")

    render(items, 0)
    return "\n".join(lines)
