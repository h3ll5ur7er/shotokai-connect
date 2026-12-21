"""What Identities promises, checked in memory and on PostgreSQL."""

from uuid import uuid4

from shotokai_connect.utilities.security import Role
from tests.access.conftest import Storage


def test_a_caller_carries_name_and_combined_roles(storage: Storage) -> None:
    eva = storage.people.add("Eva Steiner", Role.MEMBER, Role.COMMITTEE)

    assert storage.identities.caller(eva.person_id) == eva
    assert eva.roles == {Role.MEMBER, Role.COMMITTEE}


def test_a_person_without_roles_is_a_caller_without_roles(storage: Storage) -> None:
    guest = storage.people.add("Luca Brunner")

    found = storage.identities.caller(guest.person_id)

    assert found is not None
    assert found.roles == frozenset()


def test_unknown_and_inactive_people_cannot_call(storage: Storage) -> None:
    left = storage.people.add("Nina Roth", Role.MEMBER, active=False)

    assert storage.identities.caller(left.person_id) is None
    assert storage.identities.caller(uuid4()) is None


def test_callers_lists_active_people_by_name(storage: Storage) -> None:
    storage.people.add("Marco Frei", Role.TRAINING_LEADER)
    storage.people.add("Nina Roth", Role.MEMBER, active=False)
    storage.people.add("Anna Keller", Role.MEMBER)

    assert [c.display_name for c in storage.identities.callers()] == ["Anna Keller", "Marco Frei"]
