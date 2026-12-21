"""AttendanceManager: recording who trained (US-18 to US-20, TR-02, first half of AC-3)."""

from datetime import UTC, date, datetime, time
from uuid import UUID, uuid4

import pytest

from shotokai_connect.domain.errors import Conflict, Invalid, NotFound
from shotokai_connect.domain.people import PersonRef
from shotokai_connect.domain.training import (
    Attendance,
    AttendanceCommand,
    CommandKind,
    TrainingSession,
)
from shotokai_connect.managers.attendance import MAX_COMMANDS, AttendanceManager
from shotokai_connect.utilities.security import Caller, Role
from tests.fakes.stores import InMemoryPeople, InMemoryTrainingAccess, RecordingAuditLog

TODAY = date(2027, 1, 14)
NOW = datetime(2027, 1, 14, 20, 45, tzinfo=UTC)


def add_member(person: Caller) -> AttendanceCommand:
    return AttendanceCommand(CommandKind.ADD_MEMBER, person_id=person.person_id)


def remove_member(person: Caller) -> AttendanceCommand:
    return AttendanceCommand(CommandKind.REMOVE_MEMBER, person_id=person.person_id)


def add_guest(name: str, entry_id: UUID | None = None) -> AttendanceCommand:
    return AttendanceCommand(CommandKind.ADD_GUEST, entry_id=entry_id or uuid4(), guest_name=name)


def add_leader(person: Caller) -> AttendanceCommand:
    return AttendanceCommand(CommandKind.ADD_LEADER, person_id=person.person_id)


def remove_leader(person: Caller) -> AttendanceCommand:
    return AttendanceCommand(CommandKind.REMOVE_LEADER, person_id=person.person_id)


def names(people: tuple[PersonRef, ...]) -> list[str]:
    return [person.display_name for person in people]


class Stage:
    def __init__(self) -> None:
        self.people = InMemoryPeople()
        self.training = InMemoryTrainingAccess(self.people)
        self.audit = RecordingAuditLog()
        self.manager = AttendanceManager(
            self.training, self.people, self.audit, today=lambda: TODAY, now=lambda: NOW
        )
        self.marco = self.people.add("Marco Frei", Role.MEMBER, Role.TRAINING_LEADER)
        self.tim = self.people.add("Tim Baumann", Role.MEMBER, Role.ASSISTANT_LEADER)
        self.anna = self.people.add("Anna Keller", Role.MEMBER)
        self.david = self.people.add("David Wyss", Role.MEMBER)
        self.mia = self.people.add("Mia Suter", Role.MEMBER)
        self.nina = self.people.add("Nina Roth", Role.MEMBER, active=False)
        self.session = self.a_session(leaders=(PersonRef(self.marco.person_id, "Marco Frei"),))

    def a_session(self, **changes: object) -> TrainingSession:
        base: dict[str, object] = {
            "id": uuid4(),
            "day": TODAY,
            "start_time": time(19, 0),
            "end_time": time(20, 30),
            "location": "Turnhalle B",
        }
        return self.training.put(TrainingSession(**{**base, **changes}))  # type: ignore[arg-type]

    def record(self, *commands: AttendanceCommand) -> Attendance:
        return self.manager.record(self.marco, self.session.id, list(commands))


@pytest.fixture
def stage() -> Stage:
    return Stage()


# --- the recording sheet


def test_the_sheet_offers_every_active_person_by_name_and_says_who_can_lead(stage: Stage) -> None:
    sheet = stage.manager.sheet(stage.session.id)

    assert [(e.person.display_name, e.can_lead) for e in sheet.roster] == [
        ("Anna Keller", False),
        ("David Wyss", False),
        ("Marco Frei", True),
        ("Mia Suter", False),
        ("Tim Baumann", True),
    ]
    assert sheet.session.id == stage.session.id


def test_before_recording_the_planned_leaders_are_suggested_as_those_who_led(stage: Stage) -> None:
    attendance = stage.manager.sheet(stage.session.id).attendance

    assert names(attendance.led_by) == ["Marco Frei"]
    assert not attendance.recorded
    assert (attendance.members, attendance.guests) == ((), ())


# --- recording


def test_three_members_and_a_guest_are_recorded(stage: Stage) -> None:
    """The first half of acceptance scenario AC-3."""
    attendance = stage.record(
        add_member(stage.anna), add_member(stage.david), add_member(stage.mia), add_guest("Luca")
    )

    assert names(attendance.members) == ["Anna Keller", "David Wyss", "Mia Suter"]
    assert [guest.name for guest in attendance.guests] == ["Luca"]
    assert attendance.present == 4
    assert stage.manager.attendance(stage.session.id) == attendance


def test_recording_notes_who_and_when_and_makes_the_session_held(stage: Stage) -> None:
    attendance = stage.record(add_member(stage.anna))

    assert attendance.recorded_by == PersonRef(stage.marco.person_id, "Marco Frei")
    assert attendance.recorded_at == NOW
    session = stage.training.session(stage.session.id)
    assert session is not None
    assert (session.status, session.present) == ("held", 1)


def test_the_planned_leaders_become_those_who_led_unless_changed(stage: Stage) -> None:
    kept = stage.record(add_member(stage.anna))
    assert names(kept.led_by) == ["Marco Frei"]

    other = stage.a_session(leaders=(PersonRef(stage.marco.person_id, "Marco Frei"),))
    changed = stage.manager.record(
        stage.tim, other.id, [remove_leader(stage.marco), add_leader(stage.tim)]
    )
    assert names(changed.led_by) == ["Tim Baumann"]
    planned = stage.training.session(other.id)
    assert planned is not None
    assert names(planned.leaders) == ["Marco Frei"], "the plan stays as it was"


