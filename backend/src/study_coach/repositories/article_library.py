from sqlalchemy import or_, select
from sqlalchemy.exc import DisconnectionError, InterfaceError, OperationalError
from sqlalchemy.orm import Session

from study_coach.db import database_engine
from study_coach.exceptions import DatabaseUnavailable
from study_coach.models import ArticleRecord, LibraryEntry


def list_library_articles(database_url: str, learner_id: str) -> list[ArticleRecord]:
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

    try:
        with Session(database_engine(database_url)) as session:
            return list(session.scalars(statement))
    except (DisconnectionError, InterfaceError, OperationalError) as exc:
        raise DatabaseUnavailable("Article library is unavailable") from exc
