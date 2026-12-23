"""Comparing texts by spelling: variants of a term are the same (WK-02, AC-5)."""

import math

import pytest

from shotokai_connect.access import spelling
from shotokai_connect.domain.search import normalize

# --- normalising


@pytest.mark.parametrize("variant", ["Mae-Geri", "Mae Geri", "maegeri", "MAE  GERI", "mae_geri"])
def test_spellings_of_one_term_become_the_same(variant: str) -> None:
    assert normalize(variant) == "maegeri"


def test_accents_and_long_vowels_do_not_matter() -> None:
    assert normalize("Dōjō") == normalize("Dojo") == "dojo"
    assert normalize("Hüfte") == "hufte"


# --- vectors

NAMING = "Danach üben wir zehnmal Mae Geri pro Seite, langsam und mit Kontrolle."
OTHER = "Wir beginnen mit lockerem Laufen und kreisen danach die Schultern."
ARTICLE = (
    "Der Mae-Geri ist ein gerader Fusstritt nach vorne. In diesem Beitrag beschreibe ich, "
    "worauf ich beim Standbein und bei der Hüfte achte."
)


def test_vectors_have_the_agreed_size() -> None:
    assert len(spelling.query_vector("Mae-Geri")) == spelling.DIMENSIONS
    assert len(spelling.passage_vector(NAMING)) == spelling.DIMENSIONS


def test_the_same_text_always_gives_the_same_vector() -> None:
    assert spelling.passage_vector(NAMING) == spelling.passage_vector(NAMING)


@pytest.mark.parametrize("query", ["Mae-Geri", "mae geri", "MAEGERI"])
def test_a_term_is_found_whole_in_any_spelling(query: str) -> None:
    assert math.isclose(spelling.share_found(query, NAMING), 1.0)
    assert math.isclose(spelling.share_found(query, ARTICLE), 1.0)


def test_a_passage_that_does_not_name_the_term_is_not_a_find() -> None:
    assert spelling.share_found("Mae-Geri", OTHER) < spelling.CLOSE_ENOUGH


def test_sharing_some_letters_is_not_a_find() -> None:
    """ "Distanz" shares "ist", "sta" and "tan" with "ist ein ... Standbein"."""
    assert spelling.share_found("Distanz", ARTICLE) < spelling.CLOSE_ENOUGH


def test_a_term_is_found_as_part_of_a_longer_word() -> None:
    assert math.isclose(spelling.share_found("Stand", ARTICLE), 1.0)


def test_several_words_are_found_when_the_passage_has_them_all_wherever_they_stand() -> None:
    assert math.isclose(spelling.share_found("Hüfte Fusstritt", ARTICLE), 1.0)
    assert spelling.share_found("Standbein Schulter", ARTICLE) < spelling.CLOSE_ENOUGH


def test_words_too_short_to_compare_are_passed_over() -> None:
    assert math.isclose(spelling.share_found("an Hüfte", ARTICLE), 1.0)


@pytest.mark.parametrize("query", ["", "?!", "ab"])
def test_a_search_text_under_three_letters_finds_nothing(query: str) -> None:
    assert spelling.share_found(query, NAMING) == 0
