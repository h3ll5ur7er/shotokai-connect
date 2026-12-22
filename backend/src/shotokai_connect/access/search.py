"""SearchAccess on PostgreSQL with pgvector.

Texts are compared in two ways, and the two rankings are merged:

- by spelling (spelling.py): exact terms in any spelling, such as "Mae-Geri" and
  "maegeri". Always available.
- by meaning: a language model turns passages and search text into vectors
  (embedding.py), so that "Fusstritt nach vorne" finds a note about "Mae-Geri".
  Passages stored while the model was away have no such vector yet; `embed_missing`
  catches up.
"""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, delete, select
from sqlalchemy.orm import Session

from shotokai_connect.access import spelling
from shotokai_connect.access.ports import Embedder
from shotokai_connect.access.ranking import fuse
from shotokai_connect.domain.search import Indexed, Passage, PassageHit
from shotokai_connect.schema import PassageRow

# How alike in meaning a passage and the search text must be to count as a find:
# the cosine of their vectors. With BAAI/bge-m3 on German training notes, texts on
# another subject altogether reached 0.50 and paraphrases started at about 0.55.
# Tried on few texts; see docs/Development.md before changing the model or this number.
MEANING_CLOSE_ENOUGH = 0.55

# A text can match with several passages; looking at a few times the wanted
# number of passages is enough to fill the list with different texts.
_PASSAGES_PER_FINDING = 5


class SqlSearchAccess:
    def __init__(self, db: Session, embedder: Embedder) -> None:
        self._db = db
        self._embedder = embedder

    def index(self, kind: Indexed, subject_id: UUID, passages: Sequence[Passage]) -> None:
        self._db.execute(
            delete(PassageRow).where(PassageRow.kind == kind, PassageRow.subject_id == subject_id)
        )
        compared = [passage.compared for passage in passages]
        meanings = self._embedder.embed(compared) if compared else []
        self._db.add_all(
            PassageRow(
                kind=kind,
                subject_id=subject_id,
                position=position,
                text=passage.text,
                compared=passage.compared,
                spelling=spelling.passage_vector(passage.compared),
                meaning=meanings[position] if meanings is not None else None,
            )
            for position, passage in enumerate(passages)
        )
        self._db.flush()

    def find(self, kind: Indexed, text: str, limit: int) -> list[PassageHit]:
        rankings = [self._by_spelling(kind, text, limit), self._by_meaning(kind, text, limit)]
        return fuse(rankings)[:limit]

    def embed_missing(self, batch: int = 64) -> int:
        """Gives a meaning vector to passages that have none. Returns how many got one."""
        rows = self._db.scalars(
            select(PassageRow).where(PassageRow.meaning.is_(None)).limit(batch)
        ).all()
        meanings = self._embedder.embed([row.compared for row in rows]) if rows else None
        if meanings is None:
            return 0
        for row, meaning in zip(rows, meanings, strict=True):
            row.meaning = meaning
        self._db.flush()
        return len(rows)

    # --- the two ways of comparing

    def _by_spelling(self, kind: Indexed, text: str, limit: int) -> list[PassageHit]:
        query = spelling.query_vector(text)
        if not any(query):
            return []
        # pgvector's operator gives the negative inner product, so that best comes first.
        share_found = -PassageRow.spelling.max_inner_product(query)
        return self._best_per_text(kind, share_found, spelling.CLOSE_ENOUGH, limit)

    def _by_meaning(self, kind: Indexed, text: str, limit: int) -> list[PassageHit]:
        if not spelling.normalize(text):
            return []
        vectors = self._embedder.embed([text])
        if not vectors:
            return []
        likeness = 1 - PassageRow.meaning.cosine_distance(vectors[0])
        return self._best_per_text(kind, likeness, MEANING_CLOSE_ENOUGH, limit)

    def _best_per_text(
        self, kind: Indexed, score: ColumnElement[float], minimum: float, limit: int
    ) -> list[PassageHit]:
        rows = self._db.execute(
            select(PassageRow.subject_id, PassageRow.text, score.label("score"))
            .where(PassageRow.kind == kind, score >= minimum)
            .order_by(score.desc())
            .limit(limit * _PASSAGES_PER_FINDING)
        )
        best: dict[UUID, PassageHit] = {}
        for subject_id, text, found in rows:
            best.setdefault(subject_id, PassageHit(subject_id, text, float(found)))
        return list(best.values())[:limit]
