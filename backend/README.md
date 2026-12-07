# Backend setup and verification

Use Python 3.12 for the API and Docker Compose v2 for PostgreSQL.

## Install dependencies and run the test

Open a terminal at the repository root. In GitHub Codespaces, that is
`/workspaces/ai-study-coach`. On your computer, use the root of your local checkout.

```sh
python3.12 --version
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
(cd backend && python -m unittest discover -s tests -v)
```

If the Codespace exposes Python 3.12 as `python`, check with `python --version`
and use `python -m venv .venv` to create the environment.

Expect `test_health_returns_ok ... ok`. The test calls the API in-process
and runs independently of Uvicorn and PostgreSQL.

## Start the API and check its health

From the repository root, with the virtual environment active, run:

```sh
cd backend
python -m uvicorn study_coach.main:app --host 127.0.0.1 --port 8000
```

In Codespaces, the backend directory is `/workspaces/ai-study-coach/backend`.
Leave Uvicorn running and open a second terminal in the same Codespace or on
the same machine:

```sh
curl -fsS -i http://127.0.0.1:8000/health
```

Expect HTTP `200 OK` and the JSON body `{"status":"ok"}`. This endpoint
checks the API process. Press **Ctrl+C** in the first terminal to stop Uvicorn.

## Start PostgreSQL and verify a query

Run these commands from the repository root, where `compose.yaml` lives.
If your terminal is still in `backend`, run `cd ..` first.

```sh
docker compose up -d --wait db
docker compose ps db
docker compose exec -T db psql -U study_coach -d study_coach -c 'SELECT 1'
```

Expect the `db` container to be healthy and the SQL query to return one row
with the value `1`. The API health check, container health, and SQL query were
verified in GitHub Codespaces.

The database URL for development is
`postgresql://study_coach:study_coach_dev@127.0.0.1:5432/study_coach`.

To stop PostgreSQL, run `docker compose down` from the repository root.
The named volume preserves PostgreSQL data across restarts.
