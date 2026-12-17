# U01 Frontend Components and Command Bindings

**Status:** Approved by the team at the Functional Design gate on 2026-12-10T20:10:48Z (UTC recording time). Browser support, performance and accessibility are verification obligations.

## Component hierarchy and state

| Component | Inputs and state | Actions and transitions |
| --- | --- | --- |
| App shell and verified account panel | Authenticated/verification states, active authorized session/trip, readable notices; credentials isolated from planning state | Register, enter code, resend, sign in, sign out, delete after explicit confirmation. Missing/expired access clears private views and prompts for sign-in/recovery. Disclose email/verification failure without exposing secret or provider diagnostics. |
| Trip workspace and chat | Draft fields, typed transcript display, intent/progress/error, correctable speech transcript, current confirmation summary and version | Submit text, correct extracted facts, skip optional questions, confirm summary, explicitly create a new trip, generate. Desktop shows chat beside plan; narrow screens stack with predictable focus order. |
| Profile and history panel | Owner-only reusable profile/settings, saved trip list, favorites, private feedback, period/recap state | Save current/future scope through explicit controls, open eligible saved trip, favorite or submit private feedback, select month/year, inspect empty/synthetic states. |
| Variant selector and day cards | Approved plan view/version, candidate variant summaries, source and evidence labels; distinguish activity, dining, lodging, reservations and gap count | Compare cost/schedule summaries, select one server-held variant and confirm. Expand details, inspect source links, report bookings/completion, rate 1–5, toggle explicit lock, request swap. |
| Schedule/conflict and revision panel | Base version, requested diff, estimate/rate changes, conflict and protected warnings, eligible confirm flag | Show both conflicting commitments and optional partial preview. Correct inputs or explicitly resolve conflict; only enable acceptance of an eligible server preview. Decline preserves accepted state. Reopen after conflict/reload. |
| Budget and booking panel | Category/party/per-person estimates, quote basis, coverage, original currency/dates, report labels | Clarify missing multiplier inline or through chat; show unknown separately from zero. Link to external booking/source destinations and display no payment fields. |
| Map, nearby and weather panel | Chosen view markers, uncertainty, optional current/manual point, radius, cached results, provider/coverage state and unit | Open map with attribution and textual list fallback. Request location permission, enter labeled manual location, adjust radius, explicitly request new discovery, switch temperature display. Movement filters cached candidates. Stop location access when leaving the page or disabling it. |
| Export review and evaluator panels | Accepted version, safe projection, selected export, confirmation/download status; deliberate evaluation completion and cleanup affordance | Preview static sharing content and download HTML or .ics. Explain manual import and copy lifecycle. Evaluator action sends only the selected trip command, displays recorded/pending/failure outcomes and never invents metrics. |

## Inputs, accessibility and recovery

Use native form controls with persistent labels, inline errors linked to fields and an error summary when useful. Visible focus, keyboard access, text status and readable contrast are required. Return focus to meaningful controls after a modal, preserve draft typed values on recoverable errors and prevent repeated submissions with the same request ID while pending. Allow text selection/source links and keyboard access to day cards and controls. Present progress and bounded failure with status announcements; do not move focus on routine progress. A stale tab refreshes the accepted view then asks the traveler to review and resubmit intentional changes. Confirm dialogs state what edits affect and keep a cancel action. A failed weather/map/voice interaction leaves the itinerary and typed path usable.

Speech is conditional English turn-taking. Show external-processing notice and explicit microphone control; present recognized text in an editable input before submission. Stop mic on disable/navigation/failure, and let travelers stop spoken replies. Never record app audio or make voice the sole way to finish. Exact device/browser coverage and lifecycle bounds remain DEF-09. Validate same fields on server even when browser has convenient input checks. Follow [domain bounds](domain-entities.md) for dates, budgets, party/room count, profile responses, input lengths, supported radius and star range.

## Planned HTTP bindings

The retained route family and proposed resource paths are design contracts. All owner operations use server-derived authentication, and versioned mutations use request ID and expected version as appropriate. Auth transport and final response envelope/security details remain for NFR Design.

| Browser actions | Binding | Ownership and result |
| --- | --- | --- |
| Sign-up, verification, resend, login/session, sign-out and deletion | POST /api/v1/accounts, /api/v1/accounts/verify, /api/v1/accounts/resend-code, /api/v1/sessions, /api/v1/sessions/sign-out; DELETE /api/v1/account | C01 → C10. Coordinate C08 session lifecycle through C03 as described in the logic model. |
| Load/edit profile, favorite, give private feedback, read history/recap | GET/PATCH /api/v1/profile; POST /api/v1/favorites, /api/v1/post-trip-feedback; GET /api/v1/history, /api/v1/recaps | C01 → C03 → C11; trip-applicable preference changes require preview. |
| Text/transcript, confirmation, create trip | POST /api/v1/chat, /api/v1/confirm-preferences, /api/v1/confirm-new-trip | C01 → C03; correctable result, versioned summary, deliberate new trip. |
| Generate/read/select variant | POST /api/v1/generate, /api/v1/select-variant; GET /api/v1/trips/{trip_id} | C01 → C03; documented purpose-bound permits and canonical variant only. |
| Stars, protections, booking and scoped revision | POST /api/v1/feedback, /api/v1/protections, /api/v1/update-itinerary, /api/v1/confirm-revision | Separate rating/protection from revision acceptance; rejected or unavailable previews preserve plan. |
| Map/weather/nearby | GET /api/v1/trips/{trip_id}/map, /api/v1/trips/{trip_id}/weather; POST /api/v1/nearby/filter, /api/v1/nearby/discover | C01 → C03 → C12 for geography; transient position in request body for filtering; explicit discovery through C03 shared permit. |
| Sharing and calendar | GET /api/v1/trips/{trip_id}/export-preview; POST /api/v1/trips/{trip_id}/exports | C01 → C03 → C13; authorize the selected accepted version and validate allowlist. |
| Evaluation and cleanup | POST /api/v1/evaluation/complete, /api/v1/evaluation/cleanup | Explicit team-scoped action through permitted interfaces; separate from normal product flow. |

