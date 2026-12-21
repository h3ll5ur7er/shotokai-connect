"""Plain data types of the search index, which serves the wiki and the training notes."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class Indexed(StrEnum):
    """What kinds of text the index holds. A search stays within one kind."""

    ARTICLE = "article"
    TRAINING_NOTE = "training-note"


@dataclass(frozen=True)
class Passage:
    """A piece of a text as the search index keeps it."""

    text: str
    vector: Sequence[float]


@dataclass(frozen=True)
class PassageHit:
    """The best passage of one text: which text, the passage, and how well it matches."""

    subject_id: UUID
    text: str
    score: float
