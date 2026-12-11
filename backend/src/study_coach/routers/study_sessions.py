import logging
from typing import Annotated

from fastapi import APIRouter, Header, Request, status

from study_coach.config import Settings
from study_coach.errors import ArticleNotFound, DatabaseException, IdempotencyConflict
from study_coach.repositories.study_sessions import start_session
from study_coach.routers.http_errors import (
    ArticleNotFoundError,
    IdempotencyConflictError,
    StudySessionsNotConfiguredError,
    StudySessionsUnavailableError,
)
from study_coach.schemas.sessions import StartSessionRequest, StartSessionResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/sessions", status_code=status.HTTP_201_CREATED)
def create_session(
    request: StartSessionRequest,
    http_request: Request,
    idempotency_key: Annotated[
        str, Header(alias="Idempotency-Key", min_length=1, max_length=255, pattern=r"^[!-~]+$")
    ],
) -> StartSessionResponse:
    settings: Settings = http_request.app.state.settings
    database_url = settings.database_url
    learner_id = settings.study_coach_dev_learner_id
    if not database_url or not learner_id:
        raise StudySessionsNotConfiguredError()

    try:
        session_id = start_session(database_url, learner_id, request.article_id, idempotency_key)
    except ArticleNotFound as exc:
        raise ArticleNotFoundError() from exc
    except IdempotencyConflict as exc:
        raise IdempotencyConflictError() from exc
    except DatabaseException as exc:
        logger.warning("Study session creation failed (%s)", type(exc).__name__)
        raise StudySessionsUnavailableError() from exc

    return StartSessionResponse(session_id=session_id)
