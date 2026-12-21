"""The parts that only exist on PostgreSQL: migrations, unit of work, audit."""

from uuid import UUID, uuid4

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from pgvector.sqlalchemy import Vector
from sqlalchemy import select
from sqlalchemy.orm import Session

from shotokai_connect.schema import AuditEntryRow, Base, PersonRow
from shotokai_connect.utilities.database import Database
from shotokai_connect.utilities.sql import SqlAuditLog

pytestmark = pytest.mark.integration


def test_the_migrations_build_exactly_the_schema_the_code_expects(database: Database) -> None:
    with database.engine.connect() as connection:
        # Tells the comparison what the column type "vector" is.
        connection.dialect.ischema_names["vector"] = Vector  # type: ignore[attr-defined]
        differences = compare_metadata(MigrationContext.configure(connection), Base.metadata)

    assert differences == []


def test_an_audit_entry_keeps_who_what_and_when(db: Session) -> None:
    actor, subject = uuid4(), uuid4()

    SqlAuditLog(db).record(actor, "session.leader-added", subject, {"person": str(actor)})
    db.flush()

    entry = db.scalars(select(AuditEntryRow)).one()
    assert (entry.actor, entry.action, entry.subject) == (actor, "session.leader-added", subject)
    assert entry.detail == {"person": str(actor)}
    assert entry.at is not None


def write_then_fail(database: Database, person_id: UUID) -> None:
    with database.unit_of_work() as session:
        session.add(PersonRow(id=person_id, display_name="Halb Gespeichert", active=True))
        session.flush()
        raise RuntimeError("something went wrong after the first write")


def test_a_failed_unit_of_work_stores_nothing(database: Database) -> None:
    person_id = uuid4()

    with pytest.raises(RuntimeError):
        write_then_fail(database, person_id)

    with database.unit_of_work() as session:
        assert session.get(PersonRow, person_id) is None
