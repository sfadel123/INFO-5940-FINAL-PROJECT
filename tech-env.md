# Technical Environment Document — Personalized Cultural Travel Planner

## 1. Project Technical Summary

Our planned local travel planner combines reusable accounts/preferences with an adaptive English typed or spoken interview, sourced itineraries for solo/group trips, lodging alternatives, maps/nearby discovery, weather, confirmed revisions, calendar-file export and feedback/history. The model proposes content; Python validates tools, evidence and constraints. The revised requirements baseline was approved through RA1 at 2026-12-09T21:58:03Z. ADR1–ADR7 approved the design plan/provider choices at 2026-12-09T23:32:55Z; DA1=A approved the reconciled design/input package at 2026-12-10T18:41:59Z. These are not implemented features.

| Item | Planned approach |
| --- | --- |
| Project type | Greenfield: a new application |
| Team size | Six members |
| Primary runtime | Local development on team laptops |
| Cloud hosting provider | None |
| Deployment model | Local Python web application and local Ollama server |
| Coding agent | OpenAI Codex |
| Development methodology | AI-DLC v1.0.1 |

The team has selected Python. The architecture will prioritize a small number of dependencies and clearly separated responsibilities so members can understand, test, and maintain the application together.

The mid-semester Inception baseline was approved. The current Inception revision prepares the final-demo scope; revised requirements, stories, design and units have their own gates. Construction remains on hold.

## 2. Programming Languages and Package Management

| Language/tool | Version or convention | Purpose |
| --- | --- | --- |
| Python | 3.12 | Backend, search integration, and LLM interaction |
| HTML and CSS | Standard browser-supported features | Chat and itinerary interface |
| JavaScript | Browser-side code | Chat, voice controls, map interaction and page-open location updates |
| pip | Version documented during setup | Install Python dependencies |
| venv | Python standard library | Isolate each developer's environment |

Python will be the only backend language. Additional backend languages are outside the initial scope because they would introduce separate tooling without a demonstrated project need.

During Construction, tested package versions will be pinned in requirements files. Virtual environments will not be committed to GitHub.

## 3. Frameworks and Libraries

| Framework/library | Planned use | Rationale |
| --- | --- | --- |
| FastAPI | Backend HTTP endpoints | Supports typed request validation and API documentation |
| Pydantic v2 | Input and output schemas | Validates user preferences and model-generated structures |
| Uvicorn | Local application server | Runs the FastAPI application |
| Jinja2 | HTML templates | Keeps the interface within the Python project |
| OpenAI Python client | Calls to Ollama | Uses the selected OpenAI-compatible API |
| Tavily Python SDK | External activity, lodging and dining discovery | Provides a search interface for retrieving activity sources |
| pytest | Automated tests | Tests application rules and failure cases |
| HTTPX / FastAPI TestClient | API tests | Exercises endpoints without starting a separate application server |
| Leaflet | Selected browser map library under ADR4 | Displays map markers and the selected OSM tile layer; tested version remains a Construction choice |

