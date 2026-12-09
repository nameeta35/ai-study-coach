"""Persist guided study sessions and learner-scoped idempotency keys."""

import sqlalchemy as sa
from alembic import op

revision = "0002_study_sessions"
down_revision = "0001_article_library"


def upgrade() -> None:
    op.create_table(
        "study_sessions",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("learner_id", sa.Text(), nullable=False),
        sa.Column("article_id", sa.Uuid(), sa.ForeignKey("articles.id"), nullable=False),
        sa.Column("idempotency_key", sa.String(255), nullable=False),
        sa.Column("stage", sa.Text(), nullable=False, server_default="mental_map"),
        sa.UniqueConstraint("learner_id", "idempotency_key", name="uq_study_session_learner_key"),
    )


def downgrade() -> None:
    op.drop_table("study_sessions")
