"""Preserve the article's authored order while assigning each prompt an ID."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY

revision = "0004_recall_questions"
down_revision = "0003_study_content"


def upgrade() -> None:
    op.create_table(
        "recall_questions",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("article_id", sa.Uuid(), sa.ForeignKey("articles.id"), nullable=False),
        sa.Column("question_text", sa.Text(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.UniqueConstraint("article_id", "position", name="uq_question_article_position"),
    )
    op.execute("""
        INSERT INTO recall_questions (article_id, question_text, position)
        SELECT c.article_id, q.prompt, q.ordinality
        FROM study_content AS c
        CROSS JOIN LATERAL unnest(c.recall_questions) WITH ORDINALITY AS q(prompt, ordinality)
    """)
    op.drop_column("study_content", "recall_questions")


def downgrade() -> None:
    op.add_column("study_content", sa.Column("recall_questions", ARRAY(sa.Text())))
    op.execute("""
        UPDATE study_content AS c SET recall_questions = ARRAY(
            SELECT question_text FROM recall_questions
            WHERE article_id = c.article_id ORDER BY position
        )
    """)
    op.alter_column("study_content", "recall_questions", nullable=False)
    op.drop_table("recall_questions")
