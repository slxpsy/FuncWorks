from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol, TypeAlias

Role: TypeAlias = Literal["guest", "student", "instructor", "admin"]
ALL_ROLES: frozenset[Role] = frozenset({"guest", "student", "instructor", "admin"})


@dataclass(frozen=True, slots=True)
class Action:
    """A selectable menu action available to a set of roles."""

    label: str
    roles: frozenset[Role] = ALL_ROLES


@dataclass(frozen=True, slots=True)
class Separator:
    """A visual separator between menu sections."""


@dataclass(frozen=True, slots=True)
class Submenu:
    """A nested menu with its own access roles."""

    label: str
    items: tuple[MenuItem, ...]
    roles: frozenset[Role] = ALL_ROLES


MenuItem: TypeAlias = Action | Submenu | Separator


class RoleGated(Protocol):
    """Structural contract for menu nodes restricted by user role."""

    @property
    def roles(self) -> frozenset[Role]: ...


def allows(item: RoleGated, role: Role) -> bool:
    """Return whether a role can access a role-gated menu node."""
    return role in item.roles
