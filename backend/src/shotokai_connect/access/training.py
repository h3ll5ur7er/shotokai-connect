"""TrainingAccess on PostgreSQL."""

from collections.abc import Sequence
from datetime import date, time
from typing import Any
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from shotokai_connect.domain.people import PersonRef
from shotokai_connect.domain.training import (
    Holiday,
    PlannedSession,
    PlanningRules,
    Slot,
    TrainingBreak,
    TrainingSession,
)
from shotokai_connect.schema import SessionLeaderRow, SettingRow, TrainingSessionRow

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


def _session_from_row(row: TrainingSessionRow) -> TrainingSession:
    leaders = sorted(
        (PersonRef(leader.person.id, leader.person.display_name) for leader in row.leaders),
        key=lambda leader: leader.display_name,
    )
    return TrainingSession(
        id=row.id,
        day=row.day,
        start_time=row.start_time,
        end_time=row.end_time,
        location=row.location,
        leaders=tuple(leaders),
        held=row.held,
        cancelled=row.cancelled,
        cancellation_reason=row.cancellation_reason,
        origin=row.origin,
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
