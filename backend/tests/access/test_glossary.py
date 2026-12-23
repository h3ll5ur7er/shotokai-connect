"""The glossary: which other words a search text stands for, and the store behind it."""

from uuid import uuid4

import pytest

from shotokai_connect.access.glossary import MAX_OTHER_SEARCHES, other_words_for
from shotokai_connect.domain.wiki import GlossaryDraft, GlossaryEntry
from tests.access.conftest import Storage


def entry(term: str, *other_words: str) -> GlossaryEntry:
    return GlossaryEntry(uuid4(), term, other_words)


KICKS = [
    entry("Mae-Geri", "Fusstritt nach vorne", "gerader Fusstritt"),
    entry("Yoko-Geri", "Fusstritt zur Seite"),
]
GLOSSARY = [*KICKS, entry("Kata", "Form"), entry("Oi-Zuki", "Oi-Tsuki", "Fauststoss im Schritt")]


# --- which other words a search text stands for


@pytest.mark.parametrize("text", ["Mae-Geri", "mae geri", "MAEGERI"])
def test_a_term_in_any_spelling_stands_for_its_other_words(text: str) -> None:
    assert other_words_for(text, GLOSSARY) == ["Fusstritt nach vorne", "gerader Fusstritt"]


def test_another_word_stands_for_the_term_and_the_remaining_words() -> None:
    assert other_words_for("Oi-Tsuki", GLOSSARY) == ["Oi-Zuki", "Fauststoss im Schritt"]


def test_a_word_shared_by_several_entries_stands_for_all_their_terms() -> None:
    """The other words that hold the search text are left out: the search finds them anyway."""
    assert other_words_for("Fusstritt", GLOSSARY) == ["Mae-Geri", "Yoko-Geri"]


@pytest.mark.parametrize("text", ["Fusstritte", "Tritt"])
def test_a_part_or_another_ending_of_a_word_is_enough(text: str) -> None:
    assert other_words_for(text, GLOSSARY) == ["Mae-Geri", "Yoko-Geri"]


def test_more_exact_words_narrow_it_down() -> None:
    assert other_words_for("Fusstritt zur Seite", GLOSSARY) == ["Yoko-Geri"]


def test_a_name_among_other_words_is_recognised() -> None:
    assert other_words_for("Kata für Kinder", GLOSSARY) == ["Form"]
    assert other_words_for("Wann zuletzt Mae Geri?", GLOSSARY) == [
        "Fusstritt nach vorne",
        "gerader Fusstritt",
    ]


@pytest.mark.parametrize("text", ["Formular", "Katalog", "Informatik", "Zebra", "ab", ""])
def test_a_longer_or_unrelated_word_stands_for_nothing(text: str) -> None:
    assert other_words_for(text, GLOSSARY) == []


def test_the_number_of_other_words_is_limited() -> None:
    many = [entry(f"Technik {number}", "Fusstritt") for number in range(30)]

    assert len(other_words_for("Fusstritt", many)) == MAX_OTHER_SEARCHES


# --- the store, in memory and on PostgreSQL


def test_entries_are_listed_by_term(storage: Storage) -> None:
    storage.glossary.add(GlossaryDraft("Yoko-Geri", ("Fusstritt zur Seite",)))
    added = storage.glossary.add(GlossaryDraft("Kata", ("Form", "Ablauf")))

    assert [e.term for e in storage.glossary.entries()] == ["Kata", "Yoko-Geri"]
    assert storage.glossary.entry(added.id) == GlossaryEntry(added.id, "Kata", ("Form", "Ablauf"))


def test_an_entry_can_be_changed_and_removed(storage: Storage) -> None:
    kata = storage.glossary.add(GlossaryDraft("Kata", ("Form",)))
    kumite = storage.glossary.add(GlossaryDraft("Kumite", ("Partnerübung",)))

    storage.glossary.change(kata.id, GlossaryDraft("Kata", ("Form", "Ablauf")))
    storage.glossary.remove(kumite.id)

    assert storage.glossary.entries() == [GlossaryEntry(kata.id, "Kata", ("Form", "Ablauf"))]
    assert storage.glossary.entry(kumite.id) is None


def test_an_unknown_entry_is_none_and_removing_it_changes_nothing(storage: Storage) -> None:
    assert storage.glossary.entry(uuid4()) is None

    storage.glossary.remove(uuid4())

    assert storage.glossary.entries() == []
