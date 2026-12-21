"""What the managers need from storage. Implemented for PostgreSQL in this package,
and in memory for tests (tests/fakes)."""

from collections.abc import Collection, Sequence
from datetime import date
from typing import Protocol
from uuid import UUID

from shotokai_connect.domain.training import PlannedSession, PlanningRules, TrainingSession
from shotokai_connect.domain.wiki import Article, ArticleStatus, Draft, Passage, PassageHit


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


class SearchAccess(Protocol):
    def index(self, article_id: UUID, passages: Sequence[Passage]) -> None:
        """Replaces what the index holds for the article. No passages: no longer found."""
        ...

    def find(self, query: Sequence[float], minimum: float, limit: int) -> list[PassageHit]:
        """Per article its best passage scoring at least `minimum`, best first.

        The score of a passage is the inner product of its vector with the query.
        """
        ...
