# Backend setup and verification

Use Python 3.12 for the API and Docker Compose v2 for PostgreSQL. In Codespaces, run these commands in the Codespace terminal.

## 1. Activate Python and install the backend

From the repository root, confirm that Python is 3.12 and create a virtual environment if you do not already have one.

```sh
python3.12 --version
python3.12 -m venv .venv
source .venv/bin/activate
```

If your Codespace provides Python 3.12 as `python`, confirm with `python --version` and use `python -m venv .venv`. If you already have a Python 3.12 environment, such as `.venv312`, activate it instead.

With the environment active, install the backend in editable mode with its development dependencies. Run the command for your current directory.

| Current directory | Install command |
| --- | --- |
| Repository root | `python -m pip install -e './backend[dev]'` |
| `backend/` | `python -m pip install -e '.[dev]'` |

## 2. Start PostgreSQL

Run these commands from the repository root, where `compose.yaml` lives. If you are in `backend/`, run `cd ..` first.

```sh
docker compose up -d --wait db
docker compose ps db
docker compose exec -T db psql -U study_coach -d study_coach -c 'SELECT 1'
```

The `db` container should be healthy, and the query should return one row with the value `1`.

## 3. Configure the API and apply migrations

From the repository root, enter `backend/`, copy the local settings template, and run Alembic.

```sh
cd backend
cp -n .env.example .env
export APP_ENV=local
python -m alembic upgrade head
```

The template sets `DATABASE_URL` to the local Compose database and `STUDY_COACH_DEV_LEARNER_ID` to `local-learner`. The copy command preserves an existing `.env`. If you already have one, check its settings against `.env.example`. Exported shell variables override values in the file.

Run both Alembic and Uvicorn from `backend/` so they can find `.env`. The migrations create the article and session tables and seed the Kubernetes health checks article.

## 4. Start the API

From the same terminal in `backend/`, run:

```sh
python -m uvicorn study_coach.main:app --host 127.0.0.1 --port 8000
```

Leave Uvicorn running and open a second terminal in the same Codespace or on the same machine. Keep the API bound to loopback while it uses the configured development learner identity. Restart Uvicorn after changing settings.

## 5. Test the three API endpoints

### GET /health

```sh
curl -fsS -i http://127.0.0.1:8000/health
```

Expect `200 OK` and `{"status":"ok"}`. This endpoint checks that the API responds and works independently of PostgreSQL.

### GET /articles

```sh
curl -fsS -i http://127.0.0.1:8000/articles
```

Expect `200 OK` and a JSON array containing the Kubernetes health checks starter article with ID `6138fc2e-e324-4f9f-b260-2863725a5261`.

### POST /sessions

Use the starter article ID and a fresh idempotency key.

```sh
curl -sS -i -X POST http://127.0.0.1:8000/sessions \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: manual-start-1' \
  -d '{"article_id":"6138fc2e-e324-4f9f-b260-2863725a5261"}'
```

- The first request should return `201 Created` and a JSON body containing `session_id`.
- Repeat the same request. Expect `201 Created` with the same `session_id`.
- Change the key to `manual-start-2` and repeat. Expect `201 Created` with a different `session_id`. Choose fresh keys if you have used these before.
- Reuse the first key with a different valid UUID in `article_id`. Expect `409 Conflict` because the key was already used for a different request.

When finished, stop Uvicorn with Ctrl+C. To stop PostgreSQL, run `docker compose down` from the repository root. The named volume preserves the local database.

## Development checks

From the repository root, run `pre-commit install` to install the hooks. From `backend/`, run:

```sh
ruff check .
ruff format --check .
mypy
python -m pytest -v
```

The tests import the installed package. With an editable install, Python source edits are available without reinstalling. If you use a regular install, reinstall the package after editing the source.

### PostgreSQL integration tests

To run the automated tests, including the PostgreSQL concurrency and rollback
checks, use a migrated, disposable test database. In another terminal at the
repository root, with your virtual environment active, run:

```sh
docker compose up -d --wait db
docker compose exec -T db createdb -U study_coach study_coach_test
cd backend
export APP_ENV=test
export STUDY_COACH_TEST_DATABASE_URL=postgresql://study_coach:study_coach_dev@127.0.0.1:5432/study_coach_test
python -m alembic upgrade head
python -m pytest -v
```

Create the test database once per Compose volume. In CI, point the same
variable at a disposable PostgreSQL service and run the migration before
pytest. Without `STUDY_COACH_TEST_DATABASE_URL`, pytest skips the PostgreSQL
integration checks.

## Environment modes

| `APP_ENV` | Database configuration |
| --- | --- |
| `local` (default) | Loads `backend/.env` when started from `backend/`. Shell variables override the file. |
| `test` | Uses `STUDY_COACH_TEST_DATABASE_URL` for a disposable PostgreSQL database. |
| `prod` | Uses `DATABASE_URL` injected by the deployment platform. |

Test and production modes ignore the local `.env` and fail at startup if their database URL is missing. The API requires authentication before public deployment.
