"""Local review only. Serve this checkout while keeping the original planner on 8040."""
import asyncio
import json
from pathlib import Path

import httpx
import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

SOURCE = Path(__file__).resolve().parents[1] / "src/travel_planner"
BACKEND = "http://127.0.0.1:8040"
COOKIE = "trotters_preview_8050"
HEARTBEAT = 15
app = FastAPI(docs_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1"])


@app.get("/")
def home():
    return FileResponse(SOURCE / "templates/index.html", headers={"Cache-Control": "no-store"})


@app.get("/static/photos/{filename}")
def venue_photo(filename: str):
    folder = SOURCE / "static"
    manifest = json.loads((folder / "photos.json").read_text(encoding="utf-8"))
    if filename not in {item["file"] for item in manifest.values()}:
        return Response(status_code=404)
    return FileResponse(folder / filename, media_type="image/jpeg")


@app.get("/static/{name:path}")
def asset(name: str):
    if name not in {"app.js", "app.css", "brand/dm.ttf", "brand/man.ttf", "brand/rome-hero.png"}:
        return Response(status_code=404)
    return FileResponse(SOURCE / "static" / Path(name).name, headers={"Cache-Control": "no-store"})


async def frames(response):
    """Keep a slow generation readable without cancelling the upstream read on idle."""
    lines = response.aiter_lines()
    request_id = None
    pending = None
    try:
        while True:
            pending = asyncio.create_task(anext(lines))
            while not (await asyncio.wait({pending}, timeout=HEARTBEAT))[0]:
                if request_id:
                    yield json.dumps(dict(type="phase", request_id=request_id,
                                          message="Still waiting for the planner…")) + "\n"
            line = pending.result()
            event = json.loads(line)
            if event["type"] == "ack":
                request_id = event["request_id"]
            yield line + "\n"
            if event["type"] in ("error", "result"):
                return
    except (StopAsyncIteration, httpx.HTTPError, ValueError, KeyError):
        if request_id:
            yield json.dumps(dict(type="error", request_id=request_id,
                                  message="The planner stream ended early. Retry here without refreshing.")) + "\n"
    finally:
        if pending and not pending.done():
            pending.cancel()
            await asyncio.gather(pending, return_exceptions=True)


@app.api_route("/sample/{path:path}", methods=["GET", "POST"])
async def proxy(request: Request, path: str):
    if (request.headers.get("origin") not in (None, "http://127.0.0.1:8050")
            or request.headers.get("sec-fetch-site") == "cross-site"):
        return Response(status_code=403)
    headers = {"origin": BACKEND}
    if request.headers.get("content-type"):
        headers["content-type"] = request.headers["content-type"]
    body = await request.body()
    client = httpx.AsyncClient(timeout=httpx.Timeout(330, connect=4), trust_env=False)
    if COOKIE in request.cookies:
        client.cookies.set("sample_session", request.cookies[COOKIE])
    try:
        req = client.build_request(request.method, BACKEND + request.url.path,
                                   params=request.query_params, headers=headers, content=body)
        response = await client.send(req, stream=True)
    except httpx.HTTPError:
        await client.aclose()
        return Response(status_code=503)

    async def chunks():
        try:
            data = (frames(response) if response.headers.get("content-type", "").startswith("application/x-ndjson")
                    else response.aiter_bytes())
            async for chunk in data:
                yield chunk
        finally:
            await response.aclose()
            await client.aclose()

    out = StreamingResponse(chunks(), status_code=response.status_code, headers={
        k: v for k, v in response.headers.items() if k in ("content-type", "content-disposition", "cache-control")
    })
    if "sample_session" in response.cookies:
        out.set_cookie(COOKIE, response.cookies["sample_session"], httponly=True, samesite="strict", path="/sample")
    return out


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8050, access_log=False)
