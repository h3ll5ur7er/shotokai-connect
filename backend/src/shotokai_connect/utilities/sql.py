"""The PostgreSQL side of the utilities that keep data of their own."""

from collections.abc import Mapping
from uuid import UUID

from sqlalchemy import ColumnElement, func, select
from sqlalchemy.orm import Session

from shotokai_connect.schema import AuditEntryRow, PersonRow, RoleAssignmentRow
from shotokai_connect.utilities.security import Caller, Role


class SqlIdentities:
    """Identities: active people and the roles assigned to them."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def caller(self, person_id: UUID) -> Caller | None:
        return next(iter(self._callers(PersonRow.id == person_id)), None)

    def callers(self) -> list[Caller]:
        return self._callers()

    def _callers(self, *conditions: ColumnElement[bool]) -> list[Caller]:
        roles = func.array_remove(func.array_agg(RoleAssignmentRow.role), None)
        rows = self._db.execute(
            select(PersonRow.id, PersonRow.display_name, roles)
            .outerjoin(RoleAssignmentRow, RoleAssignmentRow.person_id == PersonRow.id)
            .where(PersonRow.active, *conditions)
            .group_by(PersonRow.id)
            .order_by(PersonRow.display_name)
        )
        return [
            Caller(person_id, name, frozenset(Role(role) for role in assigned))
            for person_id, name, assigned in rows
        ]


class SqlAuditLog:
    def __init__(self, db: Session) -> None:
        self._db = db

    def record(
        self,
        actor: UUID,
        action: str,
        subject: UUID,
        detail: Mapping[str, object] | None = None,
    ) -> None:
        self._db.add(
            AuditEntryRow(actor=actor, action=action, subject=subject, detail=dict(detail or {}))
        )
