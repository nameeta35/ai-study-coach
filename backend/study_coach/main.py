from fastapi import FastAPI

from study_coach.exceptions import IdempotencyConflict
from study_coach.exceptions.exception_handlers import handle_idempotency_conflict
from study_coach.routers import router

app = FastAPI(title="Study Coach")
app.add_exception_handler(IdempotencyConflict, handle_idempotency_conflict)
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
