"""Composition root: builds managers from their PostgreSQL-backed parts.

The functions are FastAPI dependencies. All of them share the unit of work of the
request, so a use case is stored as a whole or not at all. Tests replace them
through `app.dependency_overrides`.
"""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from shotokai_connect.access.articles import SqlArticleAccess
from shotokai_connect.access.embedding import HttpEmbedder, NoEmbedder
from shotokai_connect.access.glossary import SqlGlossaryAccess
from shotokai_connect.access.ports import Embedder
from shotokai_connect.access.search import SqlSearchAccess
from shotokai_connect.access.training import SqlTrainingAccess
from shotokai_connect.managers.attendance import AttendanceManager
from shotokai_connect.managers.knowledge import KnowledgeManager
from shotokai_connect.managers.membership import MembershipManager
from shotokai_connect.managers.training import TrainingManager
from shotokai_connect.settings import Settings
from shotokai_connect.utilities import clock
from shotokai_connect.utilities.security import Identities
from shotokai_connect.utilities.sql import SqlAuditLog, SqlIdentities


def embedder_for(configured: Settings) -> Embedder:
    """The language model if one is configured, else a stand-in that knows none."""
    return HttpEmbedder(configured.embedding_url) if configured.embedding_url else NoEmbedder()


def settings(request: Request) -> Settings:
    configured: Settings = request.app.state.settings
    return configured


def unit_of_work(request: Request) -> Iterator[Session]:
    with request.app.state.database.unit_of_work() as session:
        yield session


# scope="function": the unit of work is committed before the response is sent,
# so a failed commit can never hide behind a success answer.
UnitOfWork = Annotated[Session, Depends(unit_of_work, scope="function")]


def identities(db: UnitOfWork) -> Identities:
    return SqlIdentities(db)


def membership_manager(known: Annotated[Identities, Depends(identities)]) -> MembershipManager:
    return MembershipManager(known)


def training_manager(request: Request, db: UnitOfWork) -> TrainingManager:
    return TrainingManager(
        SqlTrainingAccess(db), SqlSearchAccess(db, request.app.state.embedder), SqlAuditLog(db)
    )


def attendance_manager(db: UnitOfWork) -> AttendanceManager:
    return AttendanceManager(
        SqlTrainingAccess(db), SqlIdentities(db), SqlAuditLog(db), clock.today, clock.now
    )


def knowledge_manager(request: Request, db: UnitOfWork) -> KnowledgeManager:
    return KnowledgeManager(
        SqlArticleAccess(db),
        SqlGlossaryAccess(db),
        SqlSearchAccess(db, request.app.state.embedder),
        SqlAuditLog(db),
    )
