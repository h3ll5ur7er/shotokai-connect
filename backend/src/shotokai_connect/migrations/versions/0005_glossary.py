"""The glossary of karate terms, which widens a search.

Revision ID: 0005
Revises: 0004
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0005"
down_revision = "0004"


def upgrade() -> None:
    op.create_table(
        "glossary_entry",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column("term", sa.String(80), nullable=False),
        sa.Column("other_words", postgresql.ARRAY(sa.String(80)), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("glossary_entry")
