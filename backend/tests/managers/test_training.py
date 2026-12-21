"""TrainingManager: planning a half-year and staffing sessions (US-10, US-12 to US-15)."""

from datetime import date, time
from uuid import uuid4

import pytest

from shotokai_connect.domain.errors import Conflict, Invalid, NotFound
from shotokai_connect.domain.training import (
    HalfYear,
    Holiday,
    PlanningRules,
    Slot,
    TrainingSession,
)
from shotokai_connect.managers.training import TrainingManager
from shotokai_connect.utilities.security import Caller, Role
from tests.fakes.stores import (
    InMemoryPeople,
    InMemorySearchAccess,
    InMemoryTrainingAccess,
    RecordingAuditLog,
)

RULES = PlanningRules(
    slots=tuple(Slot(day, time(19, 0), time(20, 30), "Turnhalle A") for day in (0, 1, 3)),
    holidays=(Holiday(date(2027, 3, 29), "Ostermontag"),),
)


class Stage:
    """A manager with in-memory storage and two people to act with."""

    def __init__(self) -> None:
        self.people = InMemoryPeople()
        self.training = InMemoryTrainingAccess(self.people, RULES)
        self.audit = RecordingAuditLog()
        self.manager = TrainingManager(self.training, InMemorySearchAccess(), self.audit)
        self.marco = self.people.add("Marco Frei", Role.MEMBER, Role.TRAINING_LEADER)
        self.eva = self.people.add("Eva Steiner", Role.MEMBER, Role.COMMITTEE)

    def a_session(self, **changes: object) -> TrainingSession:
        base: dict[str, object] = {
            "id": uuid4(),
            "day": date(2027, 1, 18),
            "start_time": time(19, 0),
            "end_time": time(20, 30),
            "location": "Turnhalle A",
        }
        return self.training.put(TrainingSession(**{**base, **changes}))  # type: ignore[arg-type]

    def leaders(self, session: TrainingSession) -> list[str]:
        return [leader.display_name for leader in self.manager.session(session.id).leaders]


@pytest.fixture
def stage() -> Stage:
    return Stage()


# --- planning


def test_the_preview_shows_what_would_be_created_and_stores_nothing(stage: Stage) -> None:
    plan = stage.manager.preview_plan(HalfYear(2027, 1))

    assert len(plan.to_create) == 76
    assert [h.reason for h in plan.holidays] == ["Ostermontag"]
    assert stage.training.sessions == {}


def test_generating_creates_the_sessions_open_and_records_who_did_it(stage: Stage) -> None:
    plan = stage.manager.generate_plan(stage.eva, HalfYear(2027, 1))

    sessions = stage.manager.sessions(date(2027, 1, 1), date(2027, 6, 30))
    assert len(sessions) == len(plan.to_create) == 76
    assert {s.status for s in sessions} == {"open"}
    assert stage.audit.actions == ["plan.generated"]
    assert stage.audit.entries[0].actor == stage.eva.person_id
    assert stage.audit.entries[0].detail == {"year": 2027, "half": 1, "created": 76}


def test_generating_twice_creates_nothing_twice(stage: Stage) -> None:
    stage.manager.generate_plan(stage.eva, HalfYear(2027, 1))

    again = stage.manager.generate_plan(stage.eva, HalfYear(2027, 1))

    assert again.to_create == ()
    assert len(stage.training.sessions) == 76


def test_generating_leaves_staffed_sessions_untouched(stage: Stage) -> None:
    stage.manager.generate_plan(stage.eva, HalfYear(2027, 1))
    first = stage.manager.sessions(date(2027, 1, 4), date(2027, 1, 4))[0]
    stage.manager.take_over(stage.marco, first.id)

    stage.manager.generate_plan(stage.eva, HalfYear(2027, 1))

    assert stage.leaders(first) == ["Marco Frei"]


# --- reading


def test_sessions_come_ordered_by_day(stage: Stage) -> None:
    later = stage.a_session(day=date(2027, 1, 21))
    earlier = stage.a_session(day=date(2027, 1, 19))

    found = stage.manager.sessions(date(2027, 1, 1), date(2027, 1, 31))

    assert [s.id for s in found] == [earlier.id, later.id]


def test_a_period_that_ends_before_it_starts_is_refused(stage: Stage) -> None:
    with pytest.raises(Invalid):
        stage.manager.sessions(date(2027, 2, 1), date(2027, 1, 1))


def test_a_period_of_more_than_a_year_is_refused(stage: Stage) -> None:
    with pytest.raises(Invalid):
        stage.manager.sessions(date(2027, 1, 1), date(2028, 1, 3))


def test_an_unknown_session_is_not_found(stage: Stage) -> None:
    with pytest.raises(NotFound):
        stage.manager.session(uuid4())


# --- staffing


def test_taking_over_an_open_session_staffs_it(stage: Stage) -> None:
    session = stage.a_session()

    taken = stage.manager.take_over(stage.marco, session.id)

    assert taken.status == "staffed"
    assert stage.leaders(session) == ["Marco Frei"]
    assert stage.audit.actions == ["session.leader-added"]


