"""The database schema. Only the access services, the SQL side of the utilities and the
migrations use it."""

from datetime import date, datetime, time
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, Index, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# Sizes of the vectors of the search index: access/spelling.py and access/embedding.py.
SPELLING_DIMENSIONS = 1024
MEANING_DIMENSIONS = 1024


class Base(DeclarativeBase):
    pass


class PersonRow(Base):
    __tablename__ = "person"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    display_name: Mapped[str] = mapped_column(String(120))
    active: Mapped[bool] = mapped_column(default=True)


class RoleAssignmentRow(Base):
    __tablename__ = "role_assignment"

    person_id: Mapped[UUID] = mapped_column(
        ForeignKey("person.id", ondelete="CASCADE"), primary_key=True
    )
    role: Mapped[str] = mapped_column(String(40), primary_key=True)


class SessionLeaderRow(Base):
    __tablename__ = "session_leader"

    session_id: Mapped[UUID] = mapped_column(
        ForeignKey("training_session.id", ondelete="CASCADE"), primary_key=True
    )
    person_id: Mapped[UUID] = mapped_column(ForeignKey("person.id"), primary_key=True)

    person: Mapped[PersonRow] = relationship(lazy="joined")


class TrainingSessionRow(Base):
    __tablename__ = "training_session"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    day: Mapped[date] = mapped_column(index=True)
    start_time: Mapped[time]
    end_time: Mapped[time]
    location: Mapped[str] = mapped_column(String(120))
    held: Mapped[bool] = mapped_column(default=False)
    cancelled: Mapped[bool] = mapped_column(default=False)
    cancellation_reason: Mapped[str | None] = mapped_column(String(200))
    origin: Mapped[str | None] = mapped_column(String(16), unique=True)
    note: Mapped[str] = mapped_column(Text, default="", server_default="")
    recorded_by: Mapped[UUID | None] = mapped_column(ForeignKey("person.id"))
    recorded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    leaders: Mapped[list[SessionLeaderRow]] = relationship(
        lazy="selectin", cascade="all, delete-orphan"
    )
    entries: Mapped[list[AttendanceEntryRow]] = relationship(lazy="selectin", viewonly=True)
    led_by: Mapped[list[AttendanceLeaderRow]] = relationship(lazy="selectin", viewonly=True)
    recorder: Mapped[PersonRow | None] = relationship(lazy="joined")


class SettingRow(Base):
    """Settings the managers maintain, one document per key."""

    __tablename__ = "setting"

    key: Mapped[str] = mapped_column(String(60), primary_key=True)
    value: Mapped[dict[str, object]] = mapped_column(JSONB)


class AuditEntryRow(Base):
    __tablename__ = "audit_entry"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actor: Mapped[UUID]
    action: Mapped[str] = mapped_column(String(60))
    subject: Mapped[UUID] = mapped_column(index=True)
    detail: Mapped[dict[str, object]] = mapped_column(JSONB)


class ArticleRow(Base):
    __tablename__ = "article"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    tags: Mapped[list[str]] = mapped_column(ARRAY(String(60)))
    status: Mapped[str] = mapped_column(String(20))
    author_id: Mapped[UUID] = mapped_column(ForeignKey("person.id"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    author: Mapped[PersonRow] = relationship(lazy="joined")


class GlossaryEntryRow(Base):
    """A karate term with other words for it. Read by the search to widen a search text."""

    __tablename__ = "glossary_entry"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    term: Mapped[str] = mapped_column(String(80))
    other_words: Mapped[list[str]] = mapped_column(ARRAY(String(80)))


class PassageRow(Base):
    """The search index: passages of articles and training notes, as two vectors each."""

    __tablename__ = "passage"
    __table_args__ = (
        Index(
            "passage_spelling",
            "spelling",
            postgresql_using="hnsw",
            postgresql_ops={"spelling": "vector_ip_ops"},
        ),
        Index(
            "passage_meaning",
            "meaning",
            postgresql_using="hnsw",
            postgresql_ops={"meaning": "vector_cosine_ops"},
        ),
    )

    kind: Mapped[str] = mapped_column(String(20), primary_key=True)
    subject_id: Mapped[UUID] = mapped_column(primary_key=True)
    position: Mapped[int] = mapped_column(primary_key=True)
    # What a finding shows, and what is compared (they differ for an article's heading).
    text: Mapped[str] = mapped_column(Text)
    compared: Mapped[str] = mapped_column(Text)
    spelling: Mapped[list[float]] = mapped_column(Vector(SPELLING_DIMENSIONS))
    # From the language model. Empty while the model has not seen the passage.
    meaning: Mapped[list[float] | None] = mapped_column(Vector(MEANING_DIMENSIONS))


class AttendanceEntryRow(Base):
    """A participant of a session: a person, or a guest by name. The id comes from the client."""

    __tablename__ = "attendance_entry"
    __table_args__ = (UniqueConstraint("session_id", "person_id"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    session_id: Mapped[UUID] = mapped_column(
        ForeignKey("training_session.id", ondelete="CASCADE"), index=True
    )
    person_id: Mapped[UUID | None] = mapped_column(ForeignKey("person.id"))
    guest_name: Mapped[str | None] = mapped_column(String(80))

    person: Mapped[PersonRow | None] = relationship(lazy="joined")


class AttendanceLeaderRow(Base):
    """Who led a session in fact, as opposed to who was planned (session_leader)."""

    __tablename__ = "attendance_leader"

    session_id: Mapped[UUID] = mapped_column(
        ForeignKey("training_session.id", ondelete="CASCADE"), primary_key=True
    )
    person_id: Mapped[UUID] = mapped_column(ForeignKey("person.id"), primary_key=True)

    person: Mapped[PersonRow] = relationship(lazy="joined")
