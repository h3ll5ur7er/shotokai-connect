"""What the API sends and accepts. Field names are camelCase on the wire."""

from datetime import date, datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from shotokai_connect.domain import training as domain
from shotokai_connect.domain.people import PersonRef
from shotokai_connect.domain.training import (
    CommandKind,
    Plan,
    SessionStatus,
    SkippedDate,
    TrainingSession,
)
from shotokai_connect.domain.wiki import Article as DomainArticle
from shotokai_connect.domain.wiki import ArticleStatus, Finding, GlossaryDraft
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
    note: str = Field(description="What the session is about. Plain text.")
    present: int | None = Field(description="Participants; null until attendance is recorded.")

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
            note=session.note,
            present=session.present,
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


class GlossaryEntry(ApiModel):
    """A karate term with other words for it. A search for one also finds the others."""

    id: UUID
    term: str
    other_words: list[str]


class GlossaryEntryIn(ApiModel):
    term: str = Field(description='The term as the club writes it, such as "Mae-Geri".')
    other_words: list[str] = Field(
        description="Other spellings and German descriptions, at least one."
    )

    def draft(self) -> GlossaryDraft:
        return GlossaryDraft(self.term, tuple(self.other_words))


class NoteIn(ApiModel):
    text: str = Field(max_length=2000, description="Empty takes the note away.")


class NoteFinding(ApiModel):
    """A session whose note holds the search text, with the passage that does."""

    session: Session
    passage: str

    @classmethod
    def of(cls, finding: domain.NoteFinding) -> NoteFinding:
        return cls(session=Session.of(finding.session), passage=finding.passage)


class Guest(ApiModel):
    id: UUID
    name: str


class Attendance(ApiModel):
    """Who was at a session. Those who led are kept apart from those who took part."""

    led_by: list[PersonName]
    members: list[PersonName]
    guests: list[Guest]
    recorded: bool
    recorded_by: PersonName | None
    recorded_at: datetime | None

    @classmethod
    def of(cls, attendance: domain.Attendance) -> Attendance:
        return cls(
            led_by=[PersonName.of(person) for person in attendance.led_by],
            members=[PersonName.of(person) for person in attendance.members],
            guests=[Guest(id=guest.id, name=guest.name) for guest in attendance.guests],
            recorded=attendance.recorded,
            recorded_by=PersonName.of(attendance.recorded_by) if attendance.recorded_by else None,
            recorded_at=attendance.recorded_at,
        )


class RosterEntry(ApiModel):
    id: UUID
    display_name: str
    can_lead: bool


class RecordingSheet(ApiModel):
    """What a client needs to record attendance, also without a connection later on."""

    session: Session
    roster: list[RosterEntry]
    attendance: Attendance

    @classmethod
    def of(cls, sheet: domain.RecordingSheet) -> RecordingSheet:
        return cls(
            session=Session.of(sheet.session),
            roster=[
                RosterEntry(
                    id=entry.person.id,
                    display_name=entry.person.display_name,
                    can_lead=entry.can_lead,
                )
                for entry in sheet.roster
            ],
            attendance=Attendance.of(sheet.attendance),
        )


class AttendanceCommand(ApiModel):
    """One change to an attendance list. Sending it again changes nothing more.

    Members and leaders are named by `personId`. A guest gets an `entryId` from the
    client, so that adding the same guest twice gives one entry.
    """

    kind: CommandKind
    person_id: UUID | None = None
    entry_id: UUID | None = None
    guest_name: str | None = Field(default=None, max_length=80)

    def to_domain(self) -> domain.AttendanceCommand:
        return domain.AttendanceCommand(self.kind, self.person_id, self.entry_id, self.guest_name)


class AttendanceCommands(ApiModel):
    commands: list[AttendanceCommand] = Field(max_length=200)
