import logging

from fastapi import APIRouter, HTTPException, Request

from study_coach.config import Settings
from study_coach.errors import DatabaseException
from study_coach.repositories.article_library import list_library_articles
from study_coach.schemas.articles import ArticleResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/articles")
def list_articles(request: Request) -> list[ArticleResponse]:
    settings: Settings = request.app.state.settings
    database_url = settings.database_url
    # The server selects a single local learner until authentication is added.
    learner_id = settings.study_coach_dev_learner_id
    if not database_url or not learner_id:
        raise HTTPException(status_code=503, detail="Article library is not configured")

    try:
        articles = list_library_articles(database_url, learner_id)
    except DatabaseException as exc:
        logger.warning("Article library query failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Article library is unavailable") from exc

    return [ArticleResponse.model_validate(article) for article in articles]
