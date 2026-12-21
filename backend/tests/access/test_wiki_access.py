"""What ArticleAccess and SearchAccess promise, checked in memory and on PostgreSQL."""

from uuid import UUID, uuid4

import pytest

from shotokai_connect.domain.search import Indexed, Passage
from shotokai_connect.domain.wiki import ArticleStatus, Draft
from shotokai_connect.engines.content import DIMENSIONS
from shotokai_connect.utilities.security import Role
from tests.access.conftest import Storage

Indexed_ = tuple[Storage, list[UUID]]


def vector(*ones: int) -> list[float]:
    """A vector with 1 at the given places."""
    return [1.0 if place in ones else 0.0 for place in range(DIMENSIONS)]


def query(*places: int) -> list[float]:
    return [1.0 / len(places) if place in places else 0.0 for place in range(DIMENSIONS)]


# --- articles


def test_an_added_article_is_new_and_comes_back_whole(storage: Storage) -> None:
    anna = storage.people.add("Anna Keller", Role.MEMBER)

    added = storage.articles.add(
        Draft("Kumite", "Distanz finden.", ("Kumite", "Distanz")), anna.person_id
    )

    assert (added.title, added.body, added.tags) == (
        "Kumite",
        "Distanz finden.",
        ("Kumite", "Distanz"),
    )
    assert added.status is ArticleStatus.NEW
    assert added.author.display_name == "Anna Keller"
    assert added.updated_at.tzinfo is not None
    assert storage.articles.article(added.id) == added


def test_articles_come_by_title_all_or_only_the_named(storage: Storage) -> None:
    anna = storage.people.add("Anna Keller", Role.MEMBER)
    kumite = storage.articles.add(Draft("Kumite", "x"), anna.person_id)
    kata = storage.articles.add(Draft("Kata", "x"), anna.person_id)
    storage.articles.add(Draft("Kihon", "x"), anna.person_id)

    assert [a.title for a in storage.articles.articles()] == ["Kata", "Kihon", "Kumite"]
    assert [a.title for a in storage.articles.articles({kumite.id, kata.id})] == ["Kata", "Kumite"]
    assert storage.articles.articles(set()) == []


def test_a_status_change_shows_and_a_deleted_article_is_gone_for_readers(storage: Storage) -> None:
    anna = storage.people.add("Anna Keller", Role.MEMBER)
    article = storage.articles.add(Draft("Kumite", "x"), anna.person_id)

    storage.articles.set_status(article.id, ArticleStatus.PUBLISHED)
    published = storage.articles.article(article.id)
    assert published is not None
    assert published.status is ArticleStatus.PUBLISHED

    storage.articles.set_status(article.id, ArticleStatus.DELETED)
    assert storage.articles.article(article.id) is None
    assert storage.articles.articles() == []


def test_an_unknown_article_is_none(storage: Storage) -> None:
    assert storage.articles.article(uuid4()) is None


# --- search

ARTICLE, NOTE = Indexed.ARTICLE, Indexed.TRAINING_NOTE


@pytest.fixture
def indexed(storage: Storage) -> Indexed_:
    ids = [uuid4() for _ in "ABC"]
    storage.search.index(
        ARTICLE, ids[0], [Passage("a: far", vector(9)), Passage("a: whole", vector(1, 2, 3))]
    )
    storage.search.index(ARTICLE, ids[1], [Passage("b: half", vector(1, 2, 7))])
    storage.search.index(ARTICLE, ids[2], [Passage("c: nothing", vector(8))])
    return storage, ids


def test_finding_gives_the_best_passage_of_each_text_best_first(indexed: Indexed_) -> None:
    storage, ids = indexed

    hits = storage.search.find(ARTICLE, query(1, 2, 3, 4), minimum=0.4, limit=10)

    assert [(hit.subject_id, hit.text) for hit in hits] == [
        (ids[0], "a: whole"),
        (ids[1], "b: half"),
    ]
    assert [round(hit.score, 2) for hit in hits] == [0.75, 0.5]


def test_the_minimum_and_the_limit_cut_the_list(indexed: Indexed_) -> None:
    storage, ids = indexed

    assert [h.subject_id for h in storage.search.find(ARTICLE, query(1, 2, 3, 4), 0.6, 10)] == [
        ids[0]
    ]
    assert [h.subject_id for h in storage.search.find(ARTICLE, query(1, 2, 3, 4), 0.4, 1)] == [
        ids[0]
    ]
    assert storage.search.find(ARTICLE, query(5), 0.1, 10) == []


def test_indexing_again_replaces_and_indexing_nothing_removes(indexed: Indexed_) -> None:
    storage, ids = indexed

    storage.search.index(ARTICLE, ids[0], [Passage("a: new", vector(5))])
    storage.search.index(ARTICLE, ids[1], [])

    assert [hit.text for hit in storage.search.find(ARTICLE, query(5), 0.5, 10)] == ["a: new"]
    assert storage.search.find(ARTICLE, query(1, 2, 3, 4), 0.4, 10) == []


def test_a_search_stays_within_its_kind_of_text(indexed: Indexed_) -> None:
    storage, ids = indexed
    storage.search.index(NOTE, ids[0], [Passage("note of the same id", vector(1, 2, 3, 4))])

    notes = storage.search.find(NOTE, query(1, 2, 3, 4), 0.4, 10)
    articles = storage.search.find(ARTICLE, query(1, 2, 3, 4), 0.4, 10)

    assert [hit.text for hit in notes] == ["note of the same id"]
    assert [hit.text for hit in articles] == ["a: whole", "b: half"]
