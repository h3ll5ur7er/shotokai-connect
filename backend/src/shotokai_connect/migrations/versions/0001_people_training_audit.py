"""People, roles, training sessions, settings and the audit log.

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "person",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column("display_name", sa.String(120), nullable=False),
        sa.Column("active", sa.Boolean, nullable=False),
    )
    op.create_table(
        "role_assignment",
        sa.Column(
            "person_id", sa.Uuid, sa.ForeignKey("person.id", ondelete="CASCADE"), primary_key=True
        ),
        sa.Column("role", sa.String(40), primary_key=True),
    )
    op.create_table(
        "training_session",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column("day", sa.Date, nullable=False, index=True),
        sa.Column("start_time", sa.Time, nullable=False),
        sa.Column("end_time", sa.Time, nullable=False),
        sa.Column("location", sa.String(120), nullable=False),
        sa.Column("held", sa.Boolean, nullable=False),
        sa.Column("cancelled", sa.Boolean, nullable=False),
        sa.Column("cancellation_reason", sa.String(200)),
        sa.Column("origin", sa.String(16), unique=True),
    )
    op.create_table(
        "session_leader",
        sa.Column(
            "session_id",
            sa.Uuid,
            sa.ForeignKey("training_session.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("person_id", sa.Uuid, sa.ForeignKey("person.id"), primary_key=True),
    )
    op.create_table(
        "setting",
        sa.Column("key", sa.String(60), primary_key=True),
        sa.Column("value", JSONB, nullable=False),
    )
    op.create_table(
        "audit_entry",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column("at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("actor", sa.Uuid, nullable=False),
        sa.Column("action", sa.String(60), nullable=False),
        sa.Column("subject", sa.Uuid, nullable=False, index=True),
        sa.Column("detail", JSONB, nullable=False),
    )


def downgrade() -> None:
    for table in (
        "audit_entry",
        "setting",
        "session_leader",
        "training_session",
        "role_assignment",
        "person",
    ):
        op.drop_table(table)
