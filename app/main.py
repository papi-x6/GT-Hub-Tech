from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import config, health, items, lists
from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description="A multi-tenant to-do list API powered by FastAPI and Auth0.",
    version="1.0.0",
)

app.include_router(config.router, prefix="/api")
app.include_router(health.router, prefix="/api")
app.include_router(lists.router, prefix="/api")
app.include_router(items.router, prefix="/api")

static_dir = Path(__file__).resolve().parents[1] / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", include_in_schema=False)
def serve_spa() -> FileResponse:
    return FileResponse(static_dir / "index.html")
