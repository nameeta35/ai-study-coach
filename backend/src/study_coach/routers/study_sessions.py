from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, Request, status

from study_coach.config import Settings
from study_coach.exceptions import FeatureNotConfigured
from study_coach.repositories.study_sessions import load_session, start_session
from study_coach.schemas.sessions import (
    RecallQuestionResponse,
    SessionResponse,
    StartSessionRequest,
    StartSessionResponse,
)

router = APIRouter()


@router.post("/sessions", status_code=status.HTTP_201_CREATED)
def create_session(
    request: StartSessionRequest,
    http_request: Request,
    idempotency_key: Annotated[
        str, Header(alias="Idempotency-Key", min_length=1, max_length=255, pattern=r"^[!-~]+$")
    ],
) -> StartSessionResponse:
    database_url, learner_id = _session_settings(http_request)
    session_id = start_session(database_url, learner_id, request.article_id, idempotency_key)
    return StartSessionResponse(session_id=session_id)


@router.get("/sessions/{session_id}")
def get_session(session_id: UUID, request: Request) -> SessionResponse:
    database_url, learner_id = _session_settings(request)
    session, content = load_session(database_url, learner_id, session_id)
    return SessionResponse(
        session_id=session.id,
        article_id=session.article_id,
        stage=session.stage,
        mental_map=content.mental_map,
        recall_questions=[
            RecallQuestionResponse(id=q.id, question_text=q.question_text)
            for q in content.recall_questions
        ],
    )


def _session_settings(http_request: Request) -> tuple[str, str]:
    settings: Settings = http_request.app.state.settings
    database_url = settings.database_url
    learner_id = settings.study_coach_dev_learner_id
    if not database_url or not learner_id:
        raise FeatureNotConfigured("Study sessions are not configured")
    return database_url, learner_id
