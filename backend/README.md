# Local backend setup

Use Python 3.12 and Docker Compose v2 from the repository root.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
(cd backend && python -m unittest discover -s tests -v)
(cd backend && python -m uvicorn study_coach.main:app)
```

In a separate terminal, run `curl -fsS http://127.0.0.1:8000/health`.
The API returns `{"status":"ok"}`. This endpoint checks the API process.

Start local PostgreSQL and verify that it can serve a query.

```sh
docker compose up -d --wait db
docker compose exec -T db psql -U study_coach -d study_coach -c 'SELECT 1'
```

The local database URL is
`postgresql://study_coach:study_coach_dev@127.0.0.1:5432/study_coach`.
These credentials are for local development. Stop the database with
`docker compose down`. The named volume preserves local data across restarts.
