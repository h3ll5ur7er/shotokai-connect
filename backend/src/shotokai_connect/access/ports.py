"""What the managers need from storage. Implemented for PostgreSQL in this package,
and in memory for tests (tests/fakes)."""

from collections.abc import Sequence
from datetime import date
from typing import Protocol
from uuid import UUID

from shotokai_connect.domain.training import PlannedSession, PlanningRules, TrainingSession


class TrainingAccess(Protocol):
    def planning_rules(self) -> PlanningRules: ...

    def save_planning_rules(self, rules: PlanningRules) -> None: ...

    def sessions_between(self, first_day: date, last_day: date) -> list[TrainingSession]:
        """Sessions of the period, by day and start time."""
        ...

    def session(self, session_id: UUID) -> TrainingSession | None: ...

    def origins_between(self, first_day: date, last_day: date) -> frozenset[str]:
        """Origins of the slot occurrences of the period that already have a session."""
        ...

    def add_planned(self, planned: Sequence[PlannedSession]) -> None: ...

    def add_leader(self, session_id: UUID, person_id: UUID) -> None:
        """Adding someone who already leads changes nothing."""
        ...

    def remove_leader(self, session_id: UUID, person_id: UUID) -> None:
        """Removing someone who does not lead changes nothing."""
        ...
