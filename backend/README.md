# Backend setup and verification

Use Python 3.12 for the API and Docker Compose v2 for PostgreSQL.

## Install dependencies and run the test

Open a terminal at the repository root.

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

With PostgreSQL running, apply the migration from the repository root. It can
also be applied to an existing local database.

```sh
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U study_coach -d study_coach \
  < backend/migrations/001_article_library.sql
```

Set the development database and learner in the same terminal you use to start
the API. Activate `.venv` and reinstall dependencies if this checkout is new
since you last started the API.

```sh
export DATABASE_URL=postgresql://study_coach:study_coach_dev@127.0.0.1:5432/study_coach
export STUDY_COACH_DEV_LEARNER_ID=local-learner
cd backend
python -m uvicorn study_coach.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, run:

```sh
curl -fsS http://127.0.0.1:8000/articles
```

Expect a JSON array containing `article_k8s_health_checks`. The learner ID
is server-configured for local development. Keep the API bound to loopback
until authentication is added.