def test_a_session_nobody_was_planned_for_can_be_recorded_with_who_led(stage: Stage) -> None:
    unplanned = stage.a_session()

    attendance = stage.manager.record(stage.tim, unplanned.id, [add_leader(stage.tim)])

    assert names(attendance.led_by) == ["Tim Baumann"]


def test_whoever_led_is_not_also_a_participant(stage: Stage) -> None:
    """Leading is not counted as a visit (TR-03)."""
    stage.record(add_member(stage.tim), add_member(stage.anna))

    attendance = stage.record(add_leader(stage.tim), add_member(stage.marco))

    assert names(attendance.led_by) == ["Marco Frei", "Tim Baumann"]
    assert names(attendance.members) == ["Anna Keller"]


def test_a_recording_with_no_changes_still_counts_as_recorded(stage: Stage) -> None:
    attendance = stage.record()

    assert attendance.recorded
    assert attendance.present == 0


# --- repeating, merging, correcting


def test_sending_the_same_commands_again_changes_nothing(stage: Stage) -> None:
    luca = uuid4()
    commands = [add_member(stage.anna), add_guest("Luca", luca)]

    first = stage.record(*commands)
    again = stage.record(*commands)

    assert (again.members, again.guests) == (first.members, first.guests)


def test_two_people_recording_the_same_training_are_merged(stage: Stage) -> None:
    stage.manager.record(stage.marco, stage.session.id, [add_member(stage.anna), add_guest("Luca")])

    merged = stage.manager.record(
        stage.tim, stage.session.id, [add_member(stage.anna), add_member(stage.david)]
    )

    assert names(merged.members) == ["Anna Keller", "David Wyss"]
    assert [guest.name for guest in merged.guests] == ["Luca"]
    assert merged.recorded_by is not None
    assert merged.recorded_by.display_name == "Tim Baumann"


def test_entries_are_corrected_afterwards(stage: Stage) -> None:
    luca = uuid4()
    stage.record(add_member(stage.anna), add_member(stage.david), add_guest("Luca", luca))

    corrected = stage.record(
        remove_member(stage.david), AttendanceCommand(CommandKind.REMOVE_GUEST, entry_id=luca)
    )

    assert names(corrected.members) == ["Anna Keller"]
    assert corrected.guests == ()


def test_guest_names_are_trimmed(stage: Stage) -> None:
    assert stage.record(add_guest("  Luca (Schnuppern) ")).guests[0].name == "Luca (Schnuppern)"


def test_every_change_is_recorded_with_who_made_it(stage: Stage) -> None:
    stage.record(add_member(stage.anna), add_guest("Luca"))

    assert stage.audit.actions == ["attendance.add-member", "attendance.add-guest"]
    assert {entry.actor for entry in stage.audit.entries} == {stage.marco.person_id}
    assert {entry.subject for entry in stage.audit.entries} == {stage.session.id}
    assert stage.audit.entries[0].detail == {"person": str(stage.anna.person_id)}
    assert stage.audit.entries[1].detail["guest"] == "Luca"


# --- what is refused


def test_an_unknown_session_is_not_found(stage: Stage) -> None:
    for attempt in (
        lambda: stage.manager.sheet(uuid4()),
        lambda: stage.manager.attendance(uuid4()),
        lambda: stage.manager.record(stage.marco, uuid4(), []),
    ):
        with pytest.raises(NotFound):
            attempt()


def test_a_cancelled_session_cannot_be_recorded(stage: Stage) -> None:
    cancelled = stage.a_session(cancelled=True)

    with pytest.raises(Conflict) as refused:
        stage.manager.record(stage.marco, cancelled.id, [add_member(stage.anna)])

    assert refused.value.code == "session-cancelled"


def test_a_session_that_lies_ahead_cannot_be_recorded(stage: Stage) -> None:
    tomorrow = stage.a_session(day=date(2027, 1, 15))

    with pytest.raises(Conflict) as refused:
        stage.manager.record(stage.marco, tomorrow.id, [add_member(stage.anna)])

    assert refused.value.code == "session-not-started"
    assert not stage.manager.attendance(tomorrow.id).recorded


@pytest.mark.parametrize(
    "command",
    [
        AttendanceCommand(CommandKind.ADD_MEMBER),
        AttendanceCommand(CommandKind.ADD_MEMBER, person_id=uuid4()),
        AttendanceCommand(CommandKind.ADD_LEADER, person_id=uuid4()),
        AttendanceCommand(CommandKind.ADD_GUEST, entry_id=uuid4(), guest_name="  "),
        AttendanceCommand(CommandKind.ADD_GUEST, entry_id=uuid4(), guest_name="x" * 81),
        AttendanceCommand(CommandKind.ADD_GUEST, guest_name="Luca"),
        AttendanceCommand(CommandKind.REMOVE_GUEST),
    ],
    ids=[
        "no person",
        "unknown person",
        "unknown leader",
        "blank guest",
        "long guest",
        "guest no id",
        "no entry",
    ],
)
def test_a_command_that_makes_no_sense_is_refused_and_nothing_is_recorded(
    stage: Stage, command: AttendanceCommand
) -> None:
    with pytest.raises(Invalid):
        stage.record(add_member(stage.anna), command)


def test_someone_who_left_the_club_cannot_be_ticked(stage: Stage) -> None:
    with pytest.raises(Invalid):
        stage.record(add_member(stage.nina))


def test_more_commands_than_any_training_needs_are_refused(stage: Stage) -> None:
    with pytest.raises(Invalid):
        stage.record(*[add_guest(f"Gast {i}") for i in range(MAX_COMMANDS + 1)])
