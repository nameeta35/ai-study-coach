from unittest.mock import patch
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from study_coach.exceptions import SessionNotFound
from study_coach.main import app
from study_coach.models.study_session import RecallQuestion, StudyContent, StudySession


def test_resume_uses_configured_learner(monkeypatch: pytest.MonkeyPatch) -> None:
    url = "postgresql://localhost/study_coach_test"
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("STUDY_COACH_TEST_DATABASE_URL", url)
    monkeypatch.setenv("STUDY_COACH_DEV_LEARNER_ID", "owner")
    session_id, article_id = uuid4(), uuid4()
    question_id = uuid4()
    with (
        TestClient(app) as client,
        patch("study_coach.routers.study_sessions.load_session") as load,
    ):
        assert client.get("/sessions/invalid").status_code == 422
        load.assert_not_called()
        load.return_value = (
            StudySession(id=session_id, article_id=article_id, stage="mental_map"),
            StudyContent(
                mental_map={"startup": "Started?"},
                recall_questions=[RecallQuestion(id=question_id, question_text="Why?")],
            ),
        )
        response = client.get(f"/sessions/{session_id}?learner_id=other")
        load.assert_called_once_with(url, "owner", session_id)
        assert response.status_code == 200
        assert response.json() == {
            "session_id": str(session_id),
            "article_id": str(article_id),
            "stage": "mental_map",
            "mental_map": {"startup": "Started?"},
            "recall_questions": [{"id": str(question_id), "question_text": "Why?"}],
        }
        load.side_effect = SessionNotFound
        assert client.get(f"/sessions/{session_id}").status_code == 404