Use structured expected product outcomes and safe field-level messages. Preserve approved 422 validation, 401 authentication, non-disclosing 404 unauthorized/missing private resources, 410 expired session, 409 version/replay conflict, 429 throttling and safe 502/503/504 upstream distinctions. No implementation, live provider or browser success implied.

## Coverage

See the [approved unit story map](../../../inception/application-design/unit-of-work-story-map.md) for exact assignments and criteria. Identity/profile/interview cover the account and preference journeys; discovery, variants, costs and daily feasibility use the validated business rules; visit-time tools cover map/weather/nearby; change controls preserve version and protected state; exports and history maintain read-only and owner boundaries; evaluation stays private and deliberate. The original acceptance criteria remain the verification source.

## December 14 implementation mapping for Increment 5

The Figma Make reference [REDACTED prototype share link] separates Home, Planner, Trips and Profile. The exported TopNav, TripSummary, Trips, Profile and index.css informed the template. The existing browser module keeps one mounted planner while switching views. My trips obtains accepted snapshots from GET /sample/saved. Reopening uses the selected version and trip ID without invoking discovery or generation. The tab stores only a selected ID for refresh. The server checks ownership. Resolve unsaved changes before replacing a draft. Manual entry belongs on Home.

The prototype's sample traveler, mock records and inactive controls do not establish identity or storage. The current local route family under /sample/account provides code issuance, registration, login, profile updates, logout and deletion. This maps the intended commands to the existing mounted router. The proposed /api/v1 contract remains outstanding. Account and guest data stay separate. Only new conversations receive supported defaults. Per-trip preferences and saved snapshots do not update the profile. Name, email, birthday, credentials and verification material are excluded from planner defaults. Personal airport and accommodation notes remain reference fields. See [implementation and gaps](../code/increment-5-review.md).

### Step 8 review correction | December 15, 2026

Render the destination, dates and nights, travelers, original budget with supplementary equivalent, accommodation, broad themes and requested experiences in the existing request card. A pending currency prompt can show a card but cannot start generation. Keep the existing composer for dictation and typed replies. Make changes prompts and focuses it. Preserve prior cards as history. A saved plan stays visible while proposed preference changes are under review. Stop or finish active generation before submitting another turn.

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../nfr-design/8091-planning-refactor.md) · Implementation pending.

The current composer sends free text without classification. Keep explicit controls, accessible progress, editable speech, focus and navigation. Show one preview diff, supported reasons, per-date gaps, uncertainty, budget deltas and permission status. Use the same selected version, visit IDs and point records for cards, map, saved views and exports.


## 16 December 2026 · 8090 local stabilization verification

FR-07, 10, 17, 23, 29. Keep individual prices, sources and Budget. Omit spend from day headings. Show unmatched requests and open meals. Map consent starts successive batches for a trip in this tab. Show pending, verified and unresolved states. Stop prevents further batches, but an in-flight server lookup may finish. Refresh requires renewed consent.

## 16 December 2026 · Coordinated itinerary and consent reconciliation

US-05/09/14. Number visible stop titles and accessible discussion labels across days, using the current itinerary order. Preview a replacement group together before saving. Numbers are display references, never persistent visit identifiers.

US-26/27. The confirmation checkbox starts unchecked. Explain public venue website, OpenStreetMap and Open-Meteo disclosures. With permission, start the existing lookup queue on render and reuse permission for this trip in this tab. Reset the checkbox after building and on a new conversation. Preserve manual lookup, cancellation and unresolved states. No device location is requested.

US-07/24/41. Show priced stop counts, excluded stops with reasons, open meals and lodging exclusions. Keep category and party estimates distinct from verified spending. Map coverage and complete pricing remain unverified.

## 16 December 2026 · Coordinated MVP correction (u01-wire-start)

On 8090 replace confirmation opt-in with a short disclosure near the planner and automatic public-stop lookup at render. No private location, weather controls or forecast requests. Keep interruption and retry. Show a shortfall message instead of unconditional success. Show actionable editing errors while reserving technical diagnostics for local logs.


## 8090 scope decision · 16 December 2026

Use the same hosted interpretation for free text before and after save. Keep explicit buttons and selected stop IDs. Show current facts, editable assumptions and strict limits, unresolved experiences, verified map status and partial costs. A draft change can be reviewed, accepted or discarded without saving. Keep keyboard and typed fallback. Guest onboarding is sufficient. Weather, tracking, recaps and multi-hotel itinerary switching are outside this MVP.
