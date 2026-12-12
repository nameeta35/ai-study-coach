import os

from alembic import context

from study_coach.db import database_engine
from study_coach.models import Base

with database_engine(os.environ["DATABASE_URL"]).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
