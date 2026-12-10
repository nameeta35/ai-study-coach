from fastapi import Request, status
from fastapi.responses import JSONResponse

from study_coach.exceptions import IdempotencyConflict


async def handle_idempotency_conflict(
    _request: Request, _exception: IdempotencyConflict
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "This idempotency key was already used for a different request."},
    )
