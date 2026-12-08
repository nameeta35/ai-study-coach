"""Create the article library with UUID identifiers."""

import sqlalchemy as sa
from alembic import op

revision = "0001_article_library"
down_revision = None

STARTER_ID = "6138fc2e-e324-4f9f-b260-2863725a5261"
STARTER_URL = "https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/"


def upgrade() -> None:
    if sa.inspect(op.get_bind()).has_table("articles"):
        # Preserve existing articles and saved entries from the original SQL migration.
        op.execute("LOCK TABLE articles, library_entries IN ACCESS EXCLUSIVE MODE")
        op.drop_constraint("library_entries_article_id_fkey", "library_entries", type_="foreignkey")
        uuid_expression = (
            f"CASE WHEN {{column}} = 'article_k8s_health_checks' THEN '{STARTER_ID}'::uuid "
            "ELSE md5({column})::uuid END"
        )
        op.alter_column(
            "articles", "id", type_=sa.Uuid(),
            postgresql_using=uuid_expression.format(column="id"),
        )
        op.alter_column(
            "library_entries", "article_id", type_=sa.Uuid(),
            postgresql_using=uuid_expression.format(column="article_id"),
        )
        op.alter_column("articles", "id", server_default=sa.text("gen_random_uuid()"))
        op.create_foreign_key(
            "library_entries_article_id_fkey", "library_entries", "articles",
            ["article_id"], ["id"],
        )
    else:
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
