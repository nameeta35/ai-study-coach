"""Seed the authored Kubernetes lesson."""

from uuid import UUID

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

revision = "0003_study_content"
down_revision = "0002_study_sessions"


def upgrade() -> None:
    content = op.create_table(
        "study_content",
        sa.Column("article_id", sa.Uuid(), sa.ForeignKey("articles.id"), primary_key=True),
        sa.Column("mental_map", JSONB(), nullable=False),
        sa.Column("recall_questions", ARRAY(sa.Text()), nullable=False),
    )
    op.bulk_insert(
        content,
        [
            {
                "article_id": UUID("6138fc2e-e324-4f9f-b260-2863725a5261"),
                "mental_map": {
                    "startup": "Has the app started? When configured, this probe delays readiness and liveness checks until it succeeds. Repeated failure can trigger a restart.",
                    "readiness": "Can the pod serve requests? Failure takes it out of normal Service traffic while the container keeps running.",
                    "liveness": "Can the app recover on its own? Repeated failure triggers a container restart according to its restart policy.",
                },
                "recall_questions": [
                    "Which probe protects a slow-starting container from premature liveness checks?",
                    "What happens to traffic and the running container when readiness fails?",
                    "Why can checking a shared database in a liveness probe cause a restart loop?",
                ],
            }
        ],
    )


def downgrade() -> None:
    op.drop_table("study_content")
