"""TrainingAccess on PostgreSQL."""

from collections.abc import Collection, Iterable, Sequence
from datetime import date, datetime, time
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import ColumnElement, delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from shotokai_connect.domain.people import PersonRef
from shotokai_connect.domain.training import (
    Attendance,
    Guest,
    Holiday,
    PlannedSession,
    PlanningRules,
    Slot,
    TrainingBreak,
    TrainingSession,
)
from shotokai_connect.schema import (
    AttendanceEntryRow,
    AttendanceLeaderRow,
    PersonRow,
    SessionLeaderRow,
    SettingRow,
    TrainingSessionRow,
)

_RULES_KEY = "training.planning-rules"


class SqlTrainingAccess:
    def __init__(self, db: Session) -> None:
        self._db = db

    def planning_rules(self) -> PlanningRules:
        row = self._db.get(SettingRow, _RULES_KEY)
        return rules_from_document(row.value) if row else PlanningRules()

    def save_planning_rules(self, rules: PlanningRules) -> None:
        self._db.merge(SettingRow(key=_RULES_KEY, value=_document_from_rules(rules)))

    def sessions_between(self, first_day: date, last_day: date) -> list[TrainingSession]:
        rows = self._db.scalars(
            select(TrainingSessionRow)
            .where(TrainingSessionRow.day.between(first_day, last_day))
            .order_by(TrainingSessionRow.day, TrainingSessionRow.start_time)
        )
        return [_session_from_row(row) for row in rows]

    def session(self, session_id: UUID) -> TrainingSession | None:
        row = self._db.get(TrainingSessionRow, session_id, populate_existing=True)
        return _session_from_row(row) if row else None

    def origins_between(self, first_day: date, last_day: date) -> frozenset[str]:
        origins = self._db.scalars(
            select(TrainingSessionRow.origin).where(
                TrainingSessionRow.origin.between(first_day.isoformat(), f"{last_day}T99")
            )
        )
        return frozenset(origin for origin in origins if origin)

    def add_planned(self, planned: Sequence[PlannedSession]) -> None:
        self._db.add_all(
            TrainingSessionRow(
                day=p.day,
                start_time=p.start_time,
                end_time=p.end_time,
                location=p.location,
                origin=p.origin,
            )
            for p in planned
        )
        self._db.flush()

    def add_leader(self, session_id: UUID, person_id: UUID) -> None:
        self._db.execute(
            insert(SessionLeaderRow)
            .values(session_id=session_id, person_id=person_id)
            .on_conflict_do_nothing()
        )

    def remove_leader(self, session_id: UUID, person_id: UUID) -> None:
        self._db.execute(
            delete(SessionLeaderRow).where(
                SessionLeaderRow.session_id == session_id,
                SessionLeaderRow.person_id == person_id,
            )
        )

    # --- notes

    def set_note(self, session_id: UUID, note: str) -> None:
        self._db.execute(
            update(TrainingSessionRow).where(TrainingSessionRow.id == session_id).values(note=note)
        )

    def sessions_by_id(self, ids: Collection[UUID]) -> list[TrainingSession]:
        return self._latest_first(TrainingSessionRow.id.in_(ids))

    def sessions_with_notes(self, limit: int) -> list[TrainingSession]:
        return self._latest_first(TrainingSessionRow.note != "", limit=limit)

    def _latest_first(
        self, condition: ColumnElement[bool], limit: int | None = None
    ) -> list[TrainingSession]:
        rows = self._db.scalars(
            select(TrainingSessionRow)
            .where(condition)
            .order_by(TrainingSessionRow.day.desc(), TrainingSessionRow.start_time.desc())
            .limit(limit)
            .execution_options(populate_existing=True)
        )
        return [_session_from_row(row) for row in rows]

    # --- attendance

    def attendance(self, session_id: UUID) -> Attendance:
        row = self._db.get(TrainingSessionRow, session_id, populate_existing=True)
        if row is None:
            return Attendance(session_id)
        return Attendance(
            session_id=session_id,
            led_by=_by_name(leader.person for leader in row.led_by),
            members=_by_name(entry.person for entry in row.entries if entry.person),
            guests=tuple(
                sorted(
                    (Guest(e.id, e.guest_name) for e in row.entries if e.guest_name is not None),
                    key=lambda guest: guest.name,
                )
            ),
            recorded_by=_ref(row.recorder) if row.recorder else None,
            recorded_at=row.recorded_at,
        )

    def add_participant(self, session_id: UUID, person_id: UUID) -> None:
        self._db.execute(
            insert(AttendanceEntryRow)
            .values(id=uuid4(), session_id=session_id, person_id=person_id)
            .on_conflict_do_nothing()
        )

    def remove_participant(self, session_id: UUID, person_id: UUID) -> None:
        self._db.execute(
            delete(AttendanceEntryRow).where(
                AttendanceEntryRow.session_id == session_id,
                AttendanceEntryRow.person_id == person_id,
            )
        )

    def add_guest(self, session_id: UUID, entry_id: UUID, name: str) -> None:
        self._db.execute(
            insert(AttendanceEntryRow)
            .values(id=entry_id, session_id=session_id, guest_name=name)
            .on_conflict_do_nothing()
        )

    def remove_guest(self, session_id: UUID, entry_id: UUID) -> None:
        self._db.execute(
            delete(AttendanceEntryRow).where(
                AttendanceEntryRow.session_id == session_id,
                AttendanceEntryRow.id == entry_id,
                AttendanceEntryRow.person_id.is_(None),
            )
        )

    def add_actual_leader(self, session_id: UUID, person_id: UUID) -> None:
        self._db.execute(
            insert(AttendanceLeaderRow)
            .values(session_id=session_id, person_id=person_id)
            .on_conflict_do_nothing()
        )

    def remove_actual_leader(self, session_id: UUID, person_id: UUID) -> None:
        self._db.execute(
            delete(AttendanceLeaderRow).where(
                AttendanceLeaderRow.session_id == session_id,
                AttendanceLeaderRow.person_id == person_id,
            )
        )

    def mark_recorded(self, session_id: UUID, by: UUID, at: datetime) -> None:
        self._db.execute(
            update(TrainingSessionRow)
            .where(TrainingSessionRow.id == session_id)
            .values(held=True, recorded_by=by, recorded_at=at)
        )


