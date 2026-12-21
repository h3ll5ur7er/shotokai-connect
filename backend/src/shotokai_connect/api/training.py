"""Training calendar, staffing and half-year planning."""

from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from shotokai_connect import wiring
from shotokai_connect.api.auth import require
from shotokai_connect.api.errors import PROBLEM_RESPONSES
from shotokai_connect.api.schemas import HalfYearIn, NoteFinding, NoteIn, PlanSummary, Session
from shotokai_connect.domain.training import HalfYear
from shotokai_connect.managers.training import MAX_SEARCH_TEXT, TrainingManager
from shotokai_connect.utilities.security import Caller, Permission

router = APIRouter(prefix="/training", tags=["training"], responses=PROBLEM_RESPONSES)

Training = Annotated[TrainingManager, Depends(wiring.training_manager)]
Reader = Annotated[Caller, Depends(require(Permission.CALENDAR_READ))]
Leader = Annotated[Caller, Depends(require(Permission.SESSION_LEAD))]
Planner = Annotated[Caller, Depends(require(Permission.PLAN_GENERATE))]
NoteWriter = Annotated[Caller, Depends(require(Permission.NOTES_WRITE))]


@router.get("/sessions")
def list_sessions(
    training: Training,
    _: Reader,
    first_day: Annotated[date, Query(alias="from")],
    last_day: Annotated[date, Query(alias="to")],
) -> list[Session]:
    """The sessions of a period of at most a year, by day and start time."""
    return [Session.of(s) for s in training.sessions(first_day, last_day)]


@router.get("/sessions/{session_id}")
def get_session(training: Training, _: Reader, session_id: UUID) -> Session:
    return Session.of(training.session(session_id))


@router.put("/sessions/{session_id}/leaders/me")
def take_over_session(training: Training, caller: Leader, session_id: UUID) -> Session:
    """The caller enters themselves as a leader of the session. Safe to repeat."""
    return Session.of(training.take_over(caller, session_id))


@router.delete("/sessions/{session_id}/leaders/me")
def withdraw_from_session(training: Training, caller: Leader, session_id: UUID) -> Session:
    """The caller removes themselves as a leader of the session. Safe to repeat."""
    return Session.of(training.withdraw(caller, session_id))


@router.put("/sessions/{session_id}/note")
def set_session_note(
    training: Training, caller: NoteWriter, session_id: UUID, note: NoteIn
) -> Session:
    """Says what the session is about: the plan before, what was done after."""
    return Session.of(training.set_note(caller, session_id, note.text))


@router.get("/notes")
def find_notes(
    training: Training,
    _: Reader,
    search: Annotated[str, Query(alias="q", max_length=MAX_SEARCH_TEXT)] = "",
) -> list[NoteFinding]:
    """Sessions whose note holds the search text, latest first: "when did we last do it?"

    Without a search text: the latest notes.
    """
    return [NoteFinding.of(finding) for finding in training.find_notes(search)]


@router.post("/plans/preview")
def preview_plan(training: Training, _: Planner, period: HalfYearIn) -> PlanSummary:
    """What generating the half-year would create. Stores nothing."""
    return PlanSummary.of(training.preview_plan(HalfYear(period.year, period.half)))


@router.post("/plans", status_code=201)
def generate_plan(training: Training, caller: Planner, period: HalfYearIn) -> PlanSummary:
    """Creates the missing sessions of the half-year. Generating again creates nothing twice."""
    return PlanSummary.of(training.generate_plan(caller, HalfYear(period.year, period.half)))
