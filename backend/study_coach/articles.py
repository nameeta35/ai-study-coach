import logging
import os

from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import or_, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from study_coach.db import database_engine
from study_coach.models import ArticleRecord, LibraryEntry

router = APIRouter()
logger = logging.getLogger(__name__)


class Article(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    url: str
    is_starter: bool


def list_library_articles(database_url: str, learner_id: str) -> list[Article]:
    saved_by_learner = (
        select(LibraryEntry.article_id)
        .where(LibraryEntry.article_id == ArticleRecord.id, LibraryEntry.learner_id == learner_id)
        .exists()
    )
    statement = (
        select(ArticleRecord)
        .where(or_(ArticleRecord.is_starter, saved_by_learner))
        .order_by(ArticleRecord.is_starter.desc(), ArticleRecord.title, ArticleRecord.id)
    )

    with Session(database_engine(database_url)) as session:
        return [Article.model_validate(record) for record in session.scalars(statement)]


@router.get("/articles")
def list_articles() -> list[Article]:
    database_url = os.getenv("DATABASE_URL")
    # The server selects a single local learner until authentication is added.
    learner_id = os.getenv("STUDY_COACH_DEV_LEARNER_ID")
    if not database_url or not learner_id:
        raise HTTPException(status_code=503, detail="Article library is not configured")

    try:
        return list_library_articles(database_url, learner_id)
    except SQLAlchemyError as exc:
        logger.warning("Article library query failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Article library is unavailable") from exc
