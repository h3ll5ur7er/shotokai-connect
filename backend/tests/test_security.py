"""The policy: which role may do what (docs/Roles-and-permissions.md)."""

from uuid import uuid4

import pytest

from shotokai_connect.domain.errors import Forbidden
from shotokai_connect.utilities.security import (
    POLICY,
    Caller,
    Permission,
    Role,
    authorize,
    permissions_of,
)


def caller(*roles: Role) -> Caller:
    return Caller(uuid4(), "Test", frozenset(roles))


def test_every_permission_has_a_policy_entry() -> None:
    assert set(POLICY) == set(Permission)


def test_a_member_reads_but_does_not_change() -> None:
    assert permissions_of([Role.MEMBER]) == {
        Permission.CALENDAR_READ,
        Permission.ATTENDANCE_READ,
        Permission.WIKI_READ,
    }


def test_the_technical_commission_keeps_the_glossary_and_has_no_training_rights() -> None:
    beyond_a_member = permissions_of([Role.TECHNICAL_COMMISSION]) - permissions_of([Role.MEMBER])

    assert beyond_a_member == {Permission.GLOSSARY_WRITE}


def test_training_leaders_keep_the_glossary_too_but_assistants_do_not() -> None:
    assert Permission.GLOSSARY_WRITE in permissions_of([Role.TRAINING_LEADER])
    assert Permission.GLOSSARY_WRITE not in permissions_of([Role.ASSISTANT_LEADER])


def test_roles_combine() -> None:
    combined = permissions_of([Role.MEMBER, Role.TRAINING_LEADER, Role.COMMITTEE])

    assert {
        Permission.SESSION_LEAD,
        Permission.ATTENDANCE_RECORD,
        Permission.PLAN_GENERATE,
    } <= combined


def test_the_committee_edits_attendance_only_if_also_leader() -> None:
    assert Permission.ATTENDANCE_RECORD not in permissions_of([Role.COMMITTEE])
    assert Permission.ATTENDANCE_RECORD in permissions_of([Role.COMMITTEE, Role.TRAINING_LEADER])


def test_authorize_passes_silently_or_refuses() -> None:
    authorize(caller(Role.MEMBER), Permission.CALENDAR_READ)

    with pytest.raises(Forbidden):
        authorize(caller(Role.MEMBER), Permission.SESSION_LEAD)
