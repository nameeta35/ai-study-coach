from alembic import context

from study_coach.config import load_settings
from study_coach.db import database_engine
from study_coach.models import Base

database_url = load_settings().database_url
if not database_url:
    raise RuntimeError("Set DATABASE_URL before running migrations")

with database_engine(database_url).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
