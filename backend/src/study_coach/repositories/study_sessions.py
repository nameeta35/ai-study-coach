from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import DisconnectionError, InterfaceError, OperationalError
from sqlalchemy.orm import Session, joinedload

from study_coach.db import database_engine
from study_coach.exceptions import (
    ArticleNotFound,
    DatabaseUnavailable,
    FeatureNotConfigured,
    IdempotencyConflict,
    SessionNotFound,
)
from study_coach.models import ArticleRecord, LibraryEntry, StudySession
from study_coach.models.study_session import StudyContent


def start_session(database_url: str, learner_id: str, article_id: UUID, key: str) -> UUID:
    existing_session = select(StudySession).where(
        StudySession.learner_id == learner_id, StudySession.idempotency_key == key
    )
    try:
        with Session(database_engine(database_url)) as db, db.begin():
            existing = db.scalar(existing_session)
            if existing is None:
                article = db.get(ArticleRecord, article_id)
                if article is None:
                    raise ArticleNotFound
                if not article.is_starter:
                    saved_entry = db.get(LibraryEntry, (learner_id, article_id))
                    if saved_entry is None:
                        raise ArticleNotFound

                session_id = db.scalar(
                    insert(StudySession)
                    .values(learner_id=learner_id, article_id=article_id, idempotency_key=key)
                    .on_conflict_do_nothing(index_elements=["learner_id", "idempotency_key"])
                    .returning(StudySession.id)
                )
                if session_id is not None:
                    db.execute(
                        insert(LibraryEntry)
                        .values(learner_id=learner_id, article_id=article_id)
                        .on_conflict_do_nothing(index_elements=["learner_id", "article_id"])
                    )
                    return session_id

                # Read the committed winner in a new statement under PostgreSQL READ COMMITTED.
                existing = db.execute(existing_session).scalar_one()

            if existing.article_id != article_id:
                raise IdempotencyConflict
            return existing.id
    except (DisconnectionError, InterfaceError, OperationalError) as exc:
        raise DatabaseUnavailable("Study sessions are unavailable") from exc


def load_session(
    database_url: str, learner_id: str, session_id: UUID
) -> tuple[StudySession, StudyContent]:
    query = (
        select(StudySession, StudyContent)
        .options(joinedload(StudyContent.recall_questions))
        .outerjoin(StudyContent, StudyContent.article_id == StudySession.article_id)
        .where(StudySession.id == session_id, StudySession.learner_id == learner_id)
    )
    try:
        with Session(database_engine(database_url)) as db:
            row = db.execute(query).unique().one_or_none()
    except (DisconnectionError, InterfaceError, OperationalError) as exc:
        raise DatabaseUnavailable("Study sessions are unavailable") from exc

    if row is None:
        raise SessionNotFound
    session, content = row
    if content is None:
        raise FeatureNotConfigured("Study content is unavailable")
    return session, content
