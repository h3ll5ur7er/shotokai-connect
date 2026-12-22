"""Merging rankings into one."""

from uuid import UUID, uuid4

from shotokai_connect.access.ranking import fuse
from shotokai_connect.domain.search import PassageHit

A, B, C, D = (uuid4() for _ in "ABCD")


def hit(subject: UUID, text: str = "") -> PassageHit:
    return PassageHit(subject, text, score=0.0)


def order(hits: list[PassageHit]) -> list[UUID]:
    return [h.subject_id for h in hits]


def test_one_ranking_keeps_its_order() -> None:
    assert order(fuse([[hit(A), hit(B), hit(C)]])) == [A, B, C]


def test_no_rankings_or_empty_ones_give_nothing() -> None:
    assert fuse([]) == []
    assert fuse([[], []]) == []


def test_what_both_rankings_list_comes_before_what_only_one_lists() -> None:
    by_spelling = [hit(A), hit(B)]
    by_meaning = [hit(C), hit(B)]

    assert order(fuse([by_spelling, by_meaning]))[0] == B


def test_first_places_come_before_later_places_whichever_ranking_they_are_from() -> None:
    by_spelling = [hit(A)]
    by_meaning = [hit(B), hit(C), hit(D)]

    fused = order(fuse([by_spelling, by_meaning]))

    assert set(fused[:2]) == {A, B}
    assert fused[2:] == [C, D]


def test_each_text_appears_once_with_the_passage_of_its_best_placement() -> None:
    by_spelling = [hit(B, "other"), hit(A, "second place")]
    by_meaning = [hit(A, "first place")]

    fused = fuse([by_spelling, by_meaning])

    assert order(fused) == [A, B]
    assert fused[0].text == "first place"
    assert fused[0].score > fused[1].score > 0
