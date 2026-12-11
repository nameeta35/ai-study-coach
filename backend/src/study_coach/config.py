import os
from typing import Literal, Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(hide_input_in_errors=True)

    app_env: Literal["local", "test", "prod"] = "local"
    primary_database_url: str = Field(default="", validation_alias="DATABASE_URL")
    test_database_url: str = Field(default="", validation_alias="STUDY_COACH_TEST_DATABASE_URL")
    study_coach_dev_learner_id: str = ""

    @property
    def database_url(self) -> str:
        if self.app_env == "test":
            return self.test_database_url
        return self.primary_database_url

    @model_validator(mode="after")
    def require_environment_database(self) -> Self:
        if self.app_env == "test" and not self.test_database_url.strip():
            raise ValueError("Set STUDY_COACH_TEST_DATABASE_URL in test mode")
        if self.app_env == "prod" and not self.primary_database_url.strip():
            raise ValueError("Set DATABASE_URL in production mode")
        return self


def load_settings() -> Settings:
    env_file = ".env" if os.getenv("APP_ENV", "local") == "local" else None
    return Settings(_env_file=env_file)  # type: ignore[call-arg]
