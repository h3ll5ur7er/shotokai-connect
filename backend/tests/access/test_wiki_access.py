"""What ArticleAccess and SearchAccess promise, checked in memory and on PostgreSQL."""

from uuid import uuid4

from shotokai_connect.domain.wiki import ArticleStatus, Draft
from shotokai_connect.utilities.security import Role
from tests.access.conftest import Storage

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
