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


def create_offline_evaluation(transport, catalog, *, budget=None):
    """Private test harness. Only synthetic data in a disposable database."""
    from tempfile import TemporaryDirectory
    from copy import deepcopy
    import re
    import json
    from .adapters.openai_responses import OfflineResponses
    from .adapters.search import RecordedSearch
    from .geography.locations import PublicPlaces
    adapter = OfflineResponses(transport)
    catalog = deepcopy(catalog)

    from .adapters.evaluation import Evaluation, ComparisonSearch
    if budget is not None:
        if catalog.get("venues"):
            raise ValueError("Unseeded comparison required")
        if budget.slot.condition=="matched" and not catalog.get("packet"):
            raise ValueError("Missing matched evidence")
        catalog["venues"] = {}
        adapter = Evaluation(transport,budget)
        if catalog.get("ecb_xml"):
            from .currency.ecb import parse_snapshot
            from datetime import date
            snapshot = parse_snapshot(catalog["ecb_xml"],date.today())
            if snapshot:
                catalog.update(rate_day=str(snapshot[0]),rates=snapshot[1])

    class Interview:
        def generate(self, messages, **kwargs):
            reply = json.loads(messages[-1]["content"])["latest_reply"]
            return deepcopy(catalog.get("interviews",{}).get(reply,{}))

    class Forecast:
        def get(self, anchor, zone, first, last):
            return []

    def lookup(endpoint, params):
        rows = catalog.get("locations",{}).get(params["q"],[]) if catalog.get("consent") else []
        return [{k:v for k,v in row.items() if k!="extratags"} for row in rows]

    temp = TemporaryDirectory()
    model = adapter if budget is not None else Interview()
    search = ComparisonSearch(adapter,catalog) if budget is not None else RecordedSearch({})
    places = PublicPlaces(lookup)
    if budget is not None:
        adapter.places = places
    app = _assemble(Path(temp.name)/"fixture.sqlite",model,search,
                    places,Forecast(),None,offline=(adapter,catalog))
    app.state.fixture_directory = temp
    if budget is not None:
        app.state.evaluation = adapter

    @app.middleware("http")
    async def isolated(request, call_next):
        path = request.url.path
        if not (path=="/" or path.startswith("/static/") or re.fullmatch(
                r"/sample/(session|voice|interview(/preview)?|saved|search-status|trips(/stream|/[a-f0-9-]+/(accept|draft|save-draft|report|geography))?)",path)):
            return Response(status_code=404)
        if path=="/sample/voice" and request.method!="GET":
            return Response(status_code=403)
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:"
        return response

    return app


def _assemble(database,model,search,places,forecasts,routing,*,offline=None):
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
    from .adapters.live_trial import LiveTrial
    from .adapters.interactive import InteractiveAgent
    agent = type(model) is InteractiveAgent
    if agent and (not offline or offline[0] is not model or not strict or cached_only):
        raise ConfigurationError("Agent requires the authenticated live tool loop")
    live_trial = offline and type(model) is LiveTrial
    if offline:
        mode = "authenticated" if live_trial or agent else "offline"
    if strict and mode != "authenticated" and not offline:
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
        if agent:
            result = model.last_result
        return JSONResponse({"mode": mode, "last_result": result, "strict": strict},
                            headers={"Cache-Control": "no-store"})

    local_model = model if model is not None else OllamaModel(Settings.load(), direct_local=True)
    trips = SampleTrips(repository, local_model, search, cached_only=cached_only, require_live=strict,offline=offline)
    if offline and not agent:
        from datetime import date
        from .currency.ecb import parse_snapshot
        trips.rates = lambda today,timeout: parse_snapshot(offline[1].get("ecb_xml",b""),today)
        trips.replay_selection = True
    coordinated = not agent and not offline and getattr(local_model,"current_intake",False) is True
    app.include_router(sample_routes(trips, places=places, forecasts=False if coordinated else forecasts, routing=routing))
    html = (directory / "templates/index.html").read_bytes()
    if coordinated:
        html = html.replace(b"<body", b'<body data-planner="coordinated"',1)
        html = html.replace(b"<!-- source-status -->", b"<p>GPT-5.4 mini &middot; Live Tavily research &middot; Guest workspace</p>"
                            b"<small>Maps automatically check public venue websites and look up public names and addresses on OpenStreetMap. Your location stays private.</small>")
    if agent:
        html = html.replace(b"<body", b'<body data-planner="agent"', 1)
        html = html.replace(b"<!-- source-status -->",b"<p>GPT-5.4 mini planning agent &middot; Live Tavily tools &middot; Guest</p>")
    elif offline:
        html = html.replace(b"<!-- source-status -->",b"<p>Controlled live evaluation</p>" if live_trial else b"<p>Offline evaluation. All results are fictional.</p>")
    if getattr(local_model,"current_intake",False) is True:
        html = html.replace(b"<!-- source-status -->",b"<p>GPT-5.4 mini &middot; Live Tavily research &middot; Guest workspace</p>")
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
