from fastapi import APIRouter, Request

from study_coach.config import Settings
from study_coach.exceptions import FeatureNotConfigured
from study_coach.repositories.article_library import list_library_articles
from study_coach.schemas.articles import ArticleResponse

router = APIRouter()


@router.get("/articles")
def list_articles(request: Request) -> list[ArticleResponse]:
    settings: Settings = request.app.state.settings
    database_url = settings.database_url
    # The server selects a single local learner until authentication is added.
    learner_id = settings.study_coach_dev_learner_id
    if not database_url or not learner_id:
        raise FeatureNotConfigured("Article library is not configured")

    articles = list_library_articles(database_url, learner_id)
    return [ArticleResponse.model_validate(article) for article in articles]
