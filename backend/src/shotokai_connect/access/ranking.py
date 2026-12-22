"""Merging rankings from several ways of comparing into one. Pure.

Reciprocal rank fusion: a text scores 1 / (K + rank) in every ranking that lists it,
and the scores add up. A text that two ways of comparing agree on rises; one that a
single way ranks first still comes before the middle of the other ranking. The method
needs no common scale between the rankings, only their order.
"""

from collections.abc import Sequence

from shotokai_connect.domain.search import PassageHit

K = 60


def fuse(rankings: Sequence[Sequence[PassageHit]]) -> list[PassageHit]:
    """One ranking, best first. Each text shows the passage of its best placement."""
    scores: dict[object, float] = {}
    best: dict[object, tuple[int, PassageHit]] = {}
    for ranking in rankings:
        for rank, hit in enumerate(ranking, start=1):
            scores[hit.subject_id] = scores.get(hit.subject_id, 0.0) + 1 / (K + rank)
            if hit.subject_id not in best or rank < best[hit.subject_id][0]:
                best[hit.subject_id] = (rank, hit)
    ordered = sorted(best, key=lambda subject: -scores[subject])
    return [
        PassageHit(best[subject][1].subject_id, best[subject][1].text, scores[subject])
        for subject in ordered
    ]
