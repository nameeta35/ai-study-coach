import os
from unittest import TestCase
from unittest.mock import patch
from uuid import UUID

from fastapi.testclient import TestClient

from study_coach.exceptions import DatabaseUnavailable
from study_coach.main import app
from study_coach.models import ArticleRecord
from study_coach.schemas.articles import ArticleResponse


class ArticleLibraryTest(TestCase):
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

    @patch("study_coach.routers.article_library.list_library_articles")
    def test_returns_articles_for_configured_learner(self, list_library_articles):
        article = ArticleRecord(
            id=UUID("6138fc2e-e324-4f9f-b260-2863725a5261"),
            title="Kubernetes health checks",
            url="https://example.com/probes",
            is_starter=True,
        )
        list_library_articles.return_value = [article]

        with TestClient(app) as client:
            response = client.get("/articles", params={"learner_id": "another-learner"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), [ArticleResponse.model_validate(article).model_dump(mode="json")]
        )
        list_library_articles.assert_called_once_with(
            "postgresql://localhost/study_coach_test", "local-learner"
        )

    @patch(
        "study_coach.routers.article_library.list_library_articles",
        side_effect=DatabaseUnavailable("Article library is unavailable"),
    )
    def test_database_failure_returns_service_unavailable(self, _list_library_articles):
        with TestClient(app) as client:
            self.assertEqual(client.get("/articles").status_code, 503)

    def test_missing_learner_configuration_returns_service_unavailable(self):
        del os.environ["STUDY_COACH_DEV_LEARNER_ID"]
        with TestClient(app) as client:
            self.assertEqual(client.get("/articles").status_code, 503)
