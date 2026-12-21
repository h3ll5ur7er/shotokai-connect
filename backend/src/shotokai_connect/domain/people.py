"""Plain data types for people."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class PersonRef:
    """A person as other domains refer to them: who, and under which name."""

    id: UUID
    display_name: str


@dataclass(frozen=True)
class Person:
    id: UUID
    display_name: str
    active: bool = True

    @property
    def ref(self) -> PersonRef:
        return PersonRef(self.id, self.display_name)
