"""SearchAccess on PostgreSQL with pgvector."""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from shotokai_connect.domain.wiki import Passage, PassageHit
from shotokai_connect.schema import ArticlePassageRow

# An article can match with several passages; looking at a few times the wanted
# number of passages is enough to fill the list with different articles.
_PASSAGES_PER_FINDING = 5


class SqlSearchAccess:
    def __init__(self, db: Session) -> None:
        self._db = db

    def index(self, article_id: UUID, passages: Sequence[Passage]) -> None:
        self._db.execute(
            delete(ArticlePassageRow).where(ArticlePassageRow.article_id == article_id)
        )
        self._db.add_all(
            ArticlePassageRow(
                article_id=article_id, position=position, text=p.text, embedding=list(p.vector)
            )
            for position, p in enumerate(passages)
        )
        self._db.flush()

    def find(self, query: Sequence[float], minimum: float, limit: int) -> list[PassageHit]:
        # pgvector orders by the negative inner product, so that the best comes first.
        distance = ArticlePassageRow.embedding.max_inner_product(list(query))
        rows = self._db.execute(
            select(ArticlePassageRow.article_id, ArticlePassageRow.text, (-distance).label("score"))
            .where(distance <= -minimum)
            .order_by(distance)
            .limit(limit * _PASSAGES_PER_FINDING)
        )
        best: dict[UUID, PassageHit] = {}
        for article_id, text, score in rows:
            best.setdefault(article_id, PassageHit(article_id, text, float(score)))
        return list(best.values())[:limit]
