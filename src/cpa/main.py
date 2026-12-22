from fastapi import FastAPI

app = FastAPI(
    title="Candidate Profiling Agent",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}