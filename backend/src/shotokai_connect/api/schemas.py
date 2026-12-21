"""What the API sends and accepts. Field names are camelCase on the wire."""

from datetime import date, datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from shotokai_connect.domain.people import PersonRef
from shotokai_connect.domain.training import Plan, SessionStatus, SkippedDate, TrainingSession
from shotokai_connect.domain.wiki import Article as DomainArticle
from shotokai_connect.domain.wiki import ArticleStatus, Finding
from shotokai_connect.utilities.security import Caller, Permission, Role


class ApiModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, from_attributes=True, extra="forbid"
    )


class Problem(ApiModel):
    """An error, as RFC 9457 problem details. `code` is stable; react to it."""

    type: str = "about:blank"
    title: str
    status: int
    code: str
    detail: str = ""


class Health(ApiModel):
    status: str


class Persona(ApiModel):
    id: UUID
    display_name: str
    roles: list[Role]

    @classmethod
    def of(cls, caller: Caller) -> Persona:
        return cls(
            id=caller.person_id, display_name=caller.display_name, roles=sorted(caller.roles)
        )


class Me(Persona):
    permissions: list[Permission]

    @classmethod
    def of(cls, caller: Caller) -> Me:
        return cls(
            id=caller.person_id,
            display_name=caller.display_name,
            roles=sorted(caller.roles),
            permissions=sorted(caller.permissions),
        )


class PersonName(ApiModel):
    """A person as others see them: who, and under which name."""

    id: UUID
    display_name: str

    @classmethod
    def of(cls, person: PersonRef) -> PersonName:
        return cls(id=person.id, display_name=person.display_name)


class Session(ApiModel):
    id: UUID
    day: date
    start_time: time
    end_time: time
    location: str
    status: SessionStatus
    leaders: list[PersonName]
    cancellation_reason: str | None

    @classmethod
    def of(cls, session: TrainingSession) -> Session:
        return cls(
            id=session.id,
            day=session.day,
            start_time=session.start_time,
            end_time=session.end_time,
            location=session.location,
            status=session.status,
            leaders=[PersonName.of(leader) for leader in session.leaders],
            cancellation_reason=session.cancellation_reason,
        )


class HalfYearIn(ApiModel):
    year: int = Field(ge=2000, le=2100)
    half: int = Field(ge=1, le=2)


class Skipped(ApiModel):
    day: date
    reason: str

    @classmethod
    def of(cls, skipped: SkippedDate) -> Skipped:
        return cls(day=skipped.day, reason=skipped.reason)


class PlanSummary(ApiModel):
    """What generating a half-year creates, or has created."""

    year: int
    half: int
    session_count: int
    already_planned: int
    holidays: list[Skipped]
    optional: list[Skipped]

    @classmethod
    def of(cls, plan: Plan) -> PlanSummary:
        return cls(
            year=plan.period.year,
            half=plan.period.half,
            session_count=len(plan.to_create),
            already_planned=plan.already_planned,
            holidays=[Skipped.of(s) for s in plan.holidays],
            optional=[Skipped.of(s) for s in plan.optional],
        )


class ArticleFinding(ApiModel):
    """An article in a list: enough to choose it, and the passage that was found."""

    id: UUID
    title: str
    tags: list[str]
    status: ArticleStatus
    author: PersonName
    passage: str

    @classmethod
    def of(cls, finding: Finding) -> ArticleFinding:
        article = finding.article
        return cls(
            id=article.id,
            title=article.title,
            tags=list(article.tags),
            status=article.status,
            author=PersonName.of(article.author),
            passage=finding.passage,
        )


class Article(ApiModel):
    id: UUID
    title: str
    body: str = Field(description="Plain text. Blank lines separate paragraphs.")
    tags: list[str]
    status: ArticleStatus
    author: PersonName
    updated_at: datetime

    @classmethod
    def of(cls, article: DomainArticle) -> Article:
        return cls(
            id=article.id,
            title=article.title,
            body=article.body,
            tags=list(article.tags),
            status=article.status,
            author=PersonName.of(article.author),
            updated_at=article.updated_at,
        )
