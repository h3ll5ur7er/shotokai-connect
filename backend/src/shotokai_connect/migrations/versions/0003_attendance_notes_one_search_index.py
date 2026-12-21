"""Attendance, training notes, and one search index for articles and notes.

Revision ID: 0003
Revises: 0002
"""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade() -> None:
    op.add_column("training_session", sa.Column("note", sa.Text, nullable=False, server_default=""))
    op.add_column("training_session", sa.Column("recorded_by", sa.Uuid, sa.ForeignKey("person.id")))
    op.add_column("training_session", sa.Column("recorded_at", sa.DateTime(timezone=True)))

    op.create_table(
        "attendance_entry",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column(
            "session_id",
            sa.Uuid,
            sa.ForeignKey("training_session.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("person_id", sa.Uuid, sa.ForeignKey("person.id")),
        sa.Column("guest_name", sa.String(80)),
        sa.UniqueConstraint("session_id", "person_id"),
    )
    op.create_table(
        "attendance_leader",
        sa.Column(
            "session_id",
            sa.Uuid,
            sa.ForeignKey("training_session.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("person_id", sa.Uuid, sa.ForeignKey("person.id"), primary_key=True),
    )

    # The index of article passages becomes the index of every kind of text.
    op.rename_table("article_passage", "passage")
    op.alter_column("passage", "article_id", new_column_name="subject_id")
    op.drop_constraint("article_passage_article_id_fkey", "passage", type_="foreignkey")
    op.drop_constraint("article_passage_pkey", "passage", type_="primary")
    op.add_column(
        "passage", sa.Column("kind", sa.String(20), nullable=False, server_default="article")
    )
    op.alter_column("passage", "kind", server_default=None)
    op.create_primary_key("passage_pkey", "passage", ["kind", "subject_id", "position"])
    op.execute("ALTER INDEX article_passage_embedding RENAME TO passage_embedding")


def downgrade() -> None:
    op.execute("DELETE FROM passage WHERE kind <> 'article'")
    op.execute("ALTER INDEX passage_embedding RENAME TO article_passage_embedding")
    op.drop_constraint("passage_pkey", "passage", type_="primary")
    op.drop_column("passage", "kind")
    op.alter_column("passage", "subject_id", new_column_name="article_id")
    op.rename_table("passage", "article_passage")
    op.create_primary_key("article_passage_pkey", "article_passage", ["article_id", "position"])
    op.create_foreign_key(
        "article_passage_article_id_fkey",
        "article_passage",
        "article",
        ["article_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.drop_table("attendance_leader")
    op.drop_table("attendance_entry")
    for column in ("recorded_at", "recorded_by", "note"):
        op.drop_column("training_session", column)
