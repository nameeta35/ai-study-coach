import os
from uuid import UUID
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from study_coach.exceptions import DatabaseException
from study_coach.article_library.schemas import ArticleResponse
from study_coach.models import ArticleRecord
from study_coach.main import app


class ArticleLibraryTest(TestCase):
    def setUp(self):
        self.client = self.enterContext(TestClient(app))
        self.enterContext(patch.dict(os.environ, {
            "DATABASE_URL": "postgresql://localhost/study_coach",
            "STUDY_COACH_DEV_LEARNER_ID": "local-learner",
        }))

    @patch("study_coach.routers.article_library.list_library_articles")
    def test_returns_articles_for_configured_learner(self, list_library_articles):
        article = ArticleRecord(
            id=UUID("6138fc2e-e324-4f9f-b260-2863725a5261"),
            title="Kubernetes health checks",
            url="https://example.com/probes",
            is_starter=True,
        )
        list_library_articles.return_value = [article]

        response = self.client.get("/articles", params={"learner_id": "another-learner"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [ArticleResponse.model_validate(article).model_dump(mode="json")])
        list_library_articles.assert_called_once_with(
            "postgresql://localhost/study_coach", "local-learner"
        )

    @patch("study_coach.routers.article_library.list_library_articles", side_effect=DatabaseException)
    def test_database_failure_returns_service_unavailable(self, _list_library_articles):
        self.assertEqual(self.client.get("/articles").status_code, 503)

    def test_missing_learner_configuration_returns_service_unavailable(self):
        del os.environ["STUDY_COACH_DEV_LEARNER_ID"]
        self.assertEqual(self.client.get("/articles").status_code, 503)