def test_a_second_leader_joins_the_first(stage: Stage) -> None:
    session = stage.a_session()
    stage.manager.take_over(stage.marco, session.id)

    stage.manager.take_over(stage.eva, session.id)

    assert stage.leaders(session) == ["Eva Steiner", "Marco Frei"]


def test_taking_over_twice_changes_and_records_nothing_more(stage: Stage) -> None:
    session = stage.a_session()
    stage.manager.take_over(stage.marco, session.id)

    stage.manager.take_over(stage.marco, session.id)

    assert stage.leaders(session) == ["Marco Frei"]
    assert stage.audit.actions == ["session.leader-added"]


def test_withdrawing_opens_the_session_again(stage: Stage) -> None:
    session = stage.a_session()
    stage.manager.take_over(stage.marco, session.id)

    withdrawn = stage.manager.withdraw(stage.marco, session.id)

    assert withdrawn.status == "open"
    assert stage.audit.actions == ["session.leader-added", "session.leader-removed"]


def test_withdrawing_without_leading_changes_and_records_nothing(stage: Stage) -> None:
    session = stage.a_session()

    stage.manager.withdraw(stage.marco, session.id)

    assert stage.audit.actions == []


@pytest.mark.parametrize(
    ("state", "code"),
    [({"cancelled": True}, "session-cancelled"), ({"held": True}, "session-held")],
)
def test_a_cancelled_or_held_session_cannot_be_staffed(
    stage: Stage, state: dict[str, object], code: str
) -> None:
    session = stage.a_session(**state)

    for change in (stage.manager.take_over, stage.manager.withdraw):
        with pytest.raises(Conflict) as refused:
            change(stage.marco, session.id)
        assert refused.value.code == code


def test_staffing_an_unknown_session_is_not_found(stage: Stage) -> None:
    with pytest.raises(NotFound):
        stage.manager.take_over(Caller(uuid4(), "Niemand", frozenset()), uuid4())


# --- notes


def test_a_note_says_what_a_session_is_about_and_is_recorded(stage: Stage) -> None:
    session = stage.a_session()

    noted = stage.manager.set_note(
        stage.marco, session.id, "  Schwerpunkt: Mae-Geri, Kata Heian Shodan "
    )

    assert noted.note == "Schwerpunkt: Mae-Geri, Kata Heian Shodan"
    assert stage.manager.session(session.id).note == noted.note
    assert stage.audit.actions == ["session.note-changed"]


def test_a_note_can_be_changed_and_taken_away_again(stage: Stage) -> None:
    session = stage.a_session()
    stage.manager.set_note(stage.marco, session.id, "Mae-Geri")

    stage.manager.set_note(stage.marco, session.id, "Kumite")
    assert stage.manager.find_notes("Mae-Geri") == []
    assert [f.session.id for f in stage.manager.find_notes("Kumite")] == [session.id]

    stage.manager.set_note(stage.marco, session.id, " ")
    assert stage.manager.find_notes("Kumite") == []
    assert stage.manager.find_notes("") == []


def test_a_note_has_a_sensible_length(stage: Stage) -> None:
    with pytest.raises(Invalid):
        stage.manager.set_note(stage.marco, stage.a_session().id, "x" * 2001)


def test_a_note_on_an_unknown_session_is_not_found(stage: Stage) -> None:
    with pytest.raises(NotFound):
        stage.manager.set_note(stage.marco, uuid4(), "Mae-Geri")


def test_when_did_we_last_do_it_the_latest_session_comes_first(stage: Stage) -> None:
    older = stage.a_session(day=date(2027, 1, 5))
    newer = stage.a_session(day=date(2027, 1, 12))
    other = stage.a_session(day=date(2027, 1, 14))
    stage.manager.set_note(stage.marco, older.id, "Kihon: Mae Geri, zehnmal pro Seite.")
    stage.manager.set_note(
        stage.marco, newer.id, "Kata Heian Shodan.\n\nZum Schluss Mae-Geri am Partner."
    )
    stage.manager.set_note(stage.marco, other.id, "Kumite: Distanz finden.")

    found = stage.manager.find_notes("maegeri")

    assert [f.session.day for f in found] == [date(2027, 1, 12), date(2027, 1, 5)]
    assert found[0].passage == "Zum Schluss Mae-Geri am Partner."


def test_without_a_search_text_the_latest_notes_come_with_their_beginning(stage: Stage) -> None:
    stage.a_session(day=date(2027, 1, 7))
    older = stage.a_session(day=date(2027, 1, 5))
    newer = stage.a_session(day=date(2027, 1, 12))
    stage.manager.set_note(stage.marco, older.id, "Kihon.")
    stage.manager.set_note(stage.marco, newer.id, "Kata Heian Shodan. Danach Kumite.")

    found = stage.manager.find_notes("")

    assert [(f.session.day.day, f.passage) for f in found] == [
        (12, "Kata Heian Shodan. Danach Kumite."),
        (5, "Kihon."),
    ]


def test_note_search_refuses_an_overlong_text_and_finds_nothing_for_two_letters(
    stage: Stage,
) -> None:
    with pytest.raises(Invalid):
        stage.manager.find_notes("x" * 101)
    assert stage.manager.find_notes("ab") == []
