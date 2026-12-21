"""Fills an empty database with the fictitious demo data of demo/demo-data.json.

A development tool, not a use case: besides going through the TrainingManager it
writes rows directly where no use case exists yet (people, held and cancelled sessions).
The frontend demo build applies the same file by the same rules
(frontend/src/app/demo/demo-world.ts).
"""

from datetime import date
from itertools import cycle
from pathlib import Path
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from shotokai_connect.access.articles import SqlArticleAccess
from shotokai_connect.access.search import SqlSearchAccess
from shotokai_connect.access.training import SqlTrainingAccess, rules_from_document
from shotokai_connect.domain.training import HalfYear, PlanningRules
from shotokai_connect.domain.wiki import ArticleStatus, Draft
from shotokai_connect.managers.knowledge import KnowledgeManager
from shotokai_connect.managers.training import TrainingManager
from shotokai_connect.schema import (
    PersonRow,
    RoleAssignmentRow,
    SessionLeaderRow,
    TrainingSessionRow,
)
from shotokai_connect.utilities.security import Caller, Permission, Role
from shotokai_connect.utilities.sql import SqlAuditLog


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

    Sessions before today are held and led by `past_leaders` in turn. Counting from
    today, the first `staffed_ahead` sessions are led by `upcoming_leaders` in turn
    (an empty entry leaves a session open), except the cancelled one.
    """

    past_leaders: list[list[str]] = Field(min_length=1)
    upcoming_leaders: list[list[str]] = Field(min_length=1)
    staffed_ahead: int
    cancelled_upcoming: DemoCancellation


class DemoArticle(_Model):
    title: str
    author: str
    status: ArticleStatus
    tags: list[str]
    body: str


class DemoData(_Model):
    about: str
    people: list[DemoPerson]
    planning_rules: dict[str, list[dict[str, object]]]
    sessions: DemoSessions
    articles: list[DemoArticle]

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


def seed(db: Session, data: DemoData, today: date) -> bool:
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

    periods = periods_around(today)
    training = SqlTrainingAccess(db)
    training.save_planning_rules(data.rules_for(sorted({p.year for p in periods})))
    manager = TrainingManager(training, SqlAuditLog(db))
    planner = next(p for p in data.people if Role.ADMINISTRATION in p.roles)
    for period in periods:
        manager.generate_plan(data.caller(planner.name), period)
    _bring_to_life(db, data, today)

    _write_articles(db, data)
    return True


def _write_articles(db: Session, data: DemoData) -> None:
    articles = SqlArticleAccess(db)
    knowledge = KnowledgeManager(articles, SqlSearchAccess(db), SqlAuditLog(db))
    for demo in data.articles:
        draft = Draft(demo.title, demo.body, tuple(demo.tags))
        article = knowledge.write(data.caller(demo.author), draft)
        articles.set_status(article.id, demo.status)


def _bring_to_life(db: Session, data: DemoData, today: date) -> None:
    ids = {person.name: person.id for person in data.people}
    rows = db.scalars(
        select(TrainingSessionRow).order_by(TrainingSessionRow.day, TrainingSessionRow.start_time)
    ).all()
    past = [row for row in rows if row.day < today]
    upcoming = [row for row in rows if row.day >= today]

    for row, leaders in zip(past, cycle(data.sessions.past_leaders), strict=False):
        row.held = True
        _staff(db, row, leaders, ids)

    staffed = upcoming[: data.sessions.staffed_ahead]
    for index, (row, leaders) in enumerate(
        zip(staffed, cycle(data.sessions.upcoming_leaders), strict=False)
    ):
        if index == data.sessions.cancelled_upcoming.index:
            row.cancelled = True
            row.cancellation_reason = data.sessions.cancelled_upcoming.reason
        else:
            _staff(db, row, leaders, ids)


def _staff(db: Session, row: TrainingSessionRow, leaders: list[str], ids: dict[str, UUID]) -> None:
    db.add_all(SessionLeaderRow(session_id=row.id, person_id=ids[name]) for name in leaders)
