"""Attendance: who was at a training."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from shotokai_connect import wiring
from shotokai_connect.api.auth import require
from shotokai_connect.api.errors import PROBLEM_RESPONSES
from shotokai_connect.api.schemas import Attendance, AttendanceCommands, RecordingSheet
from shotokai_connect.managers.attendance import AttendanceManager
from shotokai_connect.utilities.security import Caller, Permission

router = APIRouter(
    prefix="/training/sessions/{session_id}/attendance",
    tags=["attendance"],
    responses=PROBLEM_RESPONSES,
)

Recording = Annotated[AttendanceManager, Depends(wiring.attendance_manager)]
Reader = Annotated[Caller, Depends(require(Permission.ATTENDANCE_READ))]
Recorder = Annotated[Caller, Depends(require(Permission.ATTENDANCE_RECORD))]


@router.get("")
def get_attendance(recording: Recording, _: Reader, session_id: UUID) -> Attendance:
    """Who led and who took part. Until recorded: the planned leaders, and nobody else."""
    return Attendance.of(recording.attendance(session_id))


@router.get("/sheet")
def get_recording_sheet(recording: Recording, _: Recorder, session_id: UUID) -> RecordingSheet:
    """Everything needed to record attendance: session, roster, and the list so far."""
    return RecordingSheet.of(recording.sheet(session_id))


@router.post("/commands")
def record_attendance(
    recording: Recording, caller: Recorder, session_id: UUID, changes: AttendanceCommands
) -> Attendance:
    """Applies changes to the attendance list and notes that the session was held.

    Every command is safe to send again, and lists recorded by several people merge.
    """
    commands = [command.to_domain() for command in changes.commands]
    return Attendance.of(recording.record(caller, session_id, commands))
