"""What SearchAccess promises, checked in memory and on PostgreSQL (without a language model)."""

from uuid import UUID, uuid4

import pytest

from shotokai_connect.domain.search import Indexed, Passage
from shotokai_connect.domain.wiki import GlossaryDraft
from tests.access.conftest import Storage

ARTICLE, NOTE = Indexed.ARTICLE, Indexed.TRAINING_NOTE


@pytest.fixture
def texts(storage: Storage) -> tuple[Storage, dict[str, UUID]]:
    ids = {name: uuid4() for name in ("mae-geri", "kihon", "warm-up")}
    storage.search.index(
        ARTICLE,
        ids["mae-geri"],
        [
            Passage(
                "Der Fusstritt nach vorne.", compared_as="Mae-Geri: Hüfte und Standbein. Kihon"
            ),
            Passage("Das Knie des Standbeins bleibt leicht gebeugt."),
        ],
    )
    storage.search.index(
        ARTICLE,
        ids["kihon"],
        [
            Passage("Wir beginnen mit lockerem Laufen."),
            Passage("Danach üben wir zehnmal Mae Geri pro Seite."),
        ],
    )
    storage.search.index(ARTICLE, ids["warm-up"], [Passage("Wir kreisen die Schultern.")])
    return storage, ids


def found(storage: Storage, text: str, kind: Indexed = ARTICLE, limit: int = 10) -> dict[UUID, str]:
    return {hit.subject_id: hit.text for hit in storage.search.find(kind, text, limit)}


@pytest.mark.parametrize("spelling", ["Mae-Geri", "mae geri", "MAEGERI"])
def test_a_term_is_found_in_any_spelling_with_the_passage_that_holds_it(
    texts: tuple[Storage, dict[str, UUID]], spelling: str
) -> None:
    storage, ids = texts

    assert found(storage, spelling) == {
        ids["mae-geri"]: "Der Fusstritt nach vorne.",
        ids["kihon"]: "Danach üben wir zehnmal Mae Geri pro Seite.",
    }


def test_what_is_compared_can_differ_from_what_is_shown(
    texts: tuple[Storage, dict[str, UUID]],
) -> None:
    """An article is found by its title and tags, and shows how it begins."""
    storage, ids = texts

    assert found(storage, "Hüfte") == {ids["mae-geri"]: "Der Fusstritt nach vorne."}
    assert found(storage, "Fusstritt") == {}


def test_several_words_must_all_stand_in_one_passage(
    texts: tuple[Storage, dict[str, UUID]],
) -> None:
    storage, ids = texts

    assert found(storage, "Knie Standbeins") == {
        ids["mae-geri"]: "Das Knie des Standbeins bleibt leicht gebeugt."
    }
    assert found(storage, "Knie Schultern") == {}


def test_nothing_is_found_for_what_nobody_wrote_or_a_text_too_short_to_compare(
    texts: tuple[Storage, dict[str, UUID]],
) -> None:
    storage, _ = texts

    assert found(storage, "Zebra") == {}
    assert found(storage, "ab") == {}
    assert found(storage, "?!") == {}


def test_the_limit_cuts_the_list(texts: tuple[Storage, dict[str, UUID]]) -> None:
    storage, _ = texts

    assert len(storage.search.find(ARTICLE, "Mae-Geri", limit=1)) == 1


def test_indexing_again_replaces_and_indexing_nothing_removes(
    texts: tuple[Storage, dict[str, UUID]],
) -> None:
    storage, ids = texts

    storage.search.index(ARTICLE, ids["kihon"], [Passage("Heute nur Kata.")])
    storage.search.index(ARTICLE, ids["warm-up"], [])

    assert found(storage, "Mae-Geri") == {ids["mae-geri"]: "Der Fusstritt nach vorne."}
    assert found(storage, "Kata") == {ids["kihon"]: "Heute nur Kata."}
    assert found(storage, "Schultern") == {}


def test_a_search_stays_within_its_kind_of_text(texts: tuple[Storage, dict[str, UUID]]) -> None:
    storage, ids = texts
    storage.search.index(NOTE, ids["warm-up"], [Passage("Kihon: Mae-Geri, zehnmal.")])

    assert found(storage, "Mae-Geri", NOTE) == {ids["warm-up"]: "Kihon: Mae-Geri, zehnmal."}
    assert ids["warm-up"] not in found(storage, "Mae-Geri", ARTICLE)


# --- the glossary widens a search


def test_a_search_also_finds_what_the_glossary_knows_under_another_word(
    texts: tuple[Storage, dict[str, UUID]],
) -> None:
    storage, ids = texts
    assert found(storage, "Fusstritt") == {}

    storage.glossary.add(GlossaryDraft("Mae-Geri", ("Fusstritt nach vorne",)))

    assert found(storage, "Fusstritt") == {
        ids["mae-geri"]: "Der Fusstritt nach vorne.",
        ids["kihon"]: "Danach üben wir zehnmal Mae Geri pro Seite.",
    }


def test_the_glossary_works_from_the_term_to_its_other_words(
    texts: tuple[Storage, dict[str, UUID]],
) -> None:
    storage, ids = texts
    storage.glossary.add(GlossaryDraft("Kata-Guruma", ("Schultern kreisen",)))

    assert found(storage, "Kata Guruma") == {ids["warm-up"]: "Wir kreisen die Schultern."}


def test_what_was_typed_comes_before_what_the_glossary_adds(
    texts: tuple[Storage, dict[str, UUID]],
) -> None:
    storage, ids = texts
    storage.glossary.add(GlossaryDraft("Schultern", ("Standbein",)))

    hits = storage.search.find(ARTICLE, "Schultern", limit=10)

    assert [hit.subject_id for hit in hits] == [ids["warm-up"], ids["mae-geri"]]
