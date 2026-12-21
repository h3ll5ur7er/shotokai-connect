"""A real PostgreSQL for the tests that need one.

They carry the marker `integration` and need Docker; leave them out with
`pytest -m "not integration"`.
"""

from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session
from testcontainers.community.postgres import PostgresContainer

from shotokai_connect import migrations
from shotokai_connect.utilities.database import Database

POSTGRES_IMAGE = "pgvector/pgvector:0.8.7-pg17"


@pytest.fixture(scope="session")
def database() -> Iterator[Database]:
    """A migrated PostgreSQL, started once for the test run."""
    with PostgresContainer(POSTGRES_IMAGE, driver="psycopg") as postgres:
        url = postgres.get_connection_url()
        migrations.upgrade(url)
        yield Database(url)


@pytest.fixture
def db(database: Database) -> Iterator[Session]:
    """A session whose changes are undone after the test."""
    with database.engine.connect() as connection:
        outer = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session
        outer.rollback()
