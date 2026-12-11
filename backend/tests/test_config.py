import pytest
from pydantic import ValidationError

from study_coach.config import load_settings


def test_local_loads_dotenv_and_prefers_environment(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    (tmp_path / ".env").write_text("DATABASE_URL=postgresql://localhost/local\n")

    assert load_settings().database_url == "postgresql://localhost/local"

    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/override")
    assert load_settings().database_url == "postgresql://localhost/override"


def test_test_mode_requires_an_explicit_test_database(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/prod")
    monkeypatch.delenv("STUDY_COACH_TEST_DATABASE_URL", raising=False)
    (tmp_path / ".env").write_text(
        "STUDY_COACH_TEST_DATABASE_URL=postgresql://localhost/from_file\n"
    )

    with pytest.raises(ValidationError, match="Set STUDY_COACH_TEST_DATABASE_URL"):
        load_settings()

    monkeypatch.setenv("STUDY_COACH_TEST_DATABASE_URL", "postgresql://localhost/test")
    assert load_settings().database_url == "postgresql://localhost/test"


def test_prod_mode_requires_a_database_from_the_environment(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    (tmp_path / ".env").write_text("DATABASE_URL=postgresql://localhost/local\n")

    with pytest.raises(ValidationError, match="Set DATABASE_URL"):
        load_settings()

    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/prod")
    assert load_settings().database_url == "postgresql://localhost/prod"
