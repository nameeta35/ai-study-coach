import os
from unittest import TestCase
from unittest.mock import patch
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from study_coach.exceptions import ArticleNotFound, DatabaseUnavailable, IdempotencyConflict
from study_coach.main import app

ARTICLE_ID = "6138fc2e-e324-4f9f-b260-2863725a5261"


class StartSessionTest(TestCase):
    def setUp(self) -> None:
        self.enterContext(
            patch.dict(
                os.environ,
                {
                    "APP_ENV": "test",
                    "STUDY_COACH_TEST_DATABASE_URL": "postgresql://localhost/study_coach_test",
                    "STUDY_COACH_DEV_LEARNER_ID": "local-learner",
                },
            )
        )
        self.client = self.enterContext(TestClient(app))
        self.start_session = self.enterContext(
            patch("study_coach.routers.study_sessions.start_session")
        )

    def test_starts_session_for_configured_learner(self):
        session_id = uuid4()
        self.start_session.return_value = session_id
        response = self.client.post(
            "/sessions?learner_id=other",
            json={"article_id": ARTICLE_ID},
            headers={"Idempotency-Key": "start-1"},
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {"session_id": str(session_id)})
        self.start_session.assert_called_once_with(
            os.environ["STUDY_COACH_TEST_DATABASE_URL"],
            "local-learner",
            UUID(ARTICLE_ID),
            "start-1",
        )

    def test_rejects_invalid_requests_before_database_access(self):
        for article_id, headers in (
            (ARTICLE_ID, {}),
            (ARTICLE_ID, {"Idempotency-Key": " "}),
            (ARTICLE_ID, {"Idempotency-Key": "x" * 256}),
            ("invalid", {"Idempotency-Key": "start-1"}),
        ):
            with self.subTest(article_id=article_id, headers=headers):
                response = self.client.post(
                    "/sessions", json={"article_id": article_id}, headers=headers
                )
                self.assertEqual(response.status_code, 422)
        self.start_session.assert_not_called()

    def test_maps_repository_errors(self):
        for exception, status_code, detail in (
            (ArticleNotFound, 404, "Article not found"),
            (
                IdempotencyConflict,
                409,
                "This idempotency key was already used for a different request.",
            ),
            (
                DatabaseUnavailable("Study sessions are unavailable"),
                503,
                "Study sessions are unavailable",
            ),
        ):
            with self.subTest(exception=exception):
                self.start_session.side_effect = exception
                response = self.client.post(
                    "/sessions",
                    json={"article_id": ARTICLE_ID},
                    headers={"Idempotency-Key": "start-1"},
                )
                self.assertEqual(response.status_code, status_code)
                self.assertEqual(response.json(), {"detail": detail})

    def test_unexpected_repository_error_uses_framework_500(self):
        self.start_session.side_effect = RuntimeError("private implementation detail")
        client = TestClient(app, raise_server_exceptions=False)

        response = client.post(
            "/sessions", json={"article_id": ARTICLE_ID}, headers={"Idempotency-Key": "start-1"}
        )

        self.assertEqual(response.status_code, 500)
        self.assertNotIn("private implementation detail", response.text)
