"""In-memory stand-ins for the access services and utilities.

The contract tests in tests/access run against these and against PostgreSQL,
so a fake cannot drift from the real thing unnoticed.
"""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from shotokai_connect.domain.people import Person
from shotokai_connect.domain.training import PlannedSession, PlanningRules, TrainingSession
from shotokai_connect.domain.wiki import Article, ArticleStatus, Draft, Passage, PassageHit
from shotokai_connect.utilities.security import Caller, Role


@dataclass
class InMemoryPeople:
    """People and their roles. Serves as Identities."""

    people: dict[UUID, Person] = field(default_factory=dict)
    roles: dict[UUID, frozenset[Role]] = field(default_factory=dict)

    def add(self, name: str, *roles: Role, active: bool = True) -> Caller:
        person = Person(uuid4(), name, active)
        self.people[person.id] = person
        self.roles[person.id] = frozenset(roles)
        return Caller(person.id, name, frozenset(roles))

    def caller(self, person_id: UUID) -> Caller | None:
        person = self.people.get(person_id)
        if person is None or not person.active:
            return None
        return Caller(person.id, person.display_name, self.roles[person.id])

    def callers(self) -> list[Caller]:
        found = (self.caller(person_id) for person_id in self.people)
        return sorted((c for c in found if c), key=lambda c: c.display_name)


@dataclass
class InMemoryTrainingAccess:
    people: InMemoryPeople
    rules: PlanningRules = field(default_factory=PlanningRules)
    sessions: dict[UUID, TrainingSession] = field(default_factory=dict)

    def planning_rules(self) -> PlanningRules:
        return self.rules

    def save_planning_rules(self, rules: PlanningRules) -> None:
        self.rules = rules

    def sessions_between(self, first_day: date, last_day: date) -> list[TrainingSession]:
        found = [s for s in self.sessions.values() if first_day <= s.day <= last_day]
        return sorted(found, key=lambda s: (s.day, s.start_time))

    def session(self, session_id: UUID) -> TrainingSession | None:
        return self.sessions.get(session_id)

    def origins_between(self, first_day: date, last_day: date) -> frozenset[str]:
        return frozenset(
            s.origin
            for s in self.sessions.values()
            if s.origin and first_day.isoformat() <= s.origin[:10] <= last_day.isoformat()
        )

    def add_planned(self, planned: Sequence[PlannedSession]) -> None:
        for p in planned:
            session = TrainingSession(
                uuid4(), p.day, p.start_time, p.end_time, p.location, origin=p.origin
            )
            self.sessions[session.id] = session

    def add_leader(self, session_id: UUID, person_id: UUID) -> None:
        session = self.sessions[session_id]
        if person_id in {leader.id for leader in session.leaders}:
            return
        leaders = (*session.leaders, self.people.people[person_id].ref)
        self.sessions[session_id] = replace(
            session, leaders=tuple(sorted(leaders, key=lambda leader: leader.display_name))
        )

    def remove_leader(self, session_id: UUID, person_id: UUID) -> None:
        session = self.sessions[session_id]
        leaders = tuple(leader for leader in session.leaders if leader.id != person_id)
        self.sessions[session_id] = replace(session, leaders=leaders)

    def put(self, session: TrainingSession) -> TrainingSession:
        """Test helper: places a session as it is."""
        self.sessions[session.id] = session
        return session


@dataclass(frozen=True)
class AuditEntry:
    actor: UUID
    action: str
    subject: UUID
    detail: Mapping[str, object]


@dataclass
class RecordingAuditLog:
    entries: list[AuditEntry] = field(default_factory=list)

    def record(
        self,
        actor: UUID,
        action: str,
        subject: UUID,
        detail: Mapping[str, object] | None = None,
    ) -> None:
        self.entries.append(AuditEntry(actor, action, subject, dict(detail or {})))

    @property
    def actions(self) -> list[str]:
        return [entry.action for entry in self.entries]


@dataclass
class InMemoryArticleAccess:
    people: InMemoryPeople
    stored: dict[UUID, Article] = field(default_factory=dict)

    def add(self, draft: Draft, author_id: UUID) -> Article:
        article = Article(
            id=uuid4(),
            title=draft.title,
            body=draft.body,
            tags=draft.tags,
            status=ArticleStatus.NEW,
            author=self.people.people[author_id].ref,
            updated_at=datetime.now(UTC),
        )
        self.stored[article.id] = article
        return article

    def set_status(self, article_id: UUID, status: ArticleStatus) -> None:
        self.stored[article_id] = replace(self.stored[article_id], status=status)

    def article(self, article_id: UUID) -> Article | None:
        article = self.stored.get(article_id)
        return article if article and article.status is not ArticleStatus.DELETED else None

    def articles(self, ids: Collection[UUID] | None = None) -> list[Article]:
        found = [
            article
            for article in self.stored.values()
            if article.status is not ArticleStatus.DELETED and (ids is None or article.id in ids)
        ]
        return sorted(found, key=lambda article: article.title)


@dataclass
class InMemorySearchAccess:
    indexed: dict[UUID, list[Passage]] = field(default_factory=dict)

    def index(self, article_id: UUID, passages: Sequence[Passage]) -> None:
        self.indexed[article_id] = list(passages)

    def find(self, query: Sequence[float], minimum: float, limit: int) -> list[PassageHit]:
        best: list[PassageHit] = []
        for article_id, passages in self.indexed.items():
            hits = [
                PassageHit(
                    article_id, p.text, sum(q * v for q, v in zip(query, p.vector, strict=True))
                )
                for p in passages
            ]
            if hits and (top := max(hits, key=lambda hit: hit.score)).score >= minimum:
                best.append(top)
        return sorted(best, key=lambda hit: -hit.score)[:limit]
