"""Plain data types of the wiki."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from shotokai_connect.domain.people import PersonRef


class ArticleStatus(StrEnum):
    """The states of the specification. Everything but DELETED is visible in the club."""

    NEW = "new"
    IN_REVIEW = "in-review"
    PUBLISHED = "published"
    IN_REVISION = "in-revision"
    DELETED = "deleted"


@dataclass(frozen=True)
class Draft:
    """What an author hands in."""

    title: str
    body: str
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class Article:
    id: UUID
    title: str
    body: str
    tags: tuple[str, ...]
    status: ArticleStatus
    author: PersonRef
    updated_at: datetime


@dataclass(frozen=True)
class Finding:
    """An article with the passage that made the search find it."""

    article: Article
    passage: str


@dataclass(frozen=True)
class GlossaryDraft:
    """A karate term with other words for it: other spellings and German descriptions."""

    term: str
    other_words: tuple[str, ...]


@dataclass(frozen=True)
class GlossaryEntry:
    id: UUID
    term: str
    other_words: tuple[str, ...]

    @property
    def names(self) -> tuple[str, ...]:
        """Everything the entry is known as, the term first."""
        return (self.term, *self.other_words)
