"""Plain data types of the training domain. They hold no behaviour beyond derived values."""

from dataclasses import dataclass
from datetime import date, time
from enum import StrEnum
from uuid import UUID

from shotokai_connect.domain.people import PersonRef


class SessionStatus(StrEnum):
    OPEN = "open"
    STAFFED = "staffed"
    HELD = "held"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class HalfYear:
    """Planning period: 1 January to 30 June, or 1 July to 31 December."""

    year: int
    half: int

    def __post_init__(self) -> None:
        if self.half not in (1, 2):
            raise ValueError("half must be 1 or 2")

    @property
    def first_day(self) -> date:
        return date(self.year, 1 if self.half == 1 else 7, 1)

    @property
    def last_day(self) -> date:
        return date(self.year, 6, 30) if self.half == 1 else date(self.year, 12, 31)


@dataclass(frozen=True)
class Slot:
    """A regular weekly training. weekday: Monday is 0."""

    weekday: int
    start_time: time
    end_time: time
    location: str


@dataclass(frozen=True)
class Holiday:
    day: date
    name: str


@dataclass(frozen=True)
class TrainingBreak:
    first_day: date
    last_day: date
    name: str

    def covers(self, day: date) -> bool:
        return self.first_day <= day <= self.last_day


@dataclass(frozen=True)
class PlanningRules:
    slots: tuple[Slot, ...] = ()
    holidays: tuple[Holiday, ...] = ()
    breaks: tuple[TrainingBreak, ...] = ()


@dataclass(frozen=True)
class PlannedSession:
    day: date
    start_time: time
    end_time: time
    location: str

    @property
    def origin(self) -> str:
        """Identifies the slot occurrence a session was generated from.

        A session keeps its origin when it is moved, so that planning again
        recognises it and creates nothing twice.
        """
        return f"{self.day.isoformat()}T{self.start_time.isoformat(timespec='minutes')}"


@dataclass(frozen=True)
class SkippedDate:
    day: date
    reason: str


@dataclass(frozen=True)
class Plan:
    period: HalfYear
    to_create: tuple[PlannedSession, ...]
    already_planned: int
    holidays: tuple[SkippedDate, ...]
    optional: tuple[SkippedDate, ...]


@dataclass(frozen=True)
class TrainingSession:
    id: UUID
    day: date
    start_time: time
    end_time: time
    location: str
    leaders: tuple[PersonRef, ...] = ()
    held: bool = False
    cancelled: bool = False
    cancellation_reason: str | None = None
    origin: str | None = None

    @property
    def status(self) -> SessionStatus:
        if self.cancelled:
            return SessionStatus.CANCELLED
        if self.held:
            return SessionStatus.HELD
        return SessionStatus.STAFFED if self.leaders else SessionStatus.OPEN
