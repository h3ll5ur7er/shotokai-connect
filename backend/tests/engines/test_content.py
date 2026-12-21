"""ContentEngine: spelling variants, passages and vectors for the wiki search (WK-02, AC-5)."""

import math

import pytest

from shotokai_connect.engines import content


def share_found(query: str, passage: str) -> float:
    """The share of the search text that the passage contains."""
    pairs = zip(content.embed_query(query), content.embed_passage(passage), strict=True)
    return sum(q * p for q, p in pairs)


# --- normalising


@pytest.mark.parametrize("spelling", ["Mae-Geri", "Mae Geri", "maegeri", "MAE  GERI", "mae_geri"])
def test_spellings_of_one_term_become_the_same(spelling: str) -> None:
    assert content.normalize(spelling) == "maegeri"


def test_accents_and_long_vowels_do_not_matter() -> None:
    assert content.normalize("Dōjō") == content.normalize("Dojo") == "dojo"
    assert content.normalize("Hüfte") == "hufte"


# --- passages


def test_a_short_text_is_one_passage() -> None:
    assert content.passages("Der Mae-Geri ist ein gerader Fusstritt.") == [
        "Der Mae-Geri ist ein gerader Fusstritt."
    ]


def test_sentences_are_gathered_into_passages_of_readable_length() -> None:
    sentence = "Das Knie des Standbeins bleibt leicht gebeugt und die Ferse am Boden."
    text = " ".join([sentence] * 8)

    found = content.passages(text)

    assert len(found) > 1
    assert all(len(passage) <= content.PASSAGE_LENGTH for passage in found)
    assert " ".join(found) == text


def test_paragraphs_are_never_joined() -> None:
    assert content.passages("Erster Absatz.\n\nZweiter Absatz.") == [
        "Erster Absatz.",
        "Zweiter Absatz.",
    ]


def test_a_sentence_longer_than_a_passage_is_cut_at_a_word() -> None:
    text = "wort " * 100

    found = content.passages(text)

    assert all(len(passage) <= content.PASSAGE_LENGTH for passage in found)
    assert all(set(passage.split()) == {"wort"} for passage in found)


def test_nothing_gives_no_passages() -> None:
    assert content.passages("  \n\n ") == []


# --- vectors

NAMING = "Danach üben wir zehnmal Mae Geri pro Seite, langsam und mit Kontrolle."
OTHER = "Wir beginnen mit lockerem Laufen und kreisen danach die Schultern."
ARTICLE = (
    "Der Mae-Geri ist ein gerader Fusstritt nach vorne. In diesem Beitrag beschreibe ich, "
    "worauf ich beim Standbein und bei der Hüfte achte."
)


def test_vectors_have_the_agreed_size() -> None:
    assert len(content.embed_query("Mae-Geri")) == content.DIMENSIONS
    assert len(content.embed_passage(NAMING)) == content.DIMENSIONS


def test_the_same_text_always_gives_the_same_vector() -> None:
    assert content.embed_passage(NAMING) == content.embed_passage(NAMING)


@pytest.mark.parametrize("query", ["Mae-Geri", "mae geri", "MAEGERI"])
def test_a_term_is_found_whole_in_any_spelling(query: str) -> None:
    assert math.isclose(share_found(query, NAMING), 1.0)
    assert math.isclose(share_found(query, ARTICLE), 1.0)


def test_a_passage_that_does_not_name_the_term_is_not_a_find() -> None:
    assert share_found("Mae-Geri", OTHER) < content.CLOSE_ENOUGH


def test_sharing_some_letters_is_not_a_find() -> None:
    """ "Distanz" shares "ist", "sta" and "tan" with "ist ein ... Standbein"."""
    assert share_found("Distanz", ARTICLE) < content.CLOSE_ENOUGH


def test_a_term_is_found_as_part_of_a_longer_word() -> None:
    assert math.isclose(share_found("Stand", ARTICLE), 1.0)


def test_several_words_are_found_when_the_passage_has_them_all_wherever_they_stand() -> None:
    assert math.isclose(share_found("Hüfte Fusstritt", ARTICLE), 1.0)
    assert share_found("Standbein Schulter", ARTICLE) < content.CLOSE_ENOUGH


def test_words_too_short_to_compare_are_passed_over() -> None:
    assert math.isclose(share_found("an Hüfte", ARTICLE), 1.0)


@pytest.mark.parametrize("query", ["", "?!", "ab"])
def test_a_search_text_under_three_letters_finds_nothing(query: str) -> None:
    assert share_found(query, NAMING) == 0
