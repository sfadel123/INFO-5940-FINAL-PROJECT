# Application Components

Status: Revised Application Design explicitly approved through DA1=A, recorded 2026-12-10T18:41:59Z. The prior plan and November approvals remain historical. No implemented product, working integration or passing test is claimed.

## Architecture and rationale

One local Python/FastAPI application serves its browser UI and calls local Ollama plus selected external providers. These fourteen logical components refine the old nine-component design; they are not fourteen servers, units or teammate assignments. Units Generation will reconcile the formal unit/module mapping after design approval. Existing example code remains unchanged.

ADR1 selects clear responsibility boundaries and a small Python-guided coordinator. C03 is a collection of focused application services, not a single all-purpose class. Typed internal calls, adapters, repository interfaces and pure validators separate policy from I/O. Original AD2 retains one bounded open generation/update request with waiting/error UI; no background job platform is introduced.

## Component catalog

| ID | Component | Responsibilities | Interface boundary | Direct internal dependencies |
| --- | --- | --- | --- | --- |
| C01 | Browser UI and HTTP boundary | Responsive English pages, accessible chat/day cards, profile and trip controls, conditional turn-taking speech, map views and download links. Notice external speech processing; preserve editable recognized text and typing fallback. | Typed /api/v1/ commands and sanitized views; browser is never the authority for owner, source, quota or accepted state. | C03, C10, C11 |
| C02 | Preference interpretation rules | Validate supplied profile/trip facts and distinguish confirmed facts, correctable inferences, strict constraints, optional wishes and current-versus-lasting changes; enforce optional-turn limit. | Pure draft/summary validation; model proposals arrive through C03/C04. No network or storage. | — |
| C03 | Trip application services | Coordinate intake, generation, variants, selected-plan acceptance, protected revision previews, ratings/locks/checklists, recovery and exports. Keep each use case small; Python owns sequencing and permits. | Application-service entry points take authorized context and typed commands; accepted mutations pass validation/version checks. | C02, C04, C05, C06, C07, C08, C09, C11, C12, C13, C14 |
| C04 | Model adapter | Call planned qwen3:4b via OpenAI Python client/Ollama for interpretation, focused queries, evidence extraction, fit explanations and draft plans; qwen3:8b remains unverified fallback. | Bounded tasks return typed proposals or failures. No direct searches, arbitrary code, persistence, auth secrets or authority to commit. | — |
| C05 | Discovery and source verification | Tavily discovery/baseline, bounded permitted retrieval of known source pages, original-language evidence and safe link-availability checks. Keep discovery, verification and link checking distinct. | Require the appropriate permit and safe URL policy; return provenance-bearing results. No new discovery hidden in verification. | — |
| C06 | Currency and price arithmetic | Acquire the selected ECB snapshot through a separate adapter; expose pure snapshot validation, currency conversion, price-unit normalization and category/party totals. | Typed available/unavailable rates and labeled money results; validators may call only its pure functions, never network acquisition. | — |
| C07 | Domain validation | Pure source ownership/reference, baseline/locality, distinctness, date/time/duration, constraints, protected-difference, geographic and safe-export validation. | Immutable ValidationContext plus proposal returns a report/validated snapshot. No I/O or direct storage changes. | C02, C06 (pure functions only) |
| C08 | Temporary session context | Random owner-bound sessions, two-hour idle expiry excluding active operations, temporary conversation/proposals/location and working evidence; clear on restart. | Session references and transient workspace access; no durable quota, saved-trip or source authority reconstructed from the browser. | — |
| C09 | Anonymous team evaluation | Explicit evaluation runs, final-snapshot projection, bounded source-link availability, latest star ratings and agreed KPI denominators; anonymous JSONL export and cleanup support. | Only allowlisted anonymous records persist; transient source URLs for checks never enter ratings.jsonl. No live-user telemetry. | C05, C14 (evaluation store only) |
| C10 | Identity and verification | Register, send/check real email codes using planned Gmail SMTP/TLS, authenticate, authorize owner context, sign out and revoke access. | Credentials and verification material remain outside model/search/logs. Account permissions/setup, authentication library and controls need NFR work. | C08, C14 (account repository) |
| C11 | Profile and history | Owner-scoped profile, favorites, private post-trip feedback, history projections and monthly/yearly recap; supply minimal relevant correctable preference context. | Profile/history repositories; current-trip edits are routed through C03 preview/confirmation. No automatic retraining or invented history. | C02, C14 |
| C12 | Location and weather | Nominatim lookups for known public places, Open-Meteo date-covered weather and public geocode caching; prepare coordinates/weather for Leaflet/OSM views and cached nearby filtering. | Provider-specific bounded requests; no personal/live-position submission to Nominatim, automatic discovery, route optimization or plan mutation. | C07, C14 (public geocode cache only) |
| C13 | Read-only exports | Render sanitized static HTML using the website's available visual styles and assets; generate .ics calendar downloads for the accepted version. | Frozen ExportView/CalendarView in, downloadable file out. No scripts, account/session tokens, private feedback or live editing; no automatic messages or calendar access. | C07 |
| C14 | Durable storage and repositories | SQLite behind purpose-specific account/profile/trip/evidence/quota/operation/history/geocode interfaces, plus separate anonymous JSONL file adapter. Coordinate durable writes/deletion. | Short atomic repository operations, explicit owner scoping, version/request receipts and durable attempt reservations. No model/provider orchestration. | — |