def _ref(person: PersonRow) -> PersonRef:
    return PersonRef(person.id, person.display_name)


def _by_name(people: Iterable[PersonRow]) -> tuple[PersonRef, ...]:
    return tuple(sorted((_ref(person) for person in people), key=lambda p: p.display_name))


def _session_from_row(row: TrainingSessionRow) -> TrainingSession:
    return TrainingSession(
        id=row.id,
        day=row.day,
        start_time=row.start_time,
        end_time=row.end_time,
        location=row.location,
        leaders=_by_name(leader.person for leader in row.leaders),
        held=row.held,
        cancelled=row.cancelled,
        cancellation_reason=row.cancellation_reason,
        origin=row.origin,
        note=row.note,
        present=len(row.entries) if row.recorded_at else None,
    )


def _document_from_rules(rules: PlanningRules) -> dict[str, object]:
    return {
        "slots": [
            {
                "weekday": s.weekday,
                "start": s.start_time.isoformat(timespec="minutes"),
                "end": s.end_time.isoformat(timespec="minutes"),
                "location": s.location,
            }
            for s in rules.slots
        ],
        "holidays": [{"day": h.day.isoformat(), "name": h.name} for h in rules.holidays],
        "breaks": [
            {"first": b.first_day.isoformat(), "last": b.last_day.isoformat(), "name": b.name}
            for b in rules.breaks
        ],
    }


def rules_from_document(document: dict[str, Any]) -> PlanningRules:
    return PlanningRules(
        slots=tuple(
            Slot(
                s["weekday"],
                time.fromisoformat(s["start"]),
                time.fromisoformat(s["end"]),
                s["location"],
            )
            for s in document.get("slots", [])
        ),
        holidays=tuple(
            Holiday(date.fromisoformat(h["day"]), h["name"]) for h in document.get("holidays", [])
        ),
        breaks=tuple(
            TrainingBreak(date.fromisoformat(b["first"]), date.fromisoformat(b["last"]), b["name"])
            for b in document.get("breaks", [])
        ),
    )
