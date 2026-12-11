from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = ""
    study_coach_dev_learner_id: str = ""
