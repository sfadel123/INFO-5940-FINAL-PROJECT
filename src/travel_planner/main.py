"""Explicit, local-only synthetic browser walkthrough."""

import os
import logging
from .tavily_config import ConfigurationError, resolve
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
from .config import Settings, ProviderSettings
from .coordinator import SampleTrips
from .repositories.sqlite import TripRepository
from .web.routes import sample_routes


def create_demo(
    database: Path | None = None, *, model: OllamaModel | None = None,
    search: TavilySearch | None = None, places=None, forecasts=None, routing=None,
) -> FastAPI:
    if ProviderSettings.load().provider != "local" or getattr(model, "hosted", False) is True:
        raise ValueError("Browser planning requires a local model")
    return _assemble(database,model,search,places,forecasts,routing)


def _assemble(database,model,search,places,forecasts,routing):
    """Shared UI and routes. Only the isolated operator entry point injects a pilot."""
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
    cached_only = os.getenv("TRAVEL_CACHED_ONLY") == "1"
    strict = os.getenv("TRAVEL_REQUIRE_AUTHENTICATED") == "1"
    if search is None:
        key, source = resolve()
        if key or source == "keyless":
            search = TavilySearch(key, keyless=source == "keyless")
    mode = ("cached-only" if cached_only else search.mode if isinstance(search, TavilySearch)
            else "injected" if search is not None else "missing")
    if strict and mode != "authenticated":
        raise ConfigurationError("Authenticated Tavily required. Check credentials and disable offline mode.")
    logger = logging.getLogger("uvicorn.error")
    if mode == "missing":
        logger.warning("Tavily credentials missing. Live search disabled. Run scripts/configure_tavily.py.")
    elif mode == "keyless":
        logger.warning("Explicit KEYLESS Tavily mode. Unsuitable for authenticated verification.")
    else:
        logger.info("Tavily mode: %s", mode)

    @app.get("/sample/search-status", include_in_schema=False)
    def search_status():
        result = search.last_result if isinstance(search, TavilySearch) and not cached_only else "untested"
        return JSONResponse({"mode": mode, "last_result": result, "strict": strict},
                            headers={"Cache-Control": "no-store"})

    local_model = model if model is not None else OllamaModel(Settings.load(), direct_local=True)
    trips = SampleTrips(repository, local_model, search, cached_only=cached_only, require_live=strict)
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
