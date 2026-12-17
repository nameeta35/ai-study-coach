import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from study_coach.config import load_settings
from study_coach.exceptions import (
    ApplicationError,
    ArticleNotFound,
    DatabaseUnavailable,
    FeatureNotConfigured,
    IdempotencyConflict,
    SessionNotFound,
)
from study_coach.routers.routes import router


@asynccontextmanager
async def _lifespan(application: FastAPI) -> AsyncIterator[None]:
    application.state.settings = load_settings()
    yield


app = FastAPI(title="Study Coach", lifespan=_lifespan)
app.include_router(router)


logger = logging.getLogger(__name__)
_ERROR_STATUS = {
    SessionNotFound: status.HTTP_404_NOT_FOUND,
    ArticleNotFound: status.HTTP_404_NOT_FOUND,
    IdempotencyConflict: status.HTTP_409_CONFLICT,
    DatabaseUnavailable: status.HTTP_503_SERVICE_UNAVAILABLE,
    FeatureNotConfigured: status.HTTP_503_SERVICE_UNAVAILABLE,
}


@app.exception_handler(ApplicationError)
async def handle_application_error(request: Request, exc: ApplicationError) -> JSONResponse:
    status_code = _ERROR_STATUS.get(type(exc), status.HTTP_500_INTERNAL_SERVER_ERROR)
    detail = "Internal server error" if status_code == 500 else str(exc)
    if status_code >= 500:
        logger.warning(
            "%s failed with %s (cause: %s)",
            request.method + " " + request.url.path,
            type(exc).__name__,
            type(exc.__cause__).__name__,
        )
    return JSONResponse(status_code=status_code, content={"detail": detail})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
