"""Plain data types of the wiki."""

from collections.abc import Sequence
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
class Passage:
    """A piece of an article as the search index keeps it."""

    text: str
    vector: Sequence[float]


@dataclass(frozen=True)
class PassageHit:
    article_id: UUID
    text: str
    score: float


@dataclass(frozen=True)
class Finding:
    """An article with the passage that made the search find it."""

    article: Article
    passage: str
