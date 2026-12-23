"""Fills an empty database with the fictitious demo data of demo/demo-data.json.

A development tool, not a use case. It goes through the managers where a use case
exists (plans, notes, attendance, articles) and writes rows directly where none does
yet (people, planned leaders, the cancelled session, the state of articles).
The frontend demo build applies the same file by the same rules
(frontend/src/app/demo/demo-world.ts).
"""

from datetime import date
from pathlib import Path
from uuid import UUID, uuid5

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from shotokai_connect.access.articles import SqlArticleAccess
from shotokai_connect.access.glossary import SqlGlossaryAccess
from shotokai_connect.access.ports import Embedder
from shotokai_connect.access.search import SqlSearchAccess
from shotokai_connect.access.training import SqlTrainingAccess, rules_from_document
from shotokai_connect.domain.training import (
    AttendanceCommand,
    CommandKind,
    HalfYear,
    PlanningRules,
)
from shotokai_connect.domain.wiki import ArticleStatus, Draft, GlossaryDraft
from shotokai_connect.managers.attendance import AttendanceManager
from shotokai_connect.managers.knowledge import KnowledgeManager
from shotokai_connect.managers.training import TrainingManager
from shotokai_connect.schema import (
    PersonRow,
    RoleAssignmentRow,
    SessionLeaderRow,
    TrainingSessionRow,
)
from shotokai_connect.utilities import clock
from shotokai_connect.utilities.security import Caller, Permission, Role
from shotokai_connect.utilities.sql import SqlAuditLog, SqlIdentities


class _Model(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, extra="forbid")


class DemoPerson(_Model):
    id: UUID
    name: str
    roles: list[Role]
    # What the roles allow. Not stored: the frontend demo reads it from the file.
    permissions: list[Permission]


class DemoCancellation(_Model):
    index: int
    reason: str


class DemoSessions(_Model):
    """How the generated sessions are brought to life.

    Sessions before today are led by `past_leaders` in turn and have their attendance
    recorded, which makes them held. Counting from today, the first `staffed_ahead`
    sessions are led by `upcoming_leaders` in turn (an empty entry leaves a session
    open), except the cancelled one.
    """

    past_leaders: list[list[str]] = Field(min_length=1)
    upcoming_leaders: list[list[str]] = Field(min_length=1)
    staffed_ahead: int
    cancelled_upcoming: DemoCancellation
    # Notes: in turn for the sessions before today; one by one for those from today.
    past_notes: list[str] = Field(min_length=1)
    upcoming_notes: list[str]
    # Who took part in the sessions before today, in turn. Whoever led is left out.
    past_attendance: list[list[str]] = Field(min_length=1)
    past_guests: list[list[str]] = Field(min_length=1)


class DemoArticle(_Model):
    title: str
    author: str
    status: ArticleStatus
    tags: list[str]
    body: str


class DemoGlossaryEntry(_Model):
    term: str
    other_words: list[str]


class DemoData(_Model):
    about: str
    people: list[DemoPerson]
    planning_rules: dict[str, list[dict[str, object]]]
    sessions: DemoSessions
    articles: list[DemoArticle]
    glossary: list[DemoGlossaryEntry]

    def caller(self, name: str) -> Caller:
        person = next(p for p in self.people if p.name == name)
        return Caller(person.id, person.name, frozenset(person.roles))

    @classmethod
    def load(cls, path: Path) -> DemoData:
        return cls.model_validate_json(path.read_text(encoding="utf-8"))

    def rules_for(self, years: list[int]) -> PlanningRules:
        """The planning rules, with the month-day entries of the file set in the years."""
        document: dict[str, list[dict[str, object]]] = {
            "slots": self.planning_rules["slots"],
            "holidays": [
                {**holiday, "day": f"{year}-{holiday['day']}"}
                for year in years
                for holiday in self.planning_rules["holidays"]
            ],
            "breaks": [
                {
                    **training_break,
                    "first": f"{year}-{training_break['first']}",
                    "last": f"{year}-{training_break['last']}",
                }
                for year in years
                for training_break in self.planning_rules["breaks"]
            ],
        }
        return rules_from_document(document)


def periods_around(today: date) -> list[HalfYear]:
    """The half-year of today and the one after it."""
    current = HalfYear(today.year, 1 if today.month <= 6 else 2)
    following = HalfYear(today.year, 2) if current.half == 1 else HalfYear(today.year + 1, 1)
    return [current, following]


