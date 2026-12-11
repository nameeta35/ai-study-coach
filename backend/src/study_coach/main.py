from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from study_coach.config import load_settings
from study_coach.errors import IdempotencyConflict
from study_coach.routers.exception_handlers import handle_idempotency_conflict
from study_coach.routers.routes import router


@asynccontextmanager
async def _lifespan(application: FastAPI) -> AsyncIterator[None]:
    application.state.settings = load_settings()
    yield


app = FastAPI(title="Study Coach", lifespan=_lifespan)
app.add_exception_handler(IdempotencyConflict, handle_idempotency_conflict)
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
