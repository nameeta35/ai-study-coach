from fastapi import FastAPI

from study_coach.article_library.router import router as articles_router

app = FastAPI(title="Study Coach")
app.include_router(articles_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
