"""TrainingManager: the plan of a half-year and the life of a session.

Each public method is one use case and one unit of work. Whether the caller may
start the use case at all is decided before the manager is reached (api/deps.py);
the manager applies the rules that depend on the object.
"""

from collections.abc import Callable
from datetime import date, timedelta
from uuid import UUID

from shotokai_connect.access.ports import SearchAccess, TrainingAccess
from shotokai_connect.domain.errors import Conflict, Invalid, NotFound
from shotokai_connect.domain.search import Indexed, Passage
from shotokai_connect.domain.training import HalfYear, NoteFinding, Plan, TrainingSession
from shotokai_connect.engines import content, scheduling
from shotokai_connect.utilities.audit import AuditLog
from shotokai_connect.utilities.security import Caller

MAX_PERIOD = timedelta(days=366)
MAX_NOTE = 2000
MAX_SEARCH_TEXT = 100
MAX_FINDINGS = 20


class TrainingManager:
    def __init__(self, training: TrainingAccess, search: SearchAccess, audit: AuditLog) -> None:
        self._training = training
        self._search = search
        self._audit = audit

    # --- planning

    def preview_plan(self, period: HalfYear) -> Plan:
        """What generating the period would create. Stores nothing."""
        return scheduling.plan(
            period,
            self._training.planning_rules(),
            self._training.origins_between(period.first_day, period.last_day),
        )

    def generate_plan(self, caller: Caller, period: HalfYear) -> Plan:
        """Creates the missing sessions of the period.

        The plan is computed again here and never taken from a preview.
        """
        plan = self.preview_plan(period)
        self._training.add_planned(plan.to_create)
        self._audit.record(
            caller.person_id,
            "plan.generated",
            caller.person_id,
            {"year": period.year, "half": period.half, "created": len(plan.to_create)},
        )
        return plan

    # --- reading

    def sessions(self, first_day: date, last_day: date) -> list[TrainingSession]:
        if last_day < first_day:
            raise Invalid("The period ends before it starts")
        if last_day - first_day > MAX_PERIOD:
            raise Invalid("The period is longer than a year")
        return self._training.sessions_between(first_day, last_day)

    def session(self, session_id: UUID) -> TrainingSession:
        session = self._training.session(session_id)
        if session is None:
            raise NotFound("No such session")
        return session

    # --- staffing

    def take_over(self, caller: Caller, session_id: UUID) -> TrainingSession:
        """The caller enters themselves as a leader. Safe to repeat."""
        return self._change_own_leading(
            caller, session_id, leads_after=True, change=self._training.add_leader
        )

    def withdraw(self, caller: Caller, session_id: UUID) -> TrainingSession:
        """The caller removes themselves as a leader. Safe to repeat."""
        return self._change_own_leading(
            caller, session_id, leads_after=False, change=self._training.remove_leader
        )

    def _change_own_leading(
        self,
        caller: Caller,
        session_id: UUID,
        *,
        leads_after: bool,
        change: Callable[[UUID, UUID], None],
    ) -> TrainingSession:
        session = self.session(session_id)
        _require_staffable(session)
        leads_now = caller.person_id in {leader.id for leader in session.leaders}
        if leads_now == leads_after:
            return session
        change(session_id, caller.person_id)
        self._audit.record(
            caller.person_id,
            "session.leader-added" if leads_after else "session.leader-removed",
            session_id,
            {"person": str(caller.person_id)},
        )
        return self.session(session_id)

    # --- notes

    def set_note(self, caller: Caller, session_id: UUID, text: str) -> TrainingSession:
        """Says what the session is about: the plan before, what was done after.

        An empty text takes the note away.
        """
        text = text.strip()
        if len(text) > MAX_NOTE:
            raise Invalid(f"A note has at most {MAX_NOTE} characters")
        self.session(session_id)
        self._training.set_note(session_id, text)
        self._search.index(
            Indexed.TRAINING_NOTE,
            session_id,
            [
                Passage(passage, content.embed_passage(passage))
                for passage in content.passages(text)
            ],
        )
        self._audit.record(caller.person_id, "session.note-changed", session_id, {"note": text})
        return self.session(session_id)

    def find_notes(self, text: str) -> list[NoteFinding]:
        """Sessions whose note holds the search text, latest first: "when did we last do it?"

        Without a search text: the latest notes, each with its beginning.
        """
        text = text.strip()
        if len(text) > MAX_SEARCH_TEXT:
            raise Invalid(f"A search text has at most {MAX_SEARCH_TEXT} characters")
        if not text:
            return [
                NoteFinding(session, next(iter(content.passages(session.note)), ""))
                for session in self._training.sessions_with_notes(MAX_FINDINGS)
            ]

        query = content.embed_query(text)
        if not any(query):
            return []
        hits = self._search.find(Indexed.TRAINING_NOTE, query, content.CLOSE_ENOUGH, MAX_FINDINGS)
        passages = {hit.subject_id: hit.text for hit in hits}
        return [
            NoteFinding(session, passages[session.id])
            for session in self._training.sessions_by_id(passages.keys())
        ]


def _require_staffable(session: TrainingSession) -> None:
    if session.cancelled:
        raise Conflict("session-cancelled", "A cancelled session cannot be staffed")
    if session.held:
        raise Conflict("session-held", "A held session cannot be staffed")
