import logging
import os
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from study_coach.exceptions import IdempotencyConflict
from study_coach.repositories.study_sessions import (
    ArticleNotFound,
    start_session,
)

router = APIRouter()
logger = logging.getLogger(__name__)


class StartSessionRequest(BaseModel):
    article_id: UUID


class StartSessionResponse(BaseModel):
    session_id: UUID


@router.post("/sessions", status_code=status.HTTP_201_CREATED)
def create_session(
    request: StartSessionRequest,
    idempotency_key: Annotated[
        str, Header(alias="Idempotency-Key", min_length=1, max_length=255, pattern=r"^[!-~]+$")
    ],
) -> StartSessionResponse:
    database_url = os.getenv("DATABASE_URL")
    learner_id = os.getenv("STUDY_COACH_DEV_LEARNER_ID")
    if not database_url or not learner_id:
        raise HTTPException(status_code=503, detail="Study sessions are not configured")

    try:
        session_id = start_session(database_url, learner_id, request.article_id, idempotency_key)
    except ArticleNotFound as exc:
        raise HTTPException(status_code=404, detail="Article not found") from exc
    except IdempotencyConflict as exc:
        raise HTTPException(status_code=409, detail="Idempotency key was used for another article") from exc
    except SQLAlchemyError as exc:
        logger.warning("Study session creation failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Study sessions are unavailable") from exc

    return StartSessionResponse(session_id=session_id)
