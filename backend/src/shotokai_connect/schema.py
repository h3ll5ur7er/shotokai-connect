"""The database schema. Only the access services, the SQL side of the utilities and the
migrations use it."""

from datetime import date, datetime, time
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# Size of the vectors of the search index: engines/content.py, DIMENSIONS.
EMBEDDING_DIMENSIONS = 1024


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

    leaders: Mapped[list[SessionLeaderRow]] = relationship(
        lazy="selectin", cascade="all, delete-orphan"
    )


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


class ArticlePassageRow(Base):
    """The search index: the passages of the articles as vectors."""

    __tablename__ = "article_passage"
    __table_args__ = (
        Index(
            "article_passage_embedding",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_ip_ops"},
        ),
    )

    article_id: Mapped[UUID] = mapped_column(
        ForeignKey("article.id", ondelete="CASCADE"), primary_key=True
    )
    position: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float]] = mapped_column(Vector(EMBEDDING_DIMENSIONS))
