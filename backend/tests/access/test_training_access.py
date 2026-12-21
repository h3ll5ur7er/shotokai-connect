"""What TrainingAccess promises, checked in memory and on PostgreSQL."""

from datetime import UTC, date, datetime, time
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


# --- notes


def test_a_note_is_stored_with_its_session(storage: Storage) -> None:
    storage.training.add_planned([planned(date(2027, 1, 4))])
    session = only(storage)
    assert session.note == ""

    storage.training.set_note(session.id, "Schwerpunkt: Mae-Geri")

    assert only(storage).note == "Schwerpunkt: Mae-Geri"


def test_sessions_with_notes_come_latest_first_up_to_the_limit(storage: Storage) -> None:
    storage.training.add_planned(
        [planned(date(2027, 1, 4)), planned(date(2027, 1, 5)), planned(date(2027, 1, 7))]
    )
    first, second, third = storage.training.sessions_between(*JANUARY)
    storage.training.set_note(first.id, "erste")
    storage.training.set_note(third.id, "dritte")

    assert [s.note for s in storage.training.sessions_with_notes(10)] == ["dritte", "erste"]
    assert [s.note for s in storage.training.sessions_with_notes(1)] == ["dritte"]
    assert [s.day.day for s in storage.training.sessions_by_id({first.id, second.id})] == [5, 4]
    assert storage.training.sessions_by_id(set()) == []


# --- attendance

RECORDED_AT = datetime(2027, 1, 4, 20, 45, tzinfo=UTC)


def test_nothing_is_recorded_until_something_is(storage: Storage) -> None:
    storage.training.add_planned([planned(date(2027, 1, 4))])
    session = only(storage)

    attendance = storage.training.attendance(session.id)

    assert (attendance.led_by, attendance.members, attendance.guests) == ((), (), ())
    assert not attendance.recorded
    assert session.present is None
    assert not storage.training.attendance(uuid4()).recorded


def test_participants_guests_and_leaders_are_kept_apart_each_by_name(storage: Storage) -> None:
    marco = storage.people.add("Marco Frei", Role.TRAINING_LEADER)
    mia = storage.people.add("Mia Suter", Role.MEMBER)
    anna = storage.people.add("Anna Keller", Role.MEMBER)
    storage.training.add_planned([planned(date(2027, 1, 4))])
    session = only(storage)
    zoe, luca = uuid4(), uuid4()

    storage.training.add_actual_leader(session.id, marco.person_id)
    storage.training.add_participant(session.id, mia.person_id)
    storage.training.add_participant(session.id, anna.person_id)
    storage.training.add_guest(session.id, zoe, "Zoe")
    storage.training.add_guest(session.id, luca, "Luca")
    storage.training.mark_recorded(session.id, marco.person_id, RECORDED_AT)

    attendance = storage.training.attendance(session.id)
    assert [p.display_name for p in attendance.led_by] == ["Marco Frei"]
    assert [p.display_name for p in attendance.members] == ["Anna Keller", "Mia Suter"]
    assert [(g.id, g.name) for g in attendance.guests] == [(luca, "Luca"), (zoe, "Zoe")]
    assert attendance.recorded_by is not None
    assert attendance.recorded_by.display_name == "Marco Frei"
    assert attendance.recorded_at == RECORDED_AT
    assert attendance.present == 4


def test_recording_holds_the_session_and_counts_who_took_part(storage: Storage) -> None:
    marco = storage.people.add("Marco Frei", Role.TRAINING_LEADER)
    anna = storage.people.add("Anna Keller", Role.MEMBER)
    storage.training.add_planned([planned(date(2027, 1, 4))])
    session = only(storage)

    storage.training.add_actual_leader(session.id, marco.person_id)
    storage.training.add_participant(session.id, anna.person_id)
    storage.training.add_guest(session.id, uuid4(), "Luca")
    storage.training.mark_recorded(session.id, marco.person_id, RECORDED_AT)

    recorded = only(storage)
    assert (recorded.status, recorded.present) == ("held", 2)


def test_every_attendance_change_is_safe_to_repeat(storage: Storage) -> None:
    marco = storage.people.add("Marco Frei", Role.TRAINING_LEADER)
    anna = storage.people.add("Anna Keller", Role.MEMBER)
    storage.training.add_planned([planned(date(2027, 1, 4))])
    session = only(storage)
    luca = uuid4()

    for _ in range(2):
        storage.training.add_participant(session.id, anna.person_id)
        storage.training.add_guest(session.id, luca, "Luca")
        storage.training.add_actual_leader(session.id, marco.person_id)
    storage.training.add_guest(session.id, luca, "Luca, anders geschrieben")

    attendance = storage.training.attendance(session.id)
    assert len(attendance.members) == len(attendance.led_by) == 1
    assert [g.name for g in attendance.guests] == ["Luca"]

    for _ in range(2):
        storage.training.remove_participant(session.id, anna.person_id)
        storage.training.remove_guest(session.id, luca)
        storage.training.remove_actual_leader(session.id, marco.person_id)

    emptied = storage.training.attendance(session.id)
    assert (emptied.led_by, emptied.members, emptied.guests) == ((), (), ())
