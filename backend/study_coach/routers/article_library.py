import logging
import os

from fastapi import APIRouter, HTTPException

from study_coach.article_library.schemas import ArticleResponse
from study_coach.exceptions import DatabaseException
from study_coach.repositories.article_library import list_library_articles

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/articles")
def list_articles() -> list[ArticleResponse]:
    database_url = os.getenv("DATABASE_URL")
    # The server selects a single local learner until authentication is added.
    learner_id = os.getenv("STUDY_COACH_DEV_LEARNER_ID")
    if not database_url or not learner_id:
        raise HTTPException(status_code=503, detail="Article library is not configured")

    try:
        articles = list_library_articles(database_url, learner_id)
    except DatabaseException as exc:
        logger.warning("Article library query failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Article library is unavailable") from exc

    return [ArticleResponse.model_validate(article) for article in articles]
