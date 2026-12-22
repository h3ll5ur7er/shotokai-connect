"""The search index gets a second vector per passage: its meaning.

Revision ID: 0004
Revises: 0003
"""

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision = "0004"
down_revision = "0003"


def upgrade() -> None:
    op.alter_column("passage", "embedding", new_column_name="spelling")
    op.execute("ALTER INDEX passage_embedding RENAME TO passage_spelling")

    # What was compared, kept so that the language model can be asked later.
    op.add_column("passage", sa.Column("compared", sa.Text))
    op.execute("UPDATE passage SET compared = text")
    op.execute(
        """
        UPDATE passage SET compared = article.title || '. ' || array_to_string(article.tags, ', ')
        FROM article
        WHERE passage.kind = 'article' AND passage.position = 0
          AND article.id = passage.subject_id
        """
    )
    op.alter_column("passage", "compared", nullable=False)

    op.add_column("passage", sa.Column("meaning", Vector(1024)))
    op.create_index(
        "passage_meaning",
        "passage",
        ["meaning"],
        postgresql_using="hnsw",
        postgresql_ops={"meaning": "vector_cosine_ops"},
    )


def downgrade() -> None:
    op.drop_index("passage_meaning", "passage")
    op.drop_column("passage", "meaning")
    op.drop_column("passage", "compared")
    op.execute("ALTER INDEX passage_spelling RENAME TO passage_embedding")
    op.alter_column("passage", "spelling", new_column_name="embedding")
