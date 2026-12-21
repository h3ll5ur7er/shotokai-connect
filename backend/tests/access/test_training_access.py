"""What TrainingAccess promises, checked in memory and on PostgreSQL."""

from datetime import date, time
from uuid import uuid4

from shotokai_connect.domain.training import (
    Holiday,
    PlannedSession,
    PlanningRules,
    Slot,
    TrainingBreak,
    TrainingSession,
)
from shotokai_connect.utilities.security import Role
from tests.access.conftest import Storage

JANUARY = (date(2027, 1, 1), date(2027, 1, 31))


def planned(day: date, start: time = time(19, 0)) -> PlannedSession:
    return PlannedSession(day, start, time(20, 30), "Turnhalle A")


def only(storage: Storage) -> TrainingSession:
    (session,) = storage.training.sessions_between(*JANUARY)
    return session


def test_planning_rules_are_empty_until_saved_and_come_back_as_saved(storage: Storage) -> None:
    rules = PlanningRules(
        slots=(Slot(0, time(19, 0), time(20, 30), "Turnhalle A"),),
        holidays=(Holiday(date(2027, 3, 29), "Ostermontag"),),
        breaks=(TrainingBreak(date(2027, 2, 8), date(2027, 2, 19), "Sportferien"),),
    )
    assert storage.training.planning_rules() == PlanningRules()

    storage.training.save_planning_rules(rules)
    storage.training.save_planning_rules(rules)

    assert storage.training.planning_rules() == rules


def test_planned_sessions_are_stored_open_with_their_origin(storage: Storage) -> None:
    storage.training.add_planned([planned(date(2027, 1, 4))])

    session = only(storage)
    assert (session.day, session.start_time, session.end_time, session.location) == (
        date(2027, 1, 4),
        time(19, 0),
        time(20, 30),
        "Turnhalle A",
    )
    assert (session.status, session.origin, session.leaders) == ("open", "2027-01-04T19:00", ())
    assert storage.training.session(session.id) == session


def test_sessions_come_by_day_then_time_and_only_from_the_period(storage: Storage) -> None:
    storage.training.add_planned(
        [
            planned(date(2027, 2, 1)),
            planned(date(2027, 1, 7)),
            planned(date(2027, 1, 4), time(20, 30)),
            planned(date(2027, 1, 4), time(18, 0)),
            planned(date(2026, 12, 31)),
        ]
    )

    found = storage.training.sessions_between(date(2027, 1, 4), date(2027, 1, 7))

    assert [(s.day.day, s.start_time.hour) for s in found] == [(4, 18), (4, 20), (7, 19)]


def test_origins_cover_exactly_the_period_including_its_last_day(storage: Storage) -> None:
    storage.training.add_planned(
        [planned(date(2026, 12, 31)), planned(date(2027, 1, 4)), planned(date(2027, 1, 31))]
    )

    assert storage.training.origins_between(*JANUARY) == {"2027-01-04T19:00", "2027-01-31T19:00"}


def test_an_unknown_session_is_none(storage: Storage) -> None:
    assert storage.training.session(uuid4()) is None


def test_leaders_are_added_once_listed_by_name_and_removed(storage: Storage) -> None:
    marco = storage.people.add("Marco Frei", Role.TRAINING_LEADER)
    eva = storage.people.add("Eva Steiner", Role.COMMITTEE)
    storage.training.add_planned([planned(date(2027, 1, 4))])
    session = only(storage)

    storage.training.add_leader(session.id, marco.person_id)
    storage.training.add_leader(session.id, marco.person_id)
    storage.training.add_leader(session.id, eva.person_id)

    staffed = storage.training.session(session.id)
    assert staffed is not None
    assert [leader.display_name for leader in staffed.leaders] == ["Eva Steiner", "Marco Frei"]
    assert staffed.status == "staffed"

    storage.training.remove_leader(session.id, marco.person_id)
    storage.training.remove_leader(session.id, marco.person_id)

    assert [leader.display_name for leader in only(storage).leaders] == ["Eva Steiner"]
