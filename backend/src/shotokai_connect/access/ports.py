"""What the managers need from storage. Implemented for PostgreSQL in this package,
and in memory for tests (tests/fakes)."""

from collections.abc import Collection, Sequence
from datetime import date, datetime
from typing import Protocol
from uuid import UUID

from shotokai_connect.domain.search import Indexed, Passage, PassageHit
from shotokai_connect.domain.training import (
    Attendance,
    PlannedSession,
    PlanningRules,
    TrainingSession,
)
from shotokai_connect.domain.wiki import (
    Article,
    ArticleStatus,
    Draft,
    GlossaryDraft,
    GlossaryEntry,
)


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

    # --- notes

    def set_note(self, session_id: UUID, note: str) -> None: ...

    def sessions_by_id(self, ids: Collection[UUID]) -> list[TrainingSession]:
        """The named sessions, latest first."""
        ...

    def sessions_with_notes(self, limit: int) -> list[TrainingSession]:
        """Sessions that have a note, latest first."""
        ...

    # --- attendance. Every change is safe to repeat.

    def attendance(self, session_id: UUID) -> Attendance:
        """Who was there, each group by name. Empty until something is recorded."""
        ...

    def add_participant(self, session_id: UUID, person_id: UUID) -> None: ...

    def remove_participant(self, session_id: UUID, person_id: UUID) -> None: ...

    def add_guest(self, session_id: UUID, entry_id: UUID, name: str) -> None:
        """A guest with an id that is already recorded is left as it is."""
        ...

    def remove_guest(self, session_id: UUID, entry_id: UUID) -> None: ...

    def add_actual_leader(self, session_id: UUID, person_id: UUID) -> None: ...

    def remove_actual_leader(self, session_id: UUID, person_id: UUID) -> None: ...

    def mark_recorded(self, session_id: UUID, by: UUID, at: datetime) -> None:
        """Notes who recorded when, and that the session was held."""
        ...


class ArticleAccess(Protocol):
    def add(self, draft: Draft, author_id: UUID) -> Article:
        """Stores a new article in the state NEW."""
        ...

    def set_status(self, article_id: UUID, status: ArticleStatus) -> None: ...

    def article(self, article_id: UUID) -> Article | None:
        """The article, unless it is unknown or deleted."""
        ...

    def articles(self, ids: Collection[UUID] | None = None) -> list[Article]:
        """The named articles, or all of them, by title. Deleted ones are left out."""
        ...


class GlossaryAccess(Protocol):
    """Karate terms and other words for them. The search reads it to widen a search text."""

    def entries(self) -> list[GlossaryEntry]:
        """All entries, by term."""
        ...

    def entry(self, entry_id: UUID) -> GlossaryEntry | None: ...

    def add(self, draft: GlossaryDraft) -> GlossaryEntry: ...

    def change(self, entry_id: UUID, draft: GlossaryDraft) -> None: ...

    def remove(self, entry_id: UUID) -> None:
        """Removing an unknown entry changes nothing."""
        ...


class SearchAccess(Protocol):
    """Finding texts again. How texts are compared is its business alone."""

    def index(self, kind: Indexed, subject_id: UUID, passages: Sequence[Passage]) -> None:
        """Replaces what the index holds for the text. No passages: no longer found."""
        ...

    def find(self, kind: Indexed, text: str, limit: int) -> list[PassageHit]:
        """Per text of the kind its best passage for the search text, best first.

        The search text is widened by the glossary: a text that names a term or one
        of its other words also finds what is written under the others. A search
        text with nothing to compare finds nothing.
        """
        ...


class Embedder(Protocol):
    """The language model behind the search by meaning."""

    def embed(self, texts: Sequence[str]) -> list[list[float]] | None:
        """One vector per text, or None when the model is not available."""
        ...
