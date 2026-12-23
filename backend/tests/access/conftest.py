"""Storage in two forms: in memory, and PostgreSQL in a container.

Every test that takes `storage` runs against both, so the fakes used by the fast
tests cannot drift from the real thing.
"""

from dataclasses import dataclass
from typing import Protocol
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from shotokai_connect.access.articles import SqlArticleAccess
from shotokai_connect.access.embedding import NoEmbedder
from shotokai_connect.access.glossary import SqlGlossaryAccess
from shotokai_connect.access.ports import (
    ArticleAccess,
    GlossaryAccess,
    SearchAccess,
    TrainingAccess,
)
from shotokai_connect.access.search import SqlSearchAccess
from shotokai_connect.access.training import SqlTrainingAccess
from shotokai_connect.schema import PersonRow, RoleAssignmentRow
from shotokai_connect.utilities.security import Caller, Identities, Role
from shotokai_connect.utilities.sql import SqlIdentities
from tests.fakes.stores import (
    InMemoryArticleAccess,
    InMemoryGlossaryAccess,
    InMemoryPeople,
    InMemorySearchAccess,
    InMemoryTrainingAccess,
)


class PeopleFactory(Protocol):
    def add(self, name: str, *roles: Role, active: bool = True) -> Caller: ...


@dataclass
class SqlPeople:
    db: Session

    def add(self, name: str, *roles: Role, active: bool = True) -> Caller:
        person = PersonRow(id=uuid4(), display_name=name, active=active)
        self.db.add(person)
        self.db.flush()
        self.db.add_all(RoleAssignmentRow(person_id=person.id, role=role) for role in roles)
        self.db.flush()
        return Caller(person.id, name, frozenset(roles))


@dataclass
class Storage:
    people: PeopleFactory
    identities: Identities
    training: TrainingAccess
    articles: ArticleAccess
    glossary: GlossaryAccess
    search: SearchAccess


@pytest.fixture(params=["memory", pytest.param("postgres", marks=pytest.mark.integration)])
def storage(request: pytest.FixtureRequest) -> Storage:
    if request.param == "memory":
        people = InMemoryPeople()
        glossary = InMemoryGlossaryAccess()
        return Storage(
            people,
            people,
            InMemoryTrainingAccess(people),
            InMemoryArticleAccess(people),
            glossary,
            InMemorySearchAccess(glossary),
        )
    session: Session = request.getfixturevalue("db")
    return Storage(
        SqlPeople(session),
        SqlIdentities(session),
        SqlTrainingAccess(session),
        SqlArticleAccess(session),
        SqlGlossaryAccess(session),
        SqlSearchAccess(session, NoEmbedder()),
    )
