import logging
import os

import psycopg
from fastapi import APIRouter, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel

router = APIRouter()
logger = logging.getLogger(__name__)


class Article(BaseModel):
    id: str
    title: str
    url: str
    is_starter: bool


def list_library_articles(database_url: str, learner_id: str) -> list[Article]:
    with psycopg.connect(database_url, connect_timeout=3, row_factory=dict_row) as connection:
        rows = connection.execute(
            """
            SELECT a.id, a.title, a.url, a.is_starter
            FROM articles AS a
            WHERE a.is_starter OR EXISTS (
                SELECT 1 FROM library_entries AS entry
                WHERE entry.article_id = a.id AND entry.learner_id = %s
            )
            ORDER BY a.is_starter DESC, a.title, a.id
            """,
            (learner_id,),
        ).fetchall()
    return [Article.model_validate(row) for row in rows]


@router.get("/articles")
def list_articles() -> list[Article]:
    database_url = os.getenv("DATABASE_URL")
    # The server selects a single local learner until authentication is added.
    learner_id = os.getenv("STUDY_COACH_DEV_LEARNER_ID")
    if not database_url or not learner_id:
        raise HTTPException(status_code=503, detail="Article library is not configured")

    try:
        return list_library_articles(database_url, learner_id)
    except psycopg.Error as exc:
        logger.warning("Article library query failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Article library is unavailable") from exc
