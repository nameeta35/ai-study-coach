from fastapi import FastAPI

app = FastAPI(title="Study Coach")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