[Methods and types](component-methods.md), [service flows](services.md), [dependencies](component-dependency.md) and the [consolidated design](application-design.md) define the contracts together.

## Authority, storage and privacy

C14 holds authoritative selected durable state: owner-linked profiles/trips, selected citations and rate/baseline snapshots, consumed quotas and request/version information needed for recovery. C08 holds temporary session/workspace data and cannot mint fresh quota on reload/expiry/restart. Reopening a saved trip requires new valid authenticated context and owner/trip/source checks; a previously issued source ID alone grants no access.

C10 establishes identity, while every repository/service checks ownership at the actual read/mutation boundary. Shared types carry authenticated server context, not a browser-asserted owner ID. A public geocode cache contains only public place lookups/provider attribution, with no user identifiers or location history; it cannot expose another user's source registry or itinerary. Exact schemas, cache policies and auth mechanisms remain DEF-04/08/10 work.

C03 reserves each outbound discovery attempt durably before issuing its permit and preserves consumed quota on failure or restart. Accepted content commits only after all constraints and expected-version checks pass. Duplicate commands cannot repeat an external attempt or count the same user action twice. Detailed transaction/recovery algorithms are Construction design work, not implemented guarantees.

Model and source outputs are untrusted proposals. C04 receives only relevant bounded context; passwords, codes and identity fields are excluded. C05 returns retrieved evidence; server registration ties citations to the correct owner/trip/session. A loaded URL proves availability only, not the truth or freshness of a claim. Private feedback never enters C09's anonymous record or C13's shared view.

## Selected providers and retained scope

- ADR2: SQLite local storage behind repositories; no cloud database or new server.
- ADR3: Gmail delivery is planned, not configured or tested. Authenticated SMTP must use TLS; all other external HTTP APIs remain HTTPS. Provider sending credentials are separate from traveler login credentials.
- ADR4: Leaflet display with OSM public tiles and bounded Nominatim public-place lookup; whole-app policy limits apply across team laptops. Provider settings remain switchable.
- ADR5: Open-Meteo for noncommercial use, with supported-date checks and unavailable outcomes.
- ADR6/ADR7: static HTML and .ics downloads. Shared HTML can use the website visual style, with permitted assets bundled as appropriate; exact palette/fonts/layout are not newly selected here.
- Retain planned Qwen/Ollama/OpenAI client, Tavily, ECB, English conditional browser speech, one destination/1–10 days, party/category budgets and all 41 approved stories. No feature is silently removed.

Provider controls, data lifecycles, limits and remaining decisions are consolidated in [application-design.md](application-design.md). Application code stays at the repository root during later authorized Construction. This package changes documentation only.

## December 15, 2026 · Optional inference pilot

C03 owns provider policy and operation identity. C04 owns local and hosted transports. C14 owns durable usage reservations. These remain internal responsibilities within the fourteen modules.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../../construction/U01/nfr-design/8091-planning-refactor.md) · Implementation pending.

On 8091 C04 directs semantic choices, research, selection, revisions and review through C03. C01 submits prose unchanged. C02 validates facts. C05/C06/C07/C12 supply evidence, arithmetic, validation and geography. C14 enforces durable versions and permits. Earlier Python ownership of semantic sequencing is superseded for this path only.
