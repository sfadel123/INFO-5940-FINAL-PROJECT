# U01 API at the Step 8 checkpoint

## Module 60 · 16 December 2026

On 8090, POST /sample/interview updates intake and POST /sample/interview/preview streams generation. GET /sample/saved lists saved plans. Under /sample/trips/{trip_id}, POST /draft proposes edits, /save-draft and /accept serve their respective persistence and acceptance flows, and /geography handles map lookups. Preserve guest ownership cookies and expected_version checks for mutations. Distinguish center_only from explicit research_stop, which may spend credits. See [gate review](gate-review.md) for current evidence and limits. Earlier sections below describe their original checkpoints.

The FastAPI factory in src/travel_planner/main.py serves the page and routes under /sample. The owner comes from the browser session. Keep its cookie across requests.

| Route | Behavior |
| --- | --- |
| GET /session | Establish the session before planning. |
| GET or POST /voice | Check local availability or transcribe an audio clip for review. |
| POST /interview | Send message and the last draft_id. Receive a new draft_id, topic, message, facts and ready flag. |
| POST /interview/preview | Confirm the current ready draft by ID. An incomplete draft returns 422. A duplicate preview request can return 409. |
| POST /trips/stream | Stream progress and a result for direct form input. Inspect the terminal frame for failure. |
| POST /trips/{trip_id}/accept | Save an accepted proposal with request ID and expected version. |
| POST /trips/{trip_id}/budget-preview or move-preview | Inspect a change before the matching budget-confirm or move-confirm action. |
| GET /saved and /recap | Retrieve the session owner's history and recap. |
| POST /trips/{trip_id}/report or geography | Record feedback or request location and weather data. |
| GET /trips/{trip_id}/export/{kind} | Retrieve a saved export. |

For a ready draft, explicit build commands or standalone agreement to the build question return action=preview and retain the draft ID. The client calls the same preview endpoint as the button. A pause or repeated approval of a generated draft does not start another search. The separate accept action saves a proposal. The sample API does not implement the planned email identity lifecycle. Check tests/api and tests/integration before changing these boundaries.

For a validated draft the interview response includes a summary with title, rows and question only when visible details have changed. The message field carries a plain-text equivalent. The chat renders one representation. Structured facts keep the time zone and attraction mode for scheduling. No change to acceptance or storage semantics.

With `TRAVEL_CACHED_ONLY=1`, preview generation reuses the latest matching live evidence for the owner, destination and time zone within 24 hours. It retains the retrieval timestamp, rejects expired sources, limits exchange rates to seven days, rechecks schedule constraints and marks the result with `cached_sources`. Replays cannot extend freshness.

Step 8 live search follow-up. The Tavily adapter respects numeric Retry-After delays on HTTP 429 using a monotonic deadline per provider instance. A rate limit skips the immediate retry. The integration test covers the cooldown and a successful request after expiry.

### Step 8 • Candidate extraction

No new endpoint or provider. The coordinator requests up to eight names per model batch, limits calls including retries to twelve, and reserves 35 seconds of the five-minute operation for remaining work. The preview note reports partial selection when a batch fails. Source-backed listing extraction remains available. Preview entries can include fit_score, fit_factors, fit_reasons and lesson. Missing factors carry no inferred venue facts.

### Step 8 • Phase 3

TripInput supports optional arrival_time and departure_time in local HH:MM. Preview planning_ranges groups category and covered subtotals by currency. Each covered item has planning_price with source, kind, currency and per-person range. The existing cost_summary and budget fields keep their original semantics. Map cache reads during planning never trigger geocoding.

TripInput also accepts activities_per_day from 1 through 4. It sets the visit target independently of meal service and pace.