FastAPI supports both [Jinja2 templates](https://fastapi.tiangolo.com/advanced/templates/) and [testing with pytest and TestClient](https://fastapi.tiangolo.com/tutorial/testing/).

The proposed search service is Tavily. The team will review its account requirements, usage limits, and any costs before implementation. Its Python interface supports searches and returns information that can be used as source material. [Tavily documentation](https://docs.tavily.com/documentation/api-reference/endpoint/search)

### Prohibited libraries and approaches

These are project-specific scope decisions, not claims that the tools are generally unsuitable.

| Library or approach | Reason for exclusion from the MVP | Alternative |
| --- | --- | --- |
| LangChain, LangGraph, and CrewAI | Additional orchestration abstractions are unnecessary for the initial bounded workflow | Explicit Python-guided stages with bounded model/tool proposals |
| Selenium or Playwright for scraping external websites | Browser scraping adds maintenance and site-access complications | Search API results and official venue sources |
| Direct model hosting through PyTorch or Transformers | Duplicates the role of Ollama | Ollama's API |
| Payment and booking SDKs | Payments and direct reservations are outside the MVP | Links to original activity or booking pages |

A new dependency or external service must have a documented purpose, maintenance/license review, and discussion during a team meeting or pull request. Changes to the agreed environment will be reflected in this document through the AI-DLC workflow.

## 4. LLM, External Services, and Local Deployment

The planned model is Qwen3 4B, using the Ollama identifier `qwen3:4b`, called with the OpenAI Python client through Ollama's OpenAI-compatible API. Its suitability, tool calling, quality, and runtime performance will be tested during Construction, including on an M3 MacBook Air with 8 GB of memory. Model suitability has not yet been verified. Qwen3 8B (`qwen3:8b`) is the fallback on a laptop with more memory. [Model reference](https://ollama.com/library/qwen3:4b)

| Component | Planned location |
| --- | --- |
| Web application | `http://127.0.0.1:8000` |
| Ollama OpenAI-compatible endpoint | `http://localhost:11434/v1/` |
| User interface | Browser on the same laptop |
| Discovery search | External Tavily service over HTTPS |
| Currency-rate retrieval | Planned automated ECB reference-data download over HTTPS; runtime integration to be verified during Construction |
| Durable local storage | SQLite behind repository interfaces, selected by ADR2; exact library/schema/transactions remain detailed design |
| Verification mail | Planned Gmail via authenticated SMTP over TLS, selected by ADR3; sender access is not configured or tested |
| Map and place lookup | Leaflet/OSM public tiles and bounded Nominatim HTTPS public-place lookup, selected by ADR4 |
| Weather | Open-Meteo HTTPS weather for noncommercial use, selected by ADR5; actual date coverage/freshness limits checked later |
| Speech | Conditional English browser/device recognition and voices with notice/text fallback; no additional speech vendor selected |

The OpenAI Python client will connect to Ollama using the placeholder key `ollama`, which the local server ignores. This connection does not require a paid OpenAI API key. [Ollama documentation](https://docs.ollama.com/api/openai-compatibility)

The product will run locally but requires internet access for live search and other selected external capabilities. No cloud application hosting, containers, or public deployment are required for the MVP.

External integrations retain Tavily discovery, ECB reference data and GitHub collaboration. Actual ADR choices add planned Gmail SMTP/TLS, Leaflet/OSM/Nominatim and Open-Meteo, with SQLite for local persistence. Browser speech processing may be external under RF4/RV1; the model remains local. These choices do not verify account access or authorize purchases. Check authentication permissions, quotas/costs/licenses, versions and finite request/cache limits before dependent implementation; perform actual integration checks during Construction.

Keep the ECB policy from AD4–AD6: official structured data, no scraping/access bypass/invented rates or silent substitution; one dated trip snapshot reused for revisions with freshness checks. No working integration is claimed. Social platform/media integration, Google Calendar authorization, direct bookings and payments are excluded.

## 5. Architecture and Development Patterns

Retain one local modular Python application and Python-guided orchestration. Under ADR1, the revised Application Design proposes fourteen logical components, separating identity, profile/history, geography/weather, exports and durable repositories from the original responsibilities. DA1 approves this package; fourteen components do not imply fourteen deployed services or work units. UGR1 approves U01 with fourteen modules; UA1 approves the generated unit mapping and the old version is archived. Revised Inception is complete; implementation remains future work.

Responsibilities now include account/profile/history access, adaptive intake, voice/interface, bounded discovery and verification, model integration, category/party costs, currency, itinerary constraints, saved source provenance, maps/nearby/weather, confirmed changes, exports and anonymous evaluation. High-level responsibilities/methods/dependencies are specified in the revised Application Design for review; exact schemas, authentication, transactions and business algorithms remain at their named Construction design gates.

### Intended flow

1. Authenticate/verify the account and load owner-authorized profile/history.
2. Offer English typing or turn-taking voice. Extract multiple facts, skip known fields, clarify uncertainty/conflicts, distinguish lasting versus trip-only preferences, and confirm a valid summary.
3. Reuse profile evidence carefully; keep inferred preferences correctable. Retain three optional interest-clarification turns after required fields are valid; required corrections cannot be skipped by reaching the cap.
4. Retrieve the separate baseline and execute bounded model-proposed discovery/verification.
5. Generate one lodging-anchored plan or up to three hotel-based variants sharing evidence and allowance. Validate structured output, costs, schedule, mode and source ownership.
6. Present results, map/weather and uncertainty; accept one plan.
7. Preview requested changes and apply only after confirmation, preserving protected/unaffected state. Save selected history/feedback and offer read-only/calendar exports.

Keep the existing open HTTP generation request with a progress indicator as the prior design approach, to be reconciled with the larger scope. No background job API is selected here. The LLM cannot execute arbitrary code/shell commands or unrestricted network requests.

### API and operation conventions

- Retain /api/v1/ JSON endpoints, lowercase hyphenated URLs, snake_case fields/functions, ISO dates, explicit currencies and Pydantic validation; invalid requests return 422.
- Existing chat/feedback routes are planned interfaces, not working endpoints. Account, trip, source, voice, map/weather and export contracts require revised design.
- Ordinary model/discovery failures allow one automatic retry within limits, then a safe retry action; preserve accepted state and consumed calls.
- Retain existing 120-second model and 30-second search/rate call limits, 300-second generation/update deadline and twelve-model-call cap including retries until reviewed. They are resource limits, not performance results. Bound every added provider/verification/voice workload before code.
- Preserve request_id/expected_version and serialized mutations of shared trip state; identical replays do not repeat searches or counts, and stale/conflicting changes cannot overwrite accepted state.

### Trip, budget and schedule conventions

- One destination, one to ten inclusive days, positive party size. New live trips start today or later in destination local time; saved ongoing/history trips remain usable. Target two to four distinct activities daily and explain fewer/zero results honestly.
- Record available arrival/departure times, reservations, lodging, must-see requests, transport preferences, pace/free time, attraction mode and radius. Unknown optional values are not invented; conflicts are shown before acceptance.
- Activity-ticket/fee, lodging and food budgets are each per person for the whole trip. Show per-person and derived party totals and arithmetic shares; flights/local transport remain excluded. Keep categories separate rather than silently transferring budget.
- Preserve selected budget currency (default USD), original quotes and their units, and labeled traveler-entered costs. Normalize per-person/per-party/per-room/per-night prices correctly; detailed occupancy/category arithmetic is a design task. Unclear price basis, unknown price or invalid conversion is unverified and excluded from verified subtotals, never zero.
- Compare verified amounts in USD from one positive finite dated ECB snapshot, no more than seven days old and not future/undated. Normalize EUR quotes to USD per currency unit; USD identity needs no external quote. Compare unrounded decimal values and show cents half-up after summing. Label conversion source/date/estimate.
- Pin rates for variants/revisions and do not silently reprice fixed items. If a budget cannot convert, pause and preserve accepted state. Snapshot/destination/duration changes need an explicit invalidation/confirmation policy at design; an ordinary revision cannot silently reset search quota.
- Destination-local activity times: 9 AM–10 PM, no overlaps, 30-minute buffers, known opening hours or unverified labels. Use source durations or positive labeled activity-based estimates with no fixed 30–180-minute range.
- Respect supplied arrival/departure and fixed reservations. Overnight lodging is separate from daytime activities. Preserve incompatible booked items and request a resolution; never silently move them. Time-limited events require occurrence evidence during the trip. Maps/distance do not guarantee transport time or optimized routes.

### Search, baseline, evidence and ranking

The same trip shares min(2 × trip days, 10) discovery attempts, up to five results each, across activities, dining, lodging/hotel variants, requested nearby discovery and revisions. Retries and alternative-language queries count. Movement filters/reorders existing nearby candidates, never starts a search automatically. Exhaustion means cached candidates and honest shortfalls.

The separate system Tavily query "top things to do in [destination]" returns up to ten results once at generation and is cached for all variants/revisions. It is outside the discovery cap and five-result limit. Use returned names/URLs/snippets/content; no invented baseline members. An unavailable usable baseline stops generation with explanation/retry. Destination-changing requests need reviewed invalidation, not reuse of the wrong baseline.

Python checks baseline overlap by name/URL. Local requires absence from baseline plus cited independent/not-chain, dated-event or local-source evidence. Hidden gems admits at most one overlap; other activities must qualify as local. Mixed/Iconic allow popular attractions with qualitative preference ranking and reported proportions, not a fixed mixture.

Use neighborhood/interest-specific queries and languages relevant to the destination/evidence, with no English-only restriction or fixed language allowlist. Preserve source links and provide English explanations; do not promise every-language quality or query every language. Unknown meaning stays unverified; essential unverified claims disqualify a candidate.

Discover through supported non-social local/news/event/venue/municipal/community/tourism/blog sources, then verify important claims against appropriate venue/organizer/official evidence. The seven-factor 0–100 fit score covers interest, locality, budget, geography, source reliability, review quality and uniqueness. Weights, freshness thresholds and missing-evidence handling remain design work. Scores/reviews cannot override hard checks or stand in for current availability. Separate verification/map/weather/provider calls require explicit bounds and cannot hide fresh discovery.

### Accounts, temporary sessions and durable provenance

Provide real signup/login and email-code verification. Required profile data: name, email/password, birthday, at least one interest, diet/accessibility responses allowing none/prefer not to share; up to five interests. Gender/dislikes/perfect-day text are optional. Retain the meeting-note categories including Other. Settings/chat edits distinguish current versus future trips.

Save profiles/confirmed preferences, accepted trips with citations, favorites, ratings and feedback until account deletion; delete all demo application data after the final demo. Do not retain raw recordings, full chat logs or location history long term. Keep application stores out of Git, separate from anonymous metrics. SQLite and planned Gmail SMTP/TLS are selected. Exact database access library/schema, authentication/session mechanisms, verification expiry/attempt controls and safe deletion remain detailed design tasks; no database or sender is configured yet.

Random sessions remain temporary and backend-authoritative. The browser sends its session ID with authenticated context and trip identity; it holds a display/input copy, not source authority. Sessions expire after two idle hours excluding active work and clear on restart. Saved selected data survives reload/restart until deletion; resuming requires owner authorization, validated evidence and retained quota. Reject unknown/cross-account/wrong-trip/session-invalid source references. Never accept arbitrary model/browser citations.

Saved citations preserve provenance, not permanent factual freshness. Detailed retained evidence, revalidation, authentication/session storage and cache policies need design review. Account deletion must revoke access and remove retained private data; read-only sharing cannot expose profile/feedback/credentials.

### Voice, map, weather and nearby behavior

English spoken input/replies use browser/device capabilities where available, with visible recognized text, microphone controls and clear notice that recognition may process audio externally. Preserve full typing fallback on unsupported/denied/failed voice. No raw recording storage, full-duplex interruption requirement or all-browser guarantee. Test actual browser/device/voice combinations.

Display the ADR4-selected Leaflet/OSM interactive map with lodging and activity/dining types; known public-place coordinates may be resolved through bounded Nominatim queries and must retain provenance/uncertainty or traveler-input labels. Retain a readable itinerary if maps fail. The nearby non-social list starts at ten miles with adjustable radius; page-open permission-based movement re-filters cached candidates and manual location remains possible. Do not retain location history or track in the background.

The ADR5-selected Open-Meteo route displays sourced current/forecast values only for covered dates, with attribution/source/time and Celsius/Fahrenheit. Otherwise display unavailable. Never invent weather or automatically change an itinerary. Live transport disruptions are future. Provider access, coverage/freshness and request/cache bounds remain design tasks.

### Changes, feedback, sharing and exports

Every proposed itinerary change needs traveler confirmation. Protect booked/completed/explicitly locked items unless unlocked; preserve unaffected content/preferences. A failed replacement retains the accepted item and explains the gap. App unlocking/checklists do not cancel or create external reservations.

Five-star ratings, favorites and open-ended post-trip feedback support personalization through saved context, not automatic model training. Ratings alone do not replace activities; this draft separates explicit locks from ratings. Monthly/yearly recaps use actual retained history; empty periods and synthetic demo history are labeled honestly.

One organizer edits; ADR6 selects a downloaded static read-only HTML snapshot with safe trip/source/cost details, no active scripts/private profile/feedback/account data and styling that can match the website. Use permitted bundled styles/assets; no public share server or offline OSM tile bundle. Already downloaded/sent copies cannot be remotely revoked. Provide external booking links/checklist and estimated cost shares without reservations/payments. ADR7 selects .ics for user calendar import; no calendar account access/synchronization. Exact safe projection/assets, calendar time zones/IDs/duplicate imports and recap windows remain detailed design/testing work.

### Evaluation data convention

Team-only evaluation uses ten synthetic input scenarios across New York City/London/Paris (4/3/3), with fixtures updated in Application Design and ratings/results actually observed later. The anonymous ratings.jsonl file is ignored by Git and deleted after the demo.

Allow random itinerary ID, activity/revision/baseline counts, link-check results and one-to-five-star ratings. This draft adds mode and qualifying-local count, plus anonymous activity indices if needed to align results, so mode-specific metrics are reproducible. Exclude account/session IDs, identifying profile data, destinations/dates/budgets, raw chat/audio/location, free-text feedback and source contents. Product feedback has separate private storage/cleanup under RF3.

## 6. Security and Privacy Requirements

These are project-specific requirements for planned implementation, not completed security verification.

| Risk | Planned control |
| --- | --- |
| Secrets/credentials | Runtime environment for service secrets; no real keys, passwords, codes or private stores in Git or model/search/log payloads; never persist plaintext passwords |
| Account/trip access | Authenticate owners; verify account/trip/session/source ownership; prevent cross-account data access; protect verification/reset/session flows through reviewed design |
| Excessive personal data | Collect only selected profile/trip fields; allow none/prefer-not-to-share where chosen; no payment/passport/home-address collection |
| Search disclosure | Send needed destination/dates/search interests, not names, email, birthday, full profiles or conversations |
| Voice/location privacy | Notice and controls for possible external audio processing; no app recording storage or long-term chat/location history |
| Persistence/deletion | Separate private product data and anonymous metrics; account deletion/revoked access; wipe demo application data and anonymous exports after the demo; Git exclusions before introducing stores |
| Retrieved instructions/output | Treat sources as untrusted; typed bounded validation, safe displayed text, HTTP/HTTPS source links and validated fetch destinations |
| Quota/concurrency | Backend-authoritative trip counters, version/replay checks and bounded tools/retries; reload/restart cannot mint quota |
| Local/network exposure | Loopback-bound application; HTTPS for external app-initiated HTTP requests, plus ADR3's narrow authenticated SMTP-over-TLS exception for Gmail verification; no plaintext fallback. Responsive layout does not authorize public or LAN deployment |
| Logging/sharing | Minimal identifiers/timing/error categories; no private profiles/feedback/credentials in diagnostics or read-only shares; explicit KPI allowlist |
| Dependencies | Purpose/license/access review, pin tested versions and run pip-audit during Construction |

Account authentication and durable storage are now in scope. The old no-account/no-database exemption is superseded; storage protection, verification/session controls and deletion must be designed and tested before use. A local demonstration is not a production-security claim. Additional external processors/providers must be identified at design.

Security Baseline remains disabled under C5=B and Resiliency under Q17=B. The project-specific controls above still apply; no extension is silently enabled.

## 7. Testing Requirements

| Test type | Required coverage |
| --- | --- |
| Unit | Date/party/category-price validation, currency arithmetic, schedule/mode invariants, evidence mapping, scoring and metrics |
| API/access | Typed requests, owner/trip/source checks, verification/login/deletion, conflicts/replays and quota persistence |
| Integration | Ollama/Tavily/ECB plus selected email/storage/map/weather/speech paths, with controlled live checks |
| User flow | Profile → adaptive conversation → hotel/itinerary choice → confirmed change → sharing/calendar → feedback/recap |
| Failure/privacy | Missing evidence, unavailable provider/language/voice/location/weather, unverified prices, malicious sources/URLs and private-data leakage |
| Presentation | Keyboard/accessibility, English labels, responsive layouts and actually supported browser/device/voice combinations |

Use pytest and FastAPI TestClient/HTTPX. Routine tests mock external model/search/rate and added provider responses; test deterministic rules directly. Retain at least 80% line coverage for deterministic preference/itinerary validation using pytest-cov. Expand meaningful tests with the chosen features; do not count example placeholders as product coverage.

Partial property-based testing remains for pure functions/serialization: PBT-02/03/07/08/09, with invariants, domain generators, shrinking, failure seeds, CI and a reviewed framework choice. Other PBT rules are advisory. No framework is installed or test executed by this revision.

Use ten synthetic traveler inputs in the existing NYC/London/Paris 4/3/3 distribution, updated during design. Actual team ratings/results must be recorded. Evaluate each final accepted itinerary once, latest ratings, full revision requests, failures separately and empty denominators as N/A. Candidate hotel variants are not additional final test itineraries.

| KPI | Denominator and numerator | Target |
| --- | --- | --- |
| Activity approval | Four/five-star final ratings / rated final activities | At least 70%, all modes |
| Revision rate | Test itineraries with more than two revision requests / test itineraries | Under 30% |
| Local discovery | Qualifying local final activities / all final activities in the reported mode | At least 70% for Hidden gems; report Mixed/Iconic without numeric target |
| Baseline mix | Baseline overlaps / all final activities in the reported mode | Report actual proportions; no fixed Mixed/Iconic mix |
| Source coverage | Final activities with an automatically loading source link / all final activities | 100%, all modes |

Automated link checks establish availability, not factual accuracy. Free-text product feedback is excluded from anonymous KPI records. No achieved target is asserted.

Retain desktop Chrome/Safari checks and add responsive/page-open location scenarios. Test/document available voice rather than promising all browsers. Typed flow must remain usable without voice. Actual physical-device/network coverage is a design review item; loopback alone does not establish mobile access.

During Construction, pin and run unit/API checks before merge and controlled integration/browser checks before the demo; record failures honestly. Benchmark the model on the demonstration laptop before claiming performance. Every teammate must run the finished application, and a teammate must validate final README instructions on a fresh setup as required by the assignment.

## 8. Example Code and Conventions

The following examples establish a small validation pattern: business logic is separate from HTTP handling, requests are typed, and errors are tested.

They belong in a standalone `examples/trip-validation/` folder, with an explanation of how to run them. They illustrate conventions rather than implement itinerary generation. The examples below are unchanged from the supplied draft's code; they do not implement the new ten-day trip limit.

### Example function — rules.py

```python
from datetime import date


def trip_length_days(start_date: date, end_date: date) -> int:
    """Calculate the inclusive trip length."""
    if end_date < start_date:
        raise ValueError("End date must be on or after start date.")

    return (end_date - start_date).days + 1
```

### Example endpoint — main.py

```python
from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from rules import trip_length_days

app = FastAPI()


class TripDates(BaseModel):
    start_date: date
    end_date: date


class TripDuration(BaseModel):
    days: int = Field(ge=1)


@app.post("/api/v1/trip-duration", response_model=TripDuration)
def validate_trip_dates(trip: TripDates) -> TripDuration:
    try:
        days = trip_length_days(trip.start_date, trip.end_date)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return TripDuration(days=days)
```

### Example tests — test_trip.py

```python
from datetime import date

from fastapi.testclient import TestClient

from main import app
from rules import trip_length_days

client = TestClient(app)


def test_trip_length_includes_both_dates():
    assert trip_length_days(
        date(2026, 12, 31),
        date(2027, 1, 2),
    ) == 3


def test_endpoint_returns_trip_duration():
    response = client.post(
        "/api/v1/trip-duration",
        json={
            "start_date": "2026-12-01",
            "end_date": "2026-12-03",
        },
    )

    assert response.status_code == 200
    assert response.json() == {"days": 3}


def test_endpoint_rejects_reversed_dates():
    response = client.post(
        "/api/v1/trip-duration",
        json={
            "start_date": "2026-12-03",
            "end_date": "2026-12-01",
        },
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "End date must be on or after start date."
    )
```

The example's README explains that this pattern applies to deterministic validation endpoints. Developers may customize the route, fields, and business rules while retaining typed validation and corresponding tests. It does not demonstrate the model/search orchestration, which will require separate timeout and error-handling patterns.

The team will run these examples with pytest and report the result. No passing test result is claimed. From `examples/trip-validation/`, after installing the dependencies described in its README, run `python -m pytest test_trip.py`.

## 9. Applicability and Changes

The project remains a locally run greenfield product with only an existing illustrative example. Cloud regions/production infrastructure are not required; public/network deployment or new services need review.

The RA1 baseline incorporated actual R1/RC/RF/RV decisions and was approved with requirements.md, vision.md, README.md and its itemized register at 2026-12-09T21:58:03Z. Subsequent SA1/WA1 approvals cover revised stories/workflow. ADR1–ADR7 select the providers/storage/export routes now reflected here; DA1 now approves the generated design and these reconciliations. The revised unit mapping received separate UA1=A generated-artifact approval at 2026-12-10T19:08:08Z; the final consistency checkpoint completes revised Inception.

The final assignment requires eventual Construction through Build and Test, runnable code, real results and complete setup documentation. This design/input review starts none of that work. Construction remains on hold. See the [generated Application Design](aidlc-docs/inception/application-design/application-design.md) and [itemized review](aidlc-docs/inception/plans/inception-revision-application-design-review.md); UGR1 approves the [current Units plan](aidlc-docs/inception/plans/unit-of-work-plan.md); its generated artifacts are approved through [UA1](aidlc-docs/inception/plans/inception-revision-units-approval-questions.md). See the [completion review and handoff](aidlc-docs/inception/plans/inception-revision-completion-review.md); Construction still requires separate authorization.

## December 15, 2026 · Optional inference pilot

Keep the loopback app and Ollama default. Permit the OpenAI Responses service only for an explicitly activated, isolated pilot on one backend. Use a restricted process-only OPENAI_API_KEY and an external persistent ledger. No new hosting, search service, frontend key or automated paid traffic.

The offline implementation pins openai 2.54.0. The only accepted Responses transport is httpx.MockTransport. Step 8.7 is locked even with both flags set. Python 3.12 and SQLite STRICT tables are required. The operator utility `scripts/inference_budget.py` uses `~/.trotters-inference` outside the repository. Its init, reconcile, receipt and report commands operate on a single ledger. Reconciliation uses integer nano-USD, Unix expiry within one hour, an explicit rate version and a credit isolation attestation. Prior spend excludes attempts already recorded in this ledger. A receipt requires a verified attempt ID and input, cached and output counts. Do not initialize or reconcile for routine tests. Use temporary ledgers only. [Verification and rollback](aidlc-docs/construction/U01/code/inference-verification.md).

[Amended design](aidlc-docs/construction/U01/nfr-design/hosted-inference.md) · [U01 approved offline plan](aidlc-docs/construction/plans/U01-code-generation-plan.md#step-8-amendment)

## Implemented environments · 16 December 2026

The offline-only statement above describes the original pilot. See [current local setup](README.md) and [configuration comparison](aidlc-docs/construction/U01/code/interactive-comparison.md). Qwen3:4b via Ollama remains the default. The two opt-in hosted launch modes use authenticated research, private local accounting and GPT-5.4 mini. They share monetary enforcement and differ in planning control. Never include credentials, local databases, private messages or runtime evidence in the repository. Formal clean installation and final environment reconciliation remain open.

8090 checkpoint, 16 December 2026. The shared interactive launcher verifies remaining free search capacity. Coordinated generation and edits share the trip allowance defined by [FR-03/04](aidlc-docs/inception/requirements/requirements.md). Optional venue lookup uses existing integrations. No dependency, provider or infrastructure change.

16 December 2026 · Coordinated 8090 uses automatic public-place lookup and omits forecast calls. The reproducible offline rehearsal uses port 8187, test-only credentials, a temporary ledger and SQLite, simulated HTTP and blocked external connections. Run instructions are in the README. No new provider or permanent default change.


## 8090 scope decision · 16 December 2026

The coordinated local 8090 target retains GPT-5.4 mini, authenticated Tavily, the Python coordinator, SQLite, ECB and public geographic services. Guest use does not require SMTP or mandatory registration. No added services, tracking or weather dependency on this path. Preserve the 8040 local Qwen and 8091 comparison configurations. The hosted role changes are approved design, pending generation and verification. Existing spending and credential enforcement continues.


## 16 December 2026 · U01 review

8090 uses GPT-5.4 mini with authenticated Tavily in the guest launcher. Keep private credentials and accounting records local. 8040 retains local Ollama Qwen3:4b and 8091 is experimental. The offline suite reused installed dependencies. Clean installation remains unverified. See [current evidence](aidlc-docs/construction/U01/code/gate-review.md).

## U01 submission scope · 16 December 2026

The [U01 decision](aidlc-docs/construction/plans/U01-scope-review.md) limits this prototype to synthetic trips on a trusted laptop. Server-side guest expiry and revocation are deferred. No provider, installation or spending changes.

## Formal verification · 16 December 2026

The [formal Build and Test results](aidlc-docs/construction/build-and-test/build-and-test-summary.md) supersede earlier testing status. The team approved the amended implementation. Offline checks and package installation passed with cached dependencies. The team subsequently confirmed the fresh-laptop walkthrough. Live quality remains unverified. The team approved the recorded results and stopped after Build and Test.
