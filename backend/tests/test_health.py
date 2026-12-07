from unittest import IsolatedAsyncioTestCase

from httpx import ASGITransport, AsyncClient

from study_coach.main import app


class HealthTest(IsolatedAsyncioTestCase):
    async def test_health_returns_ok(self):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
