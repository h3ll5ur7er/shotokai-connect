"""ArticleAccess on PostgreSQL."""

from collections.abc import Collection
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from shotokai_connect.domain.people import PersonRef
from shotokai_connect.domain.wiki import Article, ArticleStatus, Draft
from shotokai_connect.schema import ArticleRow


class SqlArticleAccess:
    def __init__(self, db: Session) -> None:
        self._db = db

    def add(self, draft: Draft, author_id: UUID) -> Article:
        row = ArticleRow(
            title=draft.title,
            body=draft.body,
            tags=list(draft.tags),
            status=ArticleStatus.NEW,
            author_id=author_id,
        )
        self._db.add(row)
        self._db.flush()
        self._db.refresh(row)
        return _article_from_row(row)

    def set_status(self, article_id: UUID, status: ArticleStatus) -> None:
        self._db.execute(
            update(ArticleRow).where(ArticleRow.id == article_id).values(status=status)
        )

    def article(self, article_id: UUID) -> Article | None:
        return next(iter(self.articles({article_id})), None)

    def articles(self, ids: Collection[UUID] | None = None) -> list[Article]:
        query = select(ArticleRow).where(ArticleRow.status != ArticleStatus.DELETED)
        if ids is not None:
            query = query.where(ArticleRow.id.in_(ids))
        rows = self._db.scalars(
            query.order_by(ArticleRow.title).execution_options(populate_existing=True)
        )
        return [_article_from_row(row) for row in rows]


def _article_from_row(row: ArticleRow) -> Article:
    return Article(
        id=row.id,
        title=row.title,
        body=row.body,
        tags=tuple(row.tags),
        status=ArticleStatus(row.status),
        author=PersonRef(row.author.id, row.author.display_name),
        updated_at=row.updated_at,
    )
