"""Audit: who changed what and when. Entries are only ever added."""

from collections.abc import Mapping
from typing import Protocol
from uuid import UUID


class AuditLog(Protocol):
    def record(
        self,
        actor: UUID,
        action: str,
        subject: UUID,
        detail: Mapping[str, object] | None = None,
    ) -> None:
        """Adds an entry in the unit of work of the change it describes."""
        ...
