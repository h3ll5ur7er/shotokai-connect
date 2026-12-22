"""The search with a language model: meaning next to spelling. On PostgreSQL only.

The model is played by a stand-in that knows three subjects. What the real model
makes of real texts is tried by hand and noted in docs/Development.md.
"""

from collections.abc import Sequence
from uuid import uuid4

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from shotokai_connect.access.embedding import DIMENSIONS, NoEmbedder
from shotokai_connect.access.search import SqlSearchAccess
from shotokai_connect.domain.search import Indexed, Passage
from shotokai_connect.schema import PassageRow

pytestmark = pytest.mark.integration

NOTE = Indexed.TRAINING_NOTE
SUBJECTS = {
    "kick": ("mae-geri", "fusstritt", "yoko-geri", "tritt"),
    "form": ("kata", "heian", "ablauf"),
    "pair": ("kumite", "partner", "distanz"),
}


class SubjectModel:
    """A text points along the axis of each subject it names; unknown texts point elsewhere."""

    def __init__(self) -> None:
        self.asked: list[list[str]] = []

    def embed(self, texts: Sequence[str]) -> list[list[float]] | None:
        self.asked.append(list(texts))
        return [self._vector(text) for text in texts]

    def _vector(self, text: str) -> list[float]:
        vector = [0.0] * DIMENSIONS
        for axis, words in enumerate(SUBJECTS.values()):
            if any(word in text.lower() for word in words):
                vector[axis] = 1.0
        if not any(vector):
            vector[DIMENSIONS - 1] = 1.0
        return vector


@pytest.fixture
def model() -> SubjectModel:
    return SubjectModel()


@pytest.fixture
def search(db: Session, model: SubjectModel) -> SqlSearchAccess:
    return SqlSearchAccess(db, model)


def test_a_text_is_found_by_its_meaning_without_sharing_a_word(search: SqlSearchAccess) -> None:
    kick, form = uuid4(), uuid4()
    search.index(NOTE, kick, [Passage("Kihon: Mae-Geri, zehnmal pro Seite.")])
    search.index(NOTE, form, [Passage("Kata Heian Shodan.")])

    hits = search.find(NOTE, "Fusstritt", 10)

    assert [(hit.subject_id, hit.text) for hit in hits] == [
        (kick, "Kihon: Mae-Geri, zehnmal pro Seite.")
    ]


def test_what_spelling_and_meaning_agree_on_comes_first(search: SqlSearchAccess) -> None:
    by_meaning_only, by_both = uuid4(), uuid4()
    search.index(NOTE, by_meaning_only, [Passage("Yoko-Geri aus dem Stand.")])
    search.index(NOTE, by_both, [Passage("Mae-Geri am Partner.")])

    hits = search.find(NOTE, "Mae-Geri", 10)

    assert [hit.subject_id for hit in hits] == [by_both, by_meaning_only]


def test_what_is_not_alike_enough_in_meaning_is_not_found(search: SqlSearchAccess) -> None:
    search.index(NOTE, uuid4(), [Passage("Kata Heian Shodan.")])

    assert search.find(NOTE, "Zebra", 10) == []
    assert search.find(NOTE, "Kumite", 10) == []


def test_the_model_reads_what_is_compared_not_what_is_shown(
    search: SqlSearchAccess, model: SubjectModel
) -> None:
    search.index(
        Indexed.ARTICLE, uuid4(), [Passage("Der Anfang.", compared_as="Kumite: Distanz finden")]
    )

    assert model.asked == [["Kumite: Distanz finden"]]
    assert [hit.text for hit in search.find(Indexed.ARTICLE, "Partner", 10)] == ["Der Anfang."]


def test_a_text_with_nothing_to_compare_does_not_bother_the_model(
    search: SqlSearchAccess, model: SubjectModel
) -> None:
    assert search.find(NOTE, " ?! ", 10) == []
    assert model.asked == []


def test_without_the_model_passages_are_stored_and_found_by_spelling(db: Session) -> None:
    search = SqlSearchAccess(db, NoEmbedder())
    note = uuid4()

    search.index(NOTE, note, [Passage("Kihon: Mae-Geri.")])

    assert [hit.subject_id for hit in search.find(NOTE, "maegeri", 10)] == [note]
    assert search.find(NOTE, "Fusstritt", 10) == []
    assert db.scalar(select(func.count()).where(PassageRow.meaning.is_(None))) == 1


def test_the_model_catches_up_on_passages_it_has_not_seen(db: Session, model: SubjectModel) -> None:
    note = uuid4()
    SqlSearchAccess(db, NoEmbedder()).index(
        NOTE, note, [Passage("Kihon: Mae-Geri."), Passage("Dann Kata.")]
    )
    with_model = SqlSearchAccess(db, model)

    assert with_model.embed_missing() == 2
    assert with_model.embed_missing() == 0

    assert [hit.subject_id for hit in with_model.find(NOTE, "Fusstritt", 10)] == [note]


def test_catching_up_without_a_model_does_nothing(db: Session) -> None:
    search = SqlSearchAccess(db, NoEmbedder())
    search.index(NOTE, uuid4(), [Passage("Kihon: Mae-Geri.")])

    assert search.embed_missing() == 0
