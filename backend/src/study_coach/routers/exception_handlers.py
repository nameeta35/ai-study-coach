from fastapi import Request, status
from fastapi.responses import JSONResponse


async def handle_idempotency_conflict(_request: Request, _exception: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "This idempotency key was already used for a different request."},
    )
