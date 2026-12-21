"""AttendanceManager: recording who trained.

Each public method is one use case and one unit of work. Attendance arrives as
commands, one per change, each safe to repeat: a phone with bad reception can send
them again, and two people recording the same training are merged, not overwritten.
"""

from collections.abc import Callable, Sequence
from datetime import date, datetime
from uuid import UUID

from shotokai_connect.access.ports import TrainingAccess
from shotokai_connect.domain.errors import Conflict, Invalid, NotFound
from shotokai_connect.domain.people import PersonRef
from shotokai_connect.domain.training import (
    Attendance,
    AttendanceCommand,
    CommandKind,
    RecordingSheet,
    RosterEntry,
    TrainingSession,
)
from shotokai_connect.utilities.audit import AuditLog
from shotokai_connect.utilities.security import Caller, Identities, Permission

MAX_COMMANDS = 200
MAX_GUEST_NAME = 80


class AttendanceManager:
    def __init__(
        self,
        training: TrainingAccess,
        identities: Identities,
        audit: AuditLog,
        today: Callable[[], date],
        now: Callable[[], datetime],
    ) -> None:
        self._training = training
        self._identities = identities
        self._audit = audit
        self._today = today
        self._now = now

    def sheet(self, session_id: UUID) -> RecordingSheet:
        """What a client needs to record: the session, the roster, and the list so far."""
        session = self._session(session_id)
        roster = tuple(
            RosterEntry(person=_ref(caller), can_lead=Permission.SESSION_LEAD in caller.permissions)
            for caller in self._identities.callers()
        )
        return RecordingSheet(session, roster, self._shown(session))

    def attendance(self, session_id: UUID) -> Attendance:
        """Who was at the session."""
        return self._shown(self._session(session_id))

    def record(
        self, caller: Caller, session_id: UUID, commands: Sequence[AttendanceCommand]
    ) -> Attendance:
        """Applies the changes and notes that the session was held.

        The first recording takes the planned leaders as those who led; the
        commands can then correct that.
        """
        session = self._session(session_id)
        if session.cancelled:
            raise Conflict("session-cancelled", "A cancelled session has no attendance")
        if session.day > self._today():
            raise Conflict("session-not-started", "Attendance is recorded on the day or after")
        if len(commands) > MAX_COMMANDS:
            raise Invalid(f"At most {MAX_COMMANDS} changes at once")
        checked = [self._checked(command) for command in commands]

        if not self._training.attendance(session_id).recorded:
            for leader in session.leaders:
                self._training.add_actual_leader(session_id, leader.id)
        for command in checked:
            self._apply(session_id, command)
            self._audit.record(
                caller.person_id, f"attendance.{command.kind}", session_id, _detail(command)
            )
        self._training.mark_recorded(session_id, caller.person_id, self._now())
        return self._training.attendance(session_id)

    # --- inner workings

    def _session(self, session_id: UUID) -> TrainingSession:
        session = self._training.session(session_id)
        if session is None:
            raise NotFound("No such session")
        return session

    def _shown(self, session: TrainingSession) -> Attendance:
        """Until attendance is recorded, the planned leaders stand in for those who led."""
        attendance = self._training.attendance(session.id)
        if attendance.recorded:
            return attendance
        return Attendance(session.id, led_by=session.leaders)

    def _checked(self, command: AttendanceCommand) -> AttendanceCommand:
        """The command with its text tidied, or Invalid if it cannot be applied."""
        if command.kind in (CommandKind.ADD_GUEST, CommandKind.REMOVE_GUEST):
            if command.entry_id is None:
                raise Invalid("A guest entry needs an id")
            if command.kind is CommandKind.REMOVE_GUEST:
                return command
            name = (command.guest_name or "").strip()
            if not name or len(name) > MAX_GUEST_NAME:
                raise Invalid(f"A guest needs a name of at most {MAX_GUEST_NAME} characters")
            return AttendanceCommand(command.kind, entry_id=command.entry_id, guest_name=name)

        if command.person_id is None:
            raise Invalid("This change needs a person")
        adding = command.kind in (CommandKind.ADD_MEMBER, CommandKind.ADD_LEADER)
        if adding and self._identities.caller(command.person_id) is None:
            raise Invalid("No such active person")
        return command

    def _apply(self, session_id: UUID, command: AttendanceCommand) -> None:
        training = self._training
        match command:
            case AttendanceCommand(CommandKind.ADD_MEMBER, person_id=UUID() as person):
                # Whoever led is not also a participant (TR-03).
                led = {leader.id for leader in training.attendance(session_id).led_by}
                if person not in led:
                    training.add_participant(session_id, person)
            case AttendanceCommand(CommandKind.REMOVE_MEMBER, person_id=UUID() as person):
                training.remove_participant(session_id, person)
            case AttendanceCommand(CommandKind.ADD_LEADER, person_id=UUID() as person):
                training.remove_participant(session_id, person)
                training.add_actual_leader(session_id, person)
            case AttendanceCommand(CommandKind.REMOVE_LEADER, person_id=UUID() as person):
                training.remove_actual_leader(session_id, person)
            case AttendanceCommand(
                CommandKind.ADD_GUEST, entry_id=UUID() as entry, guest_name=str() as name
            ):
                training.add_guest(session_id, entry, name)
            case AttendanceCommand(CommandKind.REMOVE_GUEST, entry_id=UUID() as entry):
                training.remove_guest(session_id, entry)


def _ref(caller: Caller) -> PersonRef:
    return PersonRef(caller.person_id, caller.display_name)


def _detail(command: AttendanceCommand) -> dict[str, object]:
    if command.person_id is not None:
        return {"person": str(command.person_id)}
    detail: dict[str, object] = {"entry": str(command.entry_id)}
    if command.guest_name is not None:
        detail["guest"] = command.guest_name
    return detail
