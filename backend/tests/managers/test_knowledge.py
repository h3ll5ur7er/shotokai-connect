"""KnowledgeManager: writing and finding articles (US-30, US-33, US-34, AC-5)."""

from uuid import uuid4

import pytest

from shotokai_connect.domain.errors import Invalid, NotFound
from shotokai_connect.domain.wiki import ArticleStatus, Draft, Finding
from shotokai_connect.managers.knowledge import KnowledgeManager
from shotokai_connect.utilities.security import Role
from tests.fakes.stores import (
    InMemoryArticleAccess,
    InMemoryPeople,
    InMemorySearchAccess,
    RecordingAuditLog,
)

MAE_GERI = Draft(
    "Mae-Geri: Hüfte und Standbein",
    "Der Mae-Geri ist ein gerader Fusstritt nach vorne.\n\n"
    "Das Knie des Standbeins bleibt leicht gebeugt.",
    ("Mae-Geri", "Kihon"),
)
KIHON = Draft(
    "Kihon für Erwachsene",
    "Wir beginnen mit lockerem Laufen.\n\nDanach üben wir zehnmal Mae Geri pro Seite.",
    ("Kihon",),
)
WARM_UP = Draft("Aufwärmen", "Zuerst kreisen wir die Schultern und lockern die Hüfte.", ())


class Stage:
    def __init__(self) -> None:
        self.people = InMemoryPeople()
        self.articles = InMemoryArticleAccess(self.people)
        self.index = InMemorySearchAccess()
        self.audit = RecordingAuditLog()
        self.manager = KnowledgeManager(self.articles, self.index, self.audit)
        self.anna = self.people.add("Anna Keller", Role.MEMBER)


@pytest.fixture
def stage() -> Stage:
    stage = Stage()
    for draft in (MAE_GERI, KIHON, WARM_UP):
        stage.manager.write(stage.anna, draft)
    return stage


def titles(findings: list[Finding]) -> list[str]:
    return [finding.article.title for finding in findings]


# --- writing


def test_a_written_article_is_new_carries_its_author_and_is_recorded(stage: Stage) -> None:
    article = stage.manager.write(stage.anna, Draft("Kumite", "Distanz finden.", ("Kumite",)))

    assert article.status is ArticleStatus.NEW
    assert article.author.display_name == "Anna Keller"
    assert stage.manager.article(article.id) == article
    assert stage.audit.entries[-1].action == "article.written"
    assert stage.audit.entries[-1].subject == article.id


def test_title_and_tags_are_trimmed_and_empty_tags_dropped(stage: Stage) -> None:
    article = stage.manager.write(stage.anna, Draft("  Kumite ", "Text.", (" Kumite ", " ")))

    assert (article.title, article.tags) == ("Kumite", ("Kumite",))


@pytest.mark.parametrize(
    "draft", [Draft(" ", "Text."), Draft("Titel", "  "), Draft("T" * 201, "x")]
)
def test_an_article_needs_a_title_of_sensible_length_and_a_text(stage: Stage, draft: Draft) -> None:
    with pytest.raises(Invalid):
        stage.manager.write(stage.anna, draft)


def test_an_unknown_article_is_not_found(stage: Stage) -> None:
    with pytest.raises(NotFound):
        stage.manager.article(uuid4())


# --- finding


@pytest.mark.parametrize("spelling", ["Mae-Geri", "mae geri", "MAEGERI"])
def test_a_term_is_found_in_tags_titles_and_text_whatever_the_spelling(
    stage: Stage, spelling: str
) -> None:
    found = stage.manager.search(spelling)

    assert sorted(titles(found)) == ["Kihon für Erwachsene", "Mae-Geri: Hüfte und Standbein"]


def test_a_finding_shows_the_passage_that_holds_the_term(stage: Stage) -> None:
    (finding,) = [
        f for f in stage.manager.search("Mae-Geri") if f.article.title.startswith("Kihon")
    ]

    assert finding.passage == "Danach üben wir zehnmal Mae Geri pro Seite."


def test_an_article_found_by_its_tag_shows_how_it_begins(stage: Stage) -> None:
    """ "Kihon" is a tag of the Mae-Geri article and stands nowhere in its text."""
    found = {f.article.title: f.passage for f in stage.manager.search("Kihon")}

    assert found["Mae-Geri: Hüfte und Standbein"] == (
        "Der Mae-Geri ist ein gerader Fusstritt nach vorne."
    )
    assert "Kihon für Erwachsene" in found


def test_several_words_find_the_article_that_has_them_all(stage: Stage) -> None:
    assert titles(stage.manager.search("Knie Standbein")) == ["Mae-Geri: Hüfte und Standbein"]


def test_what_no_article_mentions_is_not_found(stage: Stage) -> None:
    assert stage.manager.search("Zebra") == []


def test_without_a_search_text_all_articles_come_by_title_with_their_beginning(
    stage: Stage,
) -> None:
    found = stage.manager.search("  ")

    assert titles(found) == ["Aufwärmen", "Kihon für Erwachsene", "Mae-Geri: Hüfte und Standbein"]
    assert found[0].passage == "Zuerst kreisen wir die Schultern und lockern die Hüfte."


def test_a_search_text_too_short_to_compare_finds_nothing(stage: Stage) -> None:
    assert stage.manager.search("ab") == []


def test_an_overlong_search_text_is_refused(stage: Stage) -> None:
    with pytest.raises(Invalid):
        stage.manager.search("x" * 101)


def test_a_deleted_article_is_neither_found_nor_listed(stage: Stage) -> None:
    kihon = next(f.article for f in stage.manager.search("") if f.article.title.startswith("Kihon"))
    stage.articles.set_status(kihon.id, ArticleStatus.DELETED)

    assert titles(stage.manager.search("Mae-Geri")) == ["Mae-Geri: Hüfte und Standbein"]
    assert "Kihon für Erwachsene" not in titles(stage.manager.search(""))