def seed(db: Session, data: DemoData, today: date, embedder: Embedder) -> bool:
    """Seeds an empty database. Returns False and changes nothing if people exist."""
    if db.scalar(select(func.count()).select_from(PersonRow)):
        return False

    for person in data.people:
        db.add(PersonRow(id=person.id, display_name=person.name, active=True))
    db.flush()
    db.add_all(
        RoleAssignmentRow(person_id=person.id, role=role)
        for person in data.people
        for role in person.roles
    )
    db.flush()

    periods = periods_around(today)
    access = SqlTrainingAccess(db)
    access.save_planning_rules(data.rules_for(sorted({p.year for p in periods})))
    audit = SqlAuditLog(db)
    search = SqlSearchAccess(db, embedder)
    training = TrainingManager(access, search, audit)
    planner = next(p for p in data.people if Role.ADMINISTRATION in p.roles)
    for period in periods:
        training.generate_plan(data.caller(planner.name), period)

    rows = db.scalars(
        select(TrainingSessionRow).order_by(TrainingSessionRow.day, TrainingSessionRow.start_time)
    ).all()
    recording = AttendanceManager(access, SqlIdentities(db), audit, lambda: today, clock.now)
    _hold_past(db, data, [r for r in rows if r.day < today], training, recording)
    _plan_upcoming(db, data, [r for r in rows if r.day >= today], training)

    _write_wiki(db, data, search)
    return True


def _hold_past(
    db: Session,
    data: DemoData,
    past: list[TrainingSessionRow],
    training: TrainingManager,
    recording: AttendanceManager,
) -> None:
    """Every session before today was led, noted and attended."""
    rules = data.sessions
    for index, row in enumerate(past):
        leaders = _turn(rules.past_leaders, index)
        _staff(db, row, leaders, data)
        recorder = data.caller(leaders[0])
        training.set_note(recorder, row.id, _turn(rules.past_notes, index))
        commands = [
            AttendanceCommand(CommandKind.ADD_MEMBER, person_id=data.caller(name).person_id)
            for name in _turn(rules.past_attendance, index)
        ] + [
            AttendanceCommand(CommandKind.ADD_GUEST, entry_id=uuid5(row.id, name), guest_name=name)
            for name in _turn(rules.past_guests, index)
        ]
        recording.record(recorder, row.id, commands)


def _plan_upcoming(
    db: Session, data: DemoData, upcoming: list[TrainingSessionRow], training: TrainingManager
) -> None:
    """From today on: some sessions staffed, some open, one cancelled, a few with a note."""
    rules = data.sessions
    for index, row in enumerate(upcoming[: rules.staffed_ahead]):
        if index == rules.cancelled_upcoming.index:
            row.cancelled = True
            row.cancellation_reason = rules.cancelled_upcoming.reason
            continue
        leaders = _turn(rules.upcoming_leaders, index)
        _staff(db, row, leaders, data)
        if leaders and index < len(rules.upcoming_notes) and rules.upcoming_notes[index]:
            training.set_note(data.caller(leaders[0]), row.id, rules.upcoming_notes[index])


def _turn[T](pattern: list[T], index: int) -> T:
    return pattern[index % len(pattern)]


def _staff(db: Session, row: TrainingSessionRow, leaders: list[str], data: DemoData) -> None:
    db.add_all(
        SessionLeaderRow(session_id=row.id, person_id=data.caller(name).person_id)
        for name in leaders
    )
    db.flush()


def _write_wiki(db: Session, data: DemoData, search: SqlSearchAccess) -> None:
    articles = SqlArticleAccess(db)
    knowledge = KnowledgeManager(articles, SqlGlossaryAccess(db), search, SqlAuditLog(db))
    keeper = next(p for p in data.people if Role.TECHNICAL_COMMISSION in p.roles)
    for entry in data.glossary:
        knowledge.add_term(
            data.caller(keeper.name), GlossaryDraft(entry.term, tuple(entry.other_words))
        )
    for demo in data.articles:
        draft = Draft(demo.title, demo.body, tuple(demo.tags))
        article = knowledge.write(data.caller(demo.author), draft)
        articles.set_status(article.id, demo.status)
