"""Derived values of the domain types."""

from datetime import date, time
from uuid import uuid4

from shotokai_connect.domain.people import PersonRef
from shotokai_connect.domain.training import PlannedSession, SessionStatus, TrainingSession


def session(**changes: object) -> TrainingSession:
    base: dict[str, object] = {
        "id": uuid4(),
        "day": date(2027, 1, 14),
        "start_time": time(19, 0),
        "end_time": time(20, 30),
        "location": "Turnhalle A",
    }
    return TrainingSession(**{**base, **changes})  # type: ignore[arg-type]


LEADER = (PersonRef(uuid4(), "Marco Frei"),)


def test_a_session_without_a_leader_is_open() -> None:
    assert session().status is SessionStatus.OPEN


def test_a_session_with_a_leader_is_staffed() -> None:
    assert session(leaders=LEADER).status is SessionStatus.STAFFED


def test_a_held_session_is_held_whether_or_not_a_leader_was_planned() -> None:
    assert session(held=True).status is SessionStatus.HELD
    assert session(held=True, leaders=LEADER).status is SessionStatus.HELD


def test_cancelled_wins_over_everything() -> None:
    assert session(cancelled=True, held=True, leaders=LEADER).status is SessionStatus.CANCELLED


def test_the_origin_names_day_and_start_time() -> None:
    planned = PlannedSession(date(2027, 1, 4), time(19, 0), time(20, 30), "Turnhalle A")

    assert planned.origin == "2027-01-04T19:00"
