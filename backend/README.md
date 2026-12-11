# Backend setup and verification

Use Python 3.12 for the API and Docker Compose v2 for PostgreSQL.

## Install the package and run checks

Open a terminal at the repository root.

```sh
python3.12 --version
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install "./backend[dev]"
pre-commit install
(cd backend && ruff check . && ruff format --check . && mypy && python -m pytest -v)
```

If the Codespace exposes Python 3.12 as `python`, check with `python --version`
and use `python -m venv .venv` to create the environment.

The test suite imports the installed package from the virtual environment.
After editing backend source, reinstall with `python -m pip install "./backend[dev]"`
or use `python -m pip install -e "./backend[dev]"` for local iteration.
The pre-commit hook runs Ruff on changed Python files.

## Start the API and check its health

```sh
cd backend
python -m uvicorn study_coach.main:app --host 127.0.0.1 --port 8000
```

Leave Uvicorn running and open a second terminal in the same Codespace or on
the same machine:

```sh
curl -fsS -i http://127.0.0.1:8000/health
```

Expect HTTP `200 OK` and the JSON body `{"status":"ok"}`. 

## Start PostgreSQL and verify a query

Run these commands from the repository root, where `compose.yaml` lives.

```sh
docker compose up -d --wait db
docker compose ps db
docker compose exec -T db psql -U study_coach -d study_coach -c 'SELECT 1'
```

Expect the `db` container to be healthy and the SQL query to return one row
with the value `1`. 

The database URL for development is
`postgresql://study_coach:study_coach_dev@127.0.0.1:5432/study_coach`.

To stop PostgreSQL, run `docker compose down` from the repository root.
The named volume preserves PostgreSQL data across restarts.

## Verify the article library

With PostgreSQL running, activate the virtual environment and install the
dependencies from the repository root. The initial Alembic migration creates
the article tables with UUID article IDs and seeds the starter article.

```sh
python -m pip install "./backend[dev]"
export DATABASE_URL=postgresql://study_coach:study_coach_dev@127.0.0.1:5432/study_coach
python -m alembic -c backend/alembic.ini upgrade head
```

Use the same database URL when starting the API. The app loads both environment
settings at startup. Restart it after changing either setting.

```sh
export STUDY_COACH_DEV_LEARNER_ID=local-learner
cd backend
python -m uvicorn study_coach.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, run:

```sh
curl -fsS http://127.0.0.1:8000/articles
```

Expect a JSON array containing the Kubernetes health checks starter article
with ID `6138fc2e-e324-4f9f-b260-2863725a5261`. The learner ID
is server-configured for local development. Keep the API bound to loopback
until authentication is added.

## Verify session creation

Complete the PostgreSQL, migration, and API startup steps above. Leave Uvicorn
running. In a second terminal, send a request using the seeded Kubernetes
article and a fresh idempotency key.

```sh
curl -sS -i -X POST http://127.0.0.1:8000/sessions \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: manual-start-1' \
  -d '{"article_id":"6138fc2e-e324-4f9f-b260-2863725a5261"}'
```

- Expect HTTP `201 Created` and a JSON body containing `session_id`.
- Run the same command again. Expect `201 Created` with the same `session_id`.
- Change the key to `manual-start-2` and repeat the request. Expect a different
  `session_id` for the same article. If you have used these keys before,
  choose two fresh values.
- Reuse the first key with a different valid UUID in `article_id`. Expect
  HTTP `409 Conflict` and a message that the key was already used for a
  different request.

To run the automated tests, including the PostgreSQL concurrency and rollback
checks, use a migrated, disposable test database. In another terminal at the
repository root, activate the virtual environment and run:

```sh
source .venv/bin/activate
cd backend
STUDY_COACH_TEST_DATABASE_URL='postgresql://study_coach:study_coach_dev@127.0.0.1:5432/study_coach' \
  python -m pytest -v
```

The URL above points to the local Compose database. Use it when that database
is disposable. Without `STUDY_COACH_TEST_DATABASE_URL`, the PostgreSQL tests
are skipped.
