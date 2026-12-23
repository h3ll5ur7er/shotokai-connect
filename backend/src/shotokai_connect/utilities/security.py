"""Security: who is calling, and may they do this.

The policy below is the one place that says which role may do what. It follows the
permission matrix of the specification (docs/Roles-and-permissions.md). Where the
specification is undecided, the entry is marked as a working assumption.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol
from uuid import UUID

from shotokai_connect.domain.errors import Forbidden


class Role(StrEnum):
    MEMBER = "member"
    TRAINING_LEADER = "training-leader"
    ASSISTANT_LEADER = "assistant-leader"
    COMMITTEE = "committee"
    TECHNICAL_COMMISSION = "technical-commission"
    ADMINISTRATION = "administration"


class Permission(StrEnum):
    CALENDAR_READ = "calendar.read"
    SESSION_LEAD = "session.lead"
    NOTES_WRITE = "notes.write"
    PLAN_GENERATE = "plan.generate"
    ATTENDANCE_READ = "attendance.read"
    ATTENDANCE_RECORD = "attendance.record"
    WIKI_READ = "wiki.read"
    GLOSSARY_WRITE = "glossary.write"


_EVERYONE = frozenset(Role)
_LEADERS = frozenset({Role.TRAINING_LEADER, Role.ASSISTANT_LEADER})

POLICY: Mapping[Permission, frozenset[Role]] = {
    Permission.CALENDAR_READ: _EVERYONE,
    # Working assumption (SKS-2): leaders and assistants may enter themselves.
    Permission.SESSION_LEAD: _LEADERS | {Role.COMMITTEE},
    # Working assumption: whoever may lead may write what a training is about.
    Permission.NOTES_WRITE: _LEADERS,
    # Working assumption (SKS-3): the committee generates a half-year.
    Permission.PLAN_GENERATE: frozenset({Role.COMMITTEE, Role.ADMINISTRATION}),
    Permission.ATTENDANCE_READ: _EVERYONE,
    # Working assumption (SKS-2): every leader and assistant on site may record.
    Permission.ATTENDANCE_RECORD: _LEADERS,
    Permission.WIKI_READ: _EVERYONE,
    # Working assumption (SKS-65): those who answer for technique keep the terms.
    Permission.GLOSSARY_WRITE: frozenset({Role.TECHNICAL_COMMISSION, Role.TRAINING_LEADER}),
}


def permissions_of(roles: Iterable[Role]) -> frozenset[Permission]:
    """Roles combine: a person may do what any of their roles may do."""
    held = frozenset(roles)
    return frozenset(permission for permission, allowed in POLICY.items() if allowed & held)


@dataclass(frozen=True)
class Caller:
    """The person a request acts for. Only Security creates callers."""

    person_id: UUID
    display_name: str
    roles: frozenset[Role]

    @property
    def permissions(self) -> frozenset[Permission]:
        return permissions_of(self.roles)


def authorize(caller: Caller, permission: Permission) -> None:
    if permission not in caller.permissions:
        raise Forbidden(f"{permission} is not granted")


class Identities(Protocol):
    """Where Security looks up the people who can sign in, with their roles."""

    def caller(self, person_id: UUID) -> Caller | None: ...

    def callers(self) -> list[Caller]: ...
