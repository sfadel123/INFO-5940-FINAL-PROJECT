"""Explicit, local-only synthetic browser walkthrough."""

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import JSONResponse
from fastapi.responses import FileResponse, Response

from .application.stop_info import PHOTOS
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .adapters.model import OllamaModel
from .adapters.search import TavilySearch
from .config import Settings
from .coordinator import SampleTrips
from .repositories.sqlite import TripRepository
from .web.routes import sample_routes


def create_demo(
    database: Path | None = None, *, model: OllamaModel | None = None,
    search: TavilySearch | None = None, places=None, forecasts=None, routing=None,
) -> FastAPI:
    directory = Path(__file__).parent
    repository = TripRepository(database or Path(".runtime/demo/sample-trips.sqlite3"))
    repository.initialize()
    app = FastAPI(title="Cultural Travel Planner Sample")
    @app.exception_handler(RequestValidationError)
    async def validation(request, error):
        if request.url.path.startswith("/sample/account"):
            return JSONResponse({"detail": "Check your account fields and try again."}, status_code=422)
        return await request_validation_exception_handler(request, error)

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])
    key = os.getenv("TAVILY_API_KEY", "").strip()
    if search is None and (key or os.getenv("TRAVEL_TAVILY_KEYLESS") == "1"):
        search = TavilySearch(key or None)
    local_model = model if model is not None else OllamaModel(Settings.load(), direct_local=True)
    cached_only = os.getenv("TRAVEL_CACHED_ONLY") == "1"
    trips = SampleTrips(repository, local_model, search, cached_only=cached_only)
    app.include_router(sample_routes(trips, places=places, forecasts=forecasts, routing=routing))
    html = (directory / "templates/index.html").read_bytes()
    if cached_only:
        html = html.replace(
            b"<!-- source-status -->",
            b"<p>Live search is offline. I can rebuild trips using sources collected "
            b"in this browser within the last 24 hours.</p>",
        )
    css = (directory / "static/app.css").read_bytes()
    javascript = (directory / "static/app.js").read_bytes()

    photo_files = {item["file"] for item in PHOTOS.values()}

    @app.get("/static/photos/{filename}", include_in_schema=False)
    async def photo(filename: str):
        if filename not in photo_files:
            return Response(status_code=404)
        return FileResponse(directory / "static" / filename, media_type="image/jpeg",
                            headers={"Cache-Control": "public, max-age=86400"})

    @app.get("/static/brand/{filename}", include_in_schema=False)
    async def brand(filename: str):
        if filename not in {"dm.ttf", "man.ttf", "rome-hero.png"}:
            return Response(status_code=404)
        return FileResponse(directory / "static" / filename)

    @app.get("/static/app.css", include_in_schema=False)
    async def styles():
        return Response(css, media_type="text/css")

    @app.get("/static/app.js", include_in_schema=False)
    async def script():
        return Response(javascript, media_type="text/javascript")

    @app.get("/", include_in_schema=False)
    async def index():
        return Response(html, media_type="text/html")

    return app
