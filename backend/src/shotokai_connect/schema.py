"""The database schema. Only the access services, the SQL side of the utilities and the
migrations use it."""

from datetime import date, datetime, time
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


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
