"""Create the article library with UUID identifiers."""

import sqlalchemy as sa
from alembic import op

revision = "0001_article_library"
down_revision = None

STARTER_ID = "6138fc2e-e324-4f9f-b260-2863725a5261"
STARTER_URL = "https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/"


def upgrade() -> None:
    op.create_table(
        "articles",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("is_starter", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_table(
        "library_entries",
        sa.Column("learner_id", sa.Text(), primary_key=True),
        sa.Column("article_id", sa.Uuid(), sa.ForeignKey("articles.id"), primary_key=True),
    )

    op.execute(
        f"INSERT INTO articles (id, title, url, is_starter) "
        f"VALUES ('{STARTER_ID}', 'Kubernetes health checks', '{STARTER_URL}', true) "
        "ON CONFLICT (id) DO NOTHING"
    )


def downgrade() -> None:
    op.drop_table("library_entries")
    op.drop_table("articles")
