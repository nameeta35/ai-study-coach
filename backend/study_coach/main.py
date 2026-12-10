from fastapi import FastAPI

from study_coach.article_library.router import router as articles_router
from study_coach.routers.study_sessions import router as sessions_router

app = FastAPI(title="Study Coach")
app.include_router(articles_router)
app.include_router(sessions_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
