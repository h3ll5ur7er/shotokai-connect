"""SearchAccess on PostgreSQL with pgvector."""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from shotokai_connect.domain.search import Indexed, Passage, PassageHit
from shotokai_connect.schema import PassageRow

# A text can match with several passages; looking at a few times the wanted
# number of passages is enough to fill the list with different texts.
_PASSAGES_PER_FINDING = 5


class SqlSearchAccess:
    def __init__(self, db: Session) -> None:
        self._db = db

    def index(self, kind: Indexed, subject_id: UUID, passages: Sequence[Passage]) -> None:
        self._db.execute(
            delete(PassageRow).where(PassageRow.kind == kind, PassageRow.subject_id == subject_id)
        )
        self._db.add_all(
            PassageRow(
                kind=kind,
                subject_id=subject_id,
                position=position,
                text=p.text,
                embedding=list(p.vector),
            )
            for position, p in enumerate(passages)
        )
        self._db.flush()

    def find(
        self, kind: Indexed, query: Sequence[float], minimum: float, limit: int
    ) -> list[PassageHit]:
        # pgvector orders by the negative inner product, so that the best comes first.
        distance = PassageRow.embedding.max_inner_product(list(query))
        rows = self._db.execute(
            select(PassageRow.subject_id, PassageRow.text, (-distance).label("score"))
            .where(PassageRow.kind == kind, distance <= -minimum)
            .order_by(distance)
            .limit(limit * _PASSAGES_PER_FINDING)
        )
        best: dict[UUID, PassageHit] = {}
        for subject_id, text, score in rows:
            best.setdefault(subject_id, PassageHit(subject_id, text, float(score)))
        return list(best.values())[:limit]
