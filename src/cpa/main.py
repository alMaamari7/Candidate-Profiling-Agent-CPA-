from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from cpa.db import init_db
from cpa.exception_handlers import register_exception_handlers
from cpa.routers.auth import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Run startup tasks before the app handles requests."""
    init_db()
    yield


app = FastAPI(
    title="Candidate Profiling Agent",
    version="0.1.0",
    lifespan=lifespan,
)
register_exception_handlers(app)

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

app.include_router(auth_router)