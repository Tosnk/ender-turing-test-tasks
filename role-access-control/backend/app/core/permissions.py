"""Single source of truth for role -> permission rules.

Every authorization check in the API goes through ROLE_PERMISSIONS. Changing what a
role may do is a one-line change here (plus its test).
"""

from enum import StrEnum
from typing import Protocol


class Role(StrEnum):
    admin = "admin"
    manager = "manager"
    member = "member"


class Permission(StrEnum):
    users_read = "users:read"
    users_manage = "users:manage"
    metrics_read = "metrics:read"
    items_manage_all = "items:manage_all"
    admin_utils = "admin:utils"


# Anything not granted here is denied. Own profile, own password, own items and
# self-delete only need an authenticated, active user.
ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.admin: frozenset(Permission),
    Role.manager: frozenset({Permission.users_read, Permission.metrics_read}),
    Role.member: frozenset(),
}


class _HasRole(Protocol):
    role: Role


def has_permission(user: _HasRole, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS[Role(user.role)]


def is_self_protected(user: _HasRole) -> bool:
    """Users who manage access cannot demote, deactivate or delete themselves.

    This guarantees at least one active admin always remains.
    """
    return has_permission(user, Permission.users_manage)
