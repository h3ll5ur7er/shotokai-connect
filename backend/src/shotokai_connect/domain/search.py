"""Plain data types of the search index, which serves the wiki and the training notes."""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class Indexed(StrEnum):
    """What kinds of text the index holds. A search stays within one kind."""

    ARTICLE = "article"
    TRAINING_NOTE = "training-note"


@dataclass(frozen=True)
class Passage:
    """A piece of a text for the search index.

    `text` is what a finding shows. It is also what is compared, unless
    `compared_as` says otherwise: an article's title and tags are compared, and
    its beginning is shown.
    """

    text: str
    compared_as: str | None = None

    @property
    def compared(self) -> str:
        return self.compared_as or self.text


@dataclass(frozen=True)
class PassageHit:
    """The best passage of one text: which text, the passage, and how well it matches."""

    subject_id: UUID
    text: str
    score: float
