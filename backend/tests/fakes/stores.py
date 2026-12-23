"""In-memory stand-ins for the access services and utilities.

The contract tests in tests/access run against these and against PostgreSQL,
so a fake cannot drift from the real thing unnoticed.
"""

from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from shotokai_connect.access import spelling
from shotokai_connect.access.glossary import other_words_for
from shotokai_connect.access.ranking import fuse
from shotokai_connect.domain.people import Person, PersonRef
from shotokai_connect.domain.search import Indexed, Passage, PassageHit
from shotokai_connect.domain.training import (
    Attendance,
    Guest,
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
class _AttendanceRecord:
    members: set[UUID] = field(default_factory=set)
    guests: dict[UUID, str] = field(default_factory=dict)
    led_by: set[UUID] = field(default_factory=set)
    recorded_by: UUID | None = None
    recorded_at: datetime | None = None


@dataclass
class InMemoryTrainingAccess:
    people: InMemoryPeople
    rules: PlanningRules = field(default_factory=PlanningRules)
    sessions: dict[UUID, TrainingSession] = field(default_factory=dict)
    records: dict[UUID, _AttendanceRecord] = field(default_factory=dict)

    def planning_rules(self) -> PlanningRules:
        return self.rules

    def save_planning_rules(self, rules: PlanningRules) -> None:
        self.rules = rules

    def sessions_between(self, first_day: date, last_day: date) -> list[TrainingSession]:
        found = [s for s in self.sessions.values() if first_day <= s.day <= last_day]
        return [self._answer(s) for s in sorted(found, key=lambda s: (s.day, s.start_time))]

    def session(self, session_id: UUID) -> TrainingSession | None:
        session = self.sessions.get(session_id)
        return self._answer(session) if session else None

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

    # --- notes

    def set_note(self, session_id: UUID, note: str) -> None:
        self.sessions[session_id] = replace(self.sessions[session_id], note=note)

    def sessions_by_id(self, ids: Collection[UUID]) -> list[TrainingSession]:
        return self._latest_first(s for s in self.sessions.values() if s.id in ids)

    def sessions_with_notes(self, limit: int) -> list[TrainingSession]:
        return self._latest_first(s for s in self.sessions.values() if s.note)[:limit]

    # --- attendance

    def attendance(self, session_id: UUID) -> Attendance:
        record = self.records.get(session_id, _AttendanceRecord())
        return Attendance(
            session_id=session_id,
            led_by=self._by_name(record.led_by),
            members=self._by_name(record.members),
            guests=tuple(
                sorted((Guest(i, n) for i, n in record.guests.items()), key=lambda g: g.name)
            ),
            recorded_by=self.people.people[record.recorded_by].ref if record.recorded_by else None,
            recorded_at=record.recorded_at,
        )

    def add_participant(self, session_id: UUID, person_id: UUID) -> None:
        self._record(session_id).members.add(person_id)

    def remove_participant(self, session_id: UUID, person_id: UUID) -> None:
        self._record(session_id).members.discard(person_id)

    def add_guest(self, session_id: UUID, entry_id: UUID, name: str) -> None:
        self._record(session_id).guests.setdefault(entry_id, name)

    def remove_guest(self, session_id: UUID, entry_id: UUID) -> None:
        self._record(session_id).guests.pop(entry_id, None)

    def add_actual_leader(self, session_id: UUID, person_id: UUID) -> None:
        self._record(session_id).led_by.add(person_id)

    def remove_actual_leader(self, session_id: UUID, person_id: UUID) -> None:
        self._record(session_id).led_by.discard(person_id)

    def mark_recorded(self, session_id: UUID, by: UUID, at: datetime) -> None:
        record = self._record(session_id)
        record.recorded_by, record.recorded_at = by, at
        self.sessions[session_id] = replace(self.sessions[session_id], held=True)

    # --- helpers

    def put(self, session: TrainingSession) -> TrainingSession:
        """Test helper: places a session as it is."""
        self.sessions[session.id] = session
        return session

    def _record(self, session_id: UUID) -> _AttendanceRecord:
        return self.records.setdefault(session_id, _AttendanceRecord())

    def _by_name(self, ids: set[UUID]) -> tuple[PersonRef, ...]:
        people = (self.people.people[person_id].ref for person_id in ids)
        return tuple(sorted(people, key=lambda person: person.display_name))

    def _answer(self, session: TrainingSession) -> TrainingSession:
        attendance = self.attendance(session.id)
        return replace(session, present=attendance.present if attendance.recorded else None)

    def _latest_first(self, sessions: Iterable[TrainingSession]) -> list[TrainingSession]:
        latest = sorted(sessions, key=lambda s: (s.day, s.start_time), reverse=True)
        return [self._answer(s) for s in latest]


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
class InMemoryGlossaryAccess:
    stored: dict[UUID, GlossaryEntry] = field(default_factory=dict)

    def entries(self) -> list[GlossaryEntry]:
        return sorted(self.stored.values(), key=lambda entry: entry.term)

    def entry(self, entry_id: UUID) -> GlossaryEntry | None:
        return self.stored.get(entry_id)

    def add(self, draft: GlossaryDraft) -> GlossaryEntry:
        entry = GlossaryEntry(uuid4(), draft.term, draft.other_words)
        self.stored[entry.id] = entry
        return entry

    def change(self, entry_id: UUID, draft: GlossaryDraft) -> None:
        if entry_id in self.stored:
            self.stored[entry_id] = GlossaryEntry(entry_id, draft.term, draft.other_words)

    def remove(self, entry_id: UUID) -> None:
        self.stored.pop(entry_id, None)


@dataclass
class InMemorySearchAccess:
    """Compares by spelling only, like the real index without a language model."""

    glossary: InMemoryGlossaryAccess = field(default_factory=InMemoryGlossaryAccess)
    indexed: dict[tuple[Indexed, UUID], list[Passage]] = field(default_factory=dict)

    def index(self, kind: Indexed, subject_id: UUID, passages: Sequence[Passage]) -> None:
        self.indexed[kind, subject_id] = list(passages)

    def find(self, kind: Indexed, text: str, limit: int) -> list[PassageHit]:
        texts = [text, *other_words_for(text, self.glossary.entries())]
        return fuse([self._by_spelling(kind, each) for each in texts])[:limit]

    def _by_spelling(self, kind: Indexed, text: str) -> list[PassageHit]:
        best: list[PassageHit] = []
        for (indexed_kind, subject_id), passages in self.indexed.items():
            if indexed_kind is not kind or not passages:
                continue
            top = max(
                (
                    PassageHit(subject_id, p.text, spelling.share_found(text, p.compared))
                    for p in passages
                ),
                key=lambda hit: hit.score,
            )
            if top.score >= spelling.CLOSE_ENOUGH:
                best.append(top)
        return sorted(best, key=lambda hit: -hit.score)
