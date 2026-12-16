# U01 Code Generation Plan

**Status:** Team approved all steps and file paths at 2026-12-12T01:08:13Z (UTC recording time). Implementation in progress.

## Authority and sequence

U01 is the sole application unit. Follow the [approved unit story and requirement map](../../inception/application-design/unit-of-work-story-map.md) for each of the 41 stories and 176 acceptance criteria and the [25-edge direct dependency matrix](../../inception/application-design/unit-of-work-dependency.md) for the fourteen modules. [Functional Design](../U01/functional-design/business-logic-model.md), [NFR Design](../U01/nfr-design/nfr-design-patterns.md) and [Infrastructure Design](../U01/infrastructure-design/infrastructure-design.md) govern implementation. Existing standalone examples are outside the change set. All file paths below are explicit and relative to repository root. Keep application code at the root under src/ and tests/; workflow summaries go under aidlc-docs/. No paid provider, hosting or additional application unit is in scope.

The first milestone is a thin end-to-end typed trip flow with synthetic fixtures, followed by the approved live model and provider connections and the remaining features. Synthetic fixture checks do not count as live results. Run early Qwen qualification in Step 2 before model-dependent implementation. If environment setup is blocked, record the blocker, advance only independent steps after plan approval, and return to the blocked integration when verified. Adjust exact file paths or substantive design through documented review before acting. Mark checkboxes as executed and record actual results in state and audit.

## Approved-scope execution steps

- [ ] **Step 1 — Scaffold and private paths.** Create `pyproject.toml`, `requirements.txt`, `requirements-dev.txt`, `.env.example`, `src/travel_planner/__init__.py`, `src/travel_planner/config.py`, `src/travel_planner/contracts.py`, `tests/conftest.py`, and `tests/fixtures/trip_cases.json`. Update `.gitignore` to cover private runtime and secrets, SQLite/journals, virtual/test artifacts and ratings. Verify ignore rules before data creation. Resolve and record actual compatible package versions for Python 3.12 and local test stack. Preserve typed boundaries, version IDs and explicit result states.
- [ ] **Step 2 — Early setup and qualification.** Verify/reference-laptop Python 3.12 and Ollama availability and loopback binding. Create `scripts/qualify_model.py` as a standalone synthetic benchmark harness and `tests/fixtures/model_qualification.json`. Test qwen3:4b with small extraction/query/sourced-draft and response-rejection cases plus the ten-day multi-variant workload; log actual time, memory, schema/citation outcomes and failures. Keep malformed-output simulation distinct from observed model behavior. Record evidence in `aidlc-docs/construction/U01/code/environment-verification.md`. If blocked, keep Step 6 gated and advance independent steps. No confirmed higher-memory fallback host.
- [ ] **Step 3 — Pure business rules and tests.** Create `src/travel_planner/preferences.py`, `src/travel_planner/currency/__init__.py`, `src/travel_planner/currency/costs.py`, `src/travel_planner/validation/__init__.py`, `src/travel_planner/validation/evidence.py`, `src/travel_planner/validation/schedule.py`, `src/travel_planner/validation/plan.py`, `tests/unit/test_preferences.py`, `tests/unit/test_costs.py`, `tests/unit/test_validation.py`, `tests/property/test_properties.py`. Implement input confirmation, mode ranking, source ownership contracts, budget and interval validation. Track round-trip and invariant evidence, seeds/shrinking and the ≥80% required coverage target. Trace intake/cost/schedule via US-01/02/03/04/05/06/07/23/24/25/30/41 and their mapped FRs.
- [ ] **Step 4 — Persistence and identity.** Create `src/travel_planner/repositories/__init__.py`, `src/travel_planner/repositories/sqlite.py`, `src/travel_planner/repositories/migrations/001_initial.sql`, `src/travel_planner/repositories/evaluation_file.py`, `src/travel_planner/identity/__init__.py`, `src/travel_planner/identity/accounts.py`, `src/travel_planner/identity/mail.py`, `src/travel_planner/sessions.py`, `src/travel_planner/profiles/__init__.py`, `src/travel_planner/profiles/history.py`, `tests/unit/test_repositories.py`, `tests/integration/test_identity.py`. Cover account/challenge/credential, profiles/trips, evidence/quota/replay, protection and rating, public cache and detached anonymous publication. Exercise restart, owner isolation, expiry/revocation and deletion. Actual Gmail activation waits for authorized configuration. Trace US-13/18/19/20/35–40.
- [x] **Step 5 — First typed-trip milestone.** Create `src/travel_planner/main.py`, `src/travel_planner/coordinator.py`, `src/travel_planner/application/__init__.py`, `src/travel_planner/application/planning.py`, `src/travel_planner/web/__init__.py`, `src/travel_planner/web/routes.py`, `src/travel_planner/templates/index.html`, `src/travel_planner/static/app.css`, `src/travel_planner/static/app.js`, `tests/api/test_typed_trip.py`. Demonstrate typed intake, confirmation, an authorized fixture-backed proposal, validation and accepted plan through real local app paths. Test permissions, typed results and request IDs. Keep fixture providers confined to tests and make unavailable live capabilities visible. Trace US-01/02/05/06/12/14.
- [ ] **Step 6 — Bounded live planning adapters and orchestration.** Create `src/travel_planner/adapters/__init__.py`, `src/travel_planner/adapters/model.py`, `src/travel_planner/adapters/search.py`, `src/travel_planner/adapters/sources.py`, `src/travel_planner/currency/ecb.py`, `src/travel_planner/application/admission.py`, `src/travel_planner/application/revisions.py`, `tests/integration/test_planning.py`, `tests/api/test_streaming.py`. Update `src/travel_planner/main.py`, `src/travel_planner/coordinator.py`, `src/travel_planner/application/planning.py`, `src/travel_planner/web/routes.py`. Apply provider access/policy checks before relying on each integration. Enforce one app-wide slot, per-trip checks, preserved quotas, deadlines, streaming/disconnect recovery, source claims, baseline, currency and variant rules. Verify actual model/provider results deliberately. Trace US-03/04/07/09–13/22–25/28–30/35/41.
- [ ] **Step 7 — Geography, exports, history and evaluation.** Create `src/travel_planner/geography/__init__.py`, `src/travel_planner/geography/locations.py`, `src/travel_planner/geography/weather.py`, `src/travel_planner/exports/__init__.py`, `src/travel_planner/exports/html.py`, `src/travel_planner/exports/calendar.py`, `src/travel_planner/evaluation/__init__.py`, `src/travel_planner/evaluation/metrics.py`, `src/travel_planner/evaluation/service.py`, `src/travel_planner/application/trip_views.py`, `tests/integration/test_geography.py`, `tests/integration/test_exports_evaluation.py`. Update `src/travel_planner/coordinator.py`, `src/travel_planner/profiles/history.py`, `src/travel_planner/web/routes.py`, `tests/property/test_properties.py`. Cover scoped cached/weather and deliberate discovery, safe HTML/ICS, favoriting/ratings/feedback/recaps, deliberate anonymous cleanup and actual final-only denominators. Trace US-08/15–17/26–29/31–34/36–40.
- [ ] **Step 8 — Complete browser flows and test gates.** Update `src/travel_planner/templates/index.html`, `src/travel_planner/static/app.css`, `src/travel_planner/static/app.js`, `src/travel_planner/web/routes.py`. Create `tests/api/test_browser_contracts.py`, `tests/api/test_trip_actions.py`, `.github/workflows/ci.yml`. Implement remaining account, profile/history, editable speech text, map/nearby/weather, confirmation and export controls. Verify progress, responsive Chrome/Safari, typed fallback, and safe age/source labels. Record actual browser/voice results and limitations. CI runs synthetic pytest, coverage and seeded Hypothesis without credentials. Trace US-08–21/26–40 via acceptance map.
- [ ] **Step 9 — Document and review generated unit.** Update `README.md`. Create `aidlc-docs/construction/U01/code/business-logic-summary.md`, `aidlc-docs/construction/U01/code/api-summary.md`, `aidlc-docs/construction/U01/code/repository-summary.md`, `aidlc-docs/construction/U01/code/frontend-summary.md`, and `aidlc-docs/construction/U01/code/implementation-verification.md`. Document intentional design decisions before dependent code, setup/start/test commands, API semantics and evidence. Confirm actual names/NetIDs separately if absent. Reconcile all exact story criteria and tests; preserve measured failures and incomplete integrations. Have the team read and run generated code and approve it separately before whole-product Build and Test.

## Approval and outstanding evidence

Approval covers the ordered nine steps and listed paths. Runtime private files are local artifacts, not source deliverables. Update this plan, state and append-only audit as steps finish. The plan relies on team-reported free provider access and GitHub Actions availability, and proposes synthetic CI fixtures. Actual reference Mac setup, Tavily access, Gmail delivery led by Sophia, later browser/provider verification, reviewer and cleanup/fresh-setup ownership remain to be confirmed. The shared laptop plan needs explicit evidence of each teammate's run and the README fresh-laptop walkthrough at Build and Test. No requirement or story changes are proposed by this file plan. Reopen approval for a material scope/behavior change. Keep all required verification including PBT-02/03/07/08/09. Security and Resiliency Baselines remain disabled.

## In-progress execution checkpoint

- [x] Create Step 1 scaffold and verify private ignore paths. Step 1 remains open for installed and tested dependency versions.
- [x] Add the Step 2 preliminary harness and run its initial check. [Evidence](../U01/code/environment-verification.md) records the blocked Ollama connection; Step 2 remains open.
- [x] Add initial Step 3 rules and tests, Step 4 trip persistence, and Step 5 proposal validation. Direct smoke checks passed. These steps remain open for full scope and approved-runtime tests.

- [x] Implement the Step 5 isolated synthetic page, session, preview and acceptance endpoints, and API regression coverage. Direct Python 3.12 save/replay smoke check passed. User browser walkthrough passed and SQLite confirmed one accepted plan. Automated API verification passed; full suite passed 10 tests.

- [x] Add the Step 6 Ollama adapter and structured-response test cases. Browser wiring, provider integration, and adapter verification remain open until results are recorded.

- [x] Connect a separate sample preview button to local Qwen; validate the activity selection against server-side sample IDs and preserve it on acceptance. Automated and live browser verification and live-source integration remain open.

- [x] Implement the first source-backed preview slice: bounded Tavily baseline/discovery, registered source IDs, local Qwen selection, and cited partial-plan persistence. Fixture search with live Qwen and SQLite passed. Real Tavily access, full itinerary variants, price verification, revisions, and progress streaming remain open.

### Step 6 consolidated verification

- [x] Confirm the partial live Paris itinerary, saved budget revision and controlled admission conversion using live ECB rates.
- [ ] Complete remaining scoped edits, date-sensitive evidence, source and baseline checks, and lodging variants.
- [ ] Exercise stream success, interruption and recovery, deadline and quota enforcement, and the ten-day workload.
- [ ] Verify the consolidated build in one browser session, including preview, edit, confirmation and interrupted preview. Record actual results before closing Step 6.
- [x] Exercise a ten-day date range with one fixture activity, three possible stays, saved selection and date move. Exercise cancellation at a phase boundary, subsequent preview, timeout and SQLite quota guard.
- [x] Check module 10 JavaScript syntax and simulated saved-plan display, move and restoration.

- [x] Live API progress, Paris preview, save and date move on 8010. Replay alias normalization against captured titles and verify module 10 served on 8011.

- [x] Browser module 10 live save, budget confirmation and conflicting date move rejection (6:44 PM screenshot).
- [x] Wire attraction-mode selection and original-currency budgets through the request, live planner, saved plan and activity-budget revision. Hidden gems currently recognizes direct venue independence evidence.
- [ ] Verify the updated browser controls with live providers. Add supported locality evidence beyond direct venue independence, including dated events and qualifying local publications.

### Step 7 started
- [x] Step 6 successful date move reported by team. Other open checks retained.
- [x] Step 7 offline nearby filtering and final-only evaluation calculations. Four focused unittest cases passed.
- [x] Connect saved data, weather, map, exports, history and evaluation reporting. See the integration and browser evidence below. Team scoring remains open.

- [x] Run combined Step 7 offline tests for distance, display weather, accepted HTML and ICS snapshots, history, private reports and detached metrics. Twelve passed.

- [x] Run all current API, integration, property and unit files together. 32 passed, one warning.
- [x] Add saved-plan HTML and calendar preview or downloads, persistent ratings and favorites, completion and feedback, and recap controls.
- [x] Add explicit public-place and forecast lookups, map controls and browser-local nearby filtering.
- [x] Add version-checked anonymous evaluation staging and retryable local JSONL publication.
- [x] Pass 14 focused geography, export, report and evaluation cases.
- [x] Verify the saved-trip browser flow, live map and forecast, calendar insertion and detached-data cleanup in temporary storage. The full evaluation is tracked separately below.

- [x] Pass the 24-test API and Step 7 regression batch with fixture providers. Verify detached cleanup in temporary storage.

- [x] Verify module 11 sample save, history, export links and persistent activity feedback in the browser.
- [x] Verify live Louvre lookup, public tile response and destination-local Open-Meteo forecast.
- [x] Verify Apple Calendar recognizes the synthesized ICS in the import chooser.
- [x] Implement automated source-link checks and pass the 18-test focused regression.
- [x] Prepare the F01–F10 evaluation run sheet and identify unsupported approved inputs.
- [x] Verify live browser map rendering and forecast on a saved itinerary. The Paris trip for December 13–15 rendered three venue markers, eight OpenStreetMap tiles, and Open-Meteo daily forecasts for all three dates.
- [x] Verify event insertion in a dedicated Apple Calendar test calendar. All three Paris events appeared on December 13–15 at the expected converted times.
- [x] Open the unique citation used by all three activities in the saved Paris test itinerary. Chrome displayed the page and all three cited venues.
- [ ] Verify the automated link checker on a network that resolves the citation hostname. The current run returned unavailable after a DNS lookup failure.
- [ ] Run the formal ten-case team round after the approved trip inputs are supported.

### Step 8 conversational intake checkpoint

- [x] Connect typed chat to local-model trip extraction, focused follow-ups, a reviewable trip summary and server-held confirmation before live generation. Reuse saved-trip preview and acceptance.
- [x] Add editable browser speech input when supported, with a typing fallback and notice about browser audio processing.
- [ ] Verify live local-model extraction and browser voice, including denied microphone access. Complete account/profile context, trip constraints and conversational revisions needed for the demo and team fixtures.

- [x] Correct follow-ups that repeat a known city, invent an attraction mode, or conflate a per-person total with category budgets. Focused Paris regression passed.
- [x] Show distinct speech permission, device and service errors with a typing fallback. Simulated error checks passed.
- [ ] Retest the corrected conversation and microphone in the restarted browser.

- [x] Prevent ordinary interests from being treated as hard requirements. Focused checks preserved the Paris example and still detected an explicitly required step-free route.
- [ ] Replay the Paris interests example in the restarted browser with the live model.

- [x] Prevent repeated chat prompts caused by invented transportation requests or conflicting model guesses about dates and category budgets. Replayed the reported Paris dialogue through confirmation readiness.
- [ ] Run the revised Paris dialogue in the live browser after the server loads the updated code.

- [x] Preserve usable interview facts when the model formats another field incorrectly. Verify the reported Paris message through the next budget question.
- [ ] Retest partial model extraction through the live browser after the server reloads.

- [x] Recover missing city and zone, retain dialogue and test the two-turn budget conversation.

- [x] Run six interview API cases including missing first-turn facts and conflicting model guesses during a budget reply. All six reported passes.

## Construction reconciliation recorded 2026-12-13T23:28:07Z

The original nine steps above are the approved baseline. Earlier progress notes describe individual runs. Use this table for current status. A step stays open when only some of its checks passed.

| Step | Evidence in this checkout | Remaining work |
| --- | --- | --- |
| 1 | Scaffold, manifests, fixtures and runtime exclusions exist. Python 3.12 ran the suite. | Resolve and verify reproducible dependency versions on a clean installation. |
| 2 | The sourced draft passed an isolated rerun. The ordered ten-day harness passed a warmed reproduction in 23.95 seconds after earlier failures. | Finish reference-device qualification including memory and integrated workload. |
| 3 | Preference, cost, validation and property tests exist. | Check the five required PBT obligations and all acceptance criteria against tests. |
| 4 | SQLite scopes trips to browser-session owners. Evaluation publication lives in evaluation/service.py in place of the planned repositories/evaluation_file.py. | Verified accounts, mail, durable profile and identity lifecycle tests remain open. Browser sessions do not implement account verification. |
| 5 | Typed preview, acceptance, save and replay passed. | Keep the regression checks. |
| 6 | Local Qwen and live discovery produced a cited Paris preview. Price coverage and hours are partial. | Verify full variants, quotas, interruption recovery, evidence quality and revisions against the plan. |
| 7 | Saved map and forecast, ICS insertion, manual source inspection and temporary cleanup have evidence. | Retry automated link checks after DNS failure and complete the ten-case team evaluation when prerequisites are met. |
| 8 | Multi-turn intake, editable local dictation, style-based budgets, confirmation button and partial-cost table are implemented. | Resolve typed confirmation loop, permission denial, remaining account flows, responsive Chrome/Safari checks, CI and coverage. Browser-contract and trip-action suites are absent as named. |
| 9 | Five interim summaries now describe the current implementation. | Finalize story traceability, setup and team review. Generated-code approval remains separate. |

### Implementation changes requiring review

The user requested qualitative spending, optional interests and lodging, and a conversational intake. These differ from the mandatory inputs in Functional Design rule 1. Local English transcription also changes the browser speech path. See the [business logic](../U01/code/business-logic-summary.md) and [frontend](../U01/code/frontend-summary.md) notes. Review these changes with the team before closing the design differences. Reconcile affected requirements, stories, vision and technical environment before submission. The original approvals remain historical.

Additional paths under src/travel_planner are application/advisor.py, spending.py, estimates.py and day_plan.py in that application directory, plus adapters/dictation.py and adapters/link_availability.py. Additional coverage lives in tests/api/test_advisor.py and tests/api/test_voice.py. Supporting scripts are scripts/setup_voice.py and scripts/append_audit.py. This inventory records actual changes without retroactive approval.

### Step 8 conversational confirmation

- [x] Replay the Rome review question in the browser. “That looks good” started live generation for the January 10–13 group of four. No save requested.
- [x] Test approval, refusal, mixed correction, incomplete draft and duplicate approval. All 83 automated cases passed with seed 5940 and one dependency warning.
- [ ] Check the remaining account, permission, browser and evaluation requirements before closing Step 8.

- [x] Verify inline review in the browser. A four-day Rome trip revised to five days showed both versions with a single confirmation control above the composer. Automated tests cover unchanged replies, optional interests and daily limits.

Step 8 follow-up completed. Checked revised summary capitalization, owner isolation, source age and rebuilding a Rome preview under a search outage. Live provider verification remains outstanding for this run.

### Step 8 • Rome audit follow-up, Phases 1 and 2

Scope approved in the request to address the first two phases. Keep the existing provider permits, model deadlines, travel windows, explicit acceptance and saved-trip boundaries.

- [x] Separate general, interest, must-do and dining research in `src/travel_planner/coordinator.py`. Bound extraction batches and reserve validation time.
- [x] Share entity, evidence and topic checks in `src/travel_planner/application/research.py` and `day_plan.py`. Enforce local weekday evidence in `validation/schedule.py`.
- [x] Apply the approved FD05–FD10 fit factors in `application/estimates.py`, explain the result in `static/app.js` and test duplicate suppression.
- [x] Run synthetic regressions, the Rome source replay and browser validation. Document gaps without advancing the construction gate.

Verification used 110 passing tests and two Rome source sets. The live run made eight discovery attempts and returned 37 distinct sources. Some Qwen selections failed. The initial result admitted a collective heading and missed the class. Added checks for collective headings and repeated offer names with their own price, capacity, duration and starts. Browser replay with these same sources showed five experiences and ten meals including one 90-minute class listed by RomaEscape at EUR 60 per person on request. The final pass used saved sources without a new Tavily call. Currency conversion was unavailable and prices were incomplete. This is a preview, with date-specific availability still unconfirmed. Step 8 and team evaluation remain open.

### Step 8 • Cost coverage and Phase 3

- [x] Preserve original currencies and separate source prices, comparable ranges and unknowns. Keep estimates outside spending checks.
- [x] Choose feasible starts using pace, source hours, durations, meal service and available neighborhood or cached map evidence. Keep provider limits and existing booking protections.
- [x] Verify synthetic cases and Rome browser replay, record limitations and retain the open Construction gate.

120 tests passed, including synthetic coverage for currencies, menu services, calendar restrictions, travel times and clustering. Browser replay on port 8031 used saved Rome sources for January 10–14, 2027. Four travelers, 15 scheduled stops, 14 covered, EUR 198–260 per person and EUR 792–1040 for the party. One listed price, thirteen guide estimates and one unknown market. Seven stops had area information. No fresh search, USD conversion or routed journey verification. Step 8 and formal team evaluation remain open.

### Step 8 • Live search and daily visit targets

- [x] Restore live preview using existing free Tavily access. Retain search caps and rate limits.
- [x] Separate requested daily count from pace, retain breaks and budget checks and collapse duplicate market aliases.
- [x] Test count corrections and the Rome conversation. Keep the formal evaluation and construction gate open.

### Stop descriptions and photos

Previews and saved trips share the same introduction under each stop title. Exact matches use city and venue aliases in `application/stop_info.py`. The initial collection covers selected Rome landmarks. Other stops use activity or dining examples labeled “Example photo”. The planner can give a general tip when it lacks specific details. These summaries do not affect validation, scheduling or prices.

To expand coverage, add a licensed JPEG under `src/travel_planner/static`, record its creator, license and Commons source in `photos.json`, and register the city, aliases and description. Check that unrelated venues with similar names still show examples. No external photo requests are needed during planning.

Step 8 follow-up — Replace post-save budget and move forms with chat previews and explicit confirmations. Verify owner and version checks, cancellation, unavailable slots, history entry and the saved view. Step 8 remains open.

Step 8 follow-up — Limit reviews to past trips, resume planning in chat from saved preferences, and check public map coverage. Verify that broader changes preserve the original, the saved spending limits and version checks. Step 8 remains open.

Step 8 follow-up — Recognize described groups, preserve explicit corrections, and distinguish provider throttling from access errors. Verify owner and age checks for fallback evidence and require explicit keyless opt-in in the Mac launcher.

### Step 8 follow-up — Contextual day planning

Use the existing local model, scoped venue evidence and schedule validator to plan meals, duration, transitions and free time together. Preserve explicit traveler choices and make at most one advisory repair pass. Compare the same Rome evidence in browser, saved view, cost summary, public geography and exports. See [implementation and replay](../U01/code/contextual-planning.md). Step 8 remains open for team evaluation and review.

### Step 8 follow-up · Preview-first workflow

Implemented candidate geography and cost review, scoped chat drafts, explicit versioned save and reopening. See [verification and outstanding decisions](../U01/code/preview-workflow.md). Step 8 remains open.

### Step 8 follow-up · Venue quality and dictation

Trace the February Amsterdam record, then separate venue evidence from outbound links. Apply the same identity and suitability checks to model and fallback proposals. Reserve existing discovery capacity for scoped follow-ups, bound HTTPS verification, review duration and pricing, and test alternate cities. Keep local voice requests below 30 seconds and serialize them for continuous microphone use. Preserve typed review and explicit send. Record live versus replay evidence separately.

[Amsterdam results and limitations](../U01/code/amsterdam-quality.md) record two authenticated runs, separate Qwen replays, 174 passing tests and local voice checks. Step 8 remains open for price, location and link coverage, physical microphone validation and live verification of the last duration change.

### Step 8 follow-up · Venue links, prices and geography

Retain the existing provider limits and explicit public map action. Use venue-specific links found inside evidence and matched map records, apply existing bounded HTTPS checks, match geographic branches more precisely and prioritize service-specific local price evidence on short trips. Compare fresh results with the February Amsterdam baseline. Keep comparisons separate from spending limits.

### Step 8 · Approved isolated comparison only

[ADR4 pilot addendum](../U01/code/ADR4-pilot.md). Freeze public inputs and previous results, implement a standalone opt-in resolver, test bounded failures and privacy, compare provider and control results with independent evidence, and assess unchanged selection timings separately. Await explicit approval for any rollout or optimization.

### Step 8 · MVP frontend priority

The isolated provider evaluation is closed for the MVP. Preserve the existing backend. Prioritize the approved browser paths, usability, failure states and end-to-end verification. See the [handoff and remaining gates](../U01/code/frontend-handoff.md). Await the detailed design instructions. Steps 8 and 9 stay open.

### December 14, 2026 · trotters review pause

U01 Step 8 remains open. Homepage 9e204d3 and conversational UI ede2562 reached personal review. See construction/U01/code/trotters-chat.md under aidlc-docs for tests and gaps. Wait for explicit team confirmation before Increment 3. No formal gate advanced.

### 2026-12-14 · Increment 2 interpretation correction

Explicit team authorization in audit event 20261214-interpretation-approved. Within Step 8, simplify the existing single local call, merge evidenced information across clauses, protect prior facts and corrections, constrain follow-ups to unsettled essentials, pass soft dining wishes through existing application contracts and test both real and controlled responses. Keep validation, feasibility, privacy, provider and approval boundaries. No acceptance change or Increment 3. Verify against 08e9cd8.

### December 14, 2026 · Evidence and workspace implementation

Approval 20261214-split-workspace-approval supersedes the earlier Increment 2 pause. Within U01 Step 8, replay Split under the current limits, enforce source-local venue evidence and coverage-aware follow-ups, then implement the Make workspace and synchronized map, weather and budget with the existing session and provider controls. Check Rome and Amsterdam, the live Split flow and conversational editing. Preserve recovery history. No formal acceptance, Increment 5 or provider rollout implied.

### London review · Step 8 · Increments 3 and 4

- [x] Locate the original London preview and check runtime prerequisites.
- [x] Correct evidence, duplication, scheduling, pricing and geographic handling and test backend.
- [x] Correct the workspace and verify browser contracts.
- [ ] Verify authenticated live London flow, screenshots, edits and responsive behavior.
- [ ] Verify remote publication and obtain team review before advancing.

### December 14 | Increment 5 implementation review

- [x] Record explicit authorization to begin Increment 5 and resume Step 4 identity work while keeping generation and map corrections open.
- [x] Connect accepted history, dedicated navigation, profile and manual entry. Check guest save, reopen, conversational revision, resave and refresh in the running application.
- [x] Exercise code limits, account lifecycle, separate ownership, preferences and guest recovery using isolated transport.
- [ ] Verify authorized Gmail delivery, registration, settings, session expiry and account isolation in real browsers. Confirm outstanding FR-20 details.
- [ ] Complete location coverage and generation quality corrections, the browser matrix, accessibility review, remaining integration evidence and verified remote publication.

See [Rome navigation review](../U01/code/increment-5-review.md). Step 4 and Step 8 remain open.

### December 15 · Increments 3 and 4

- [x] Add scoped venue identity, source offers, lookup validation and controlled editing regressions.
- [x] Attempt four authenticated browser journeys and record limitations in [quality verification](../U01/code/quality-verification.md).
- [ ] Resolve live coverage and verify all saved edits, map accuracy and conversion availability on final build before acceptance.

## Step 8 amendment

December 15, 2026 · Design revisions authorized by Option A. **Approved 2026-12-15T22:16:15Z (UTC recording time).** The team approved the full amendment and paths. Offline execution of 8.1–8.6 starts after context reset. Step 8.7 remains separately gated. The December 12 approval remains historical and covers only the original scope. The [pilot design](../U01/nfr-design/hosted-inference.md) and the steps below define the sole proposed exception to the paid-provider exclusion. All earlier unaffected steps, tests and outstanding gates remain in force. No new frontend, production data use, live activation, provider switch by default or unrelated work.

All paths relative to repository root. Follow the [U01 mapping](../../inception/application-design/unit-of-work-story-map.md). One unit, existing C03/C04/C07/C14 boundaries. Execute in order and record actual evidence before checking each box.

- [x] **8.1 Offline isolation and configuration** (US-12/18–21). Update `tests/conftest.py` first to deny hosted egress even with environment credentials. Update `requirements.txt`, `.env.example`, `.gitignore`, `src/travel_planner/config.py` and `src/travel_planner/contracts.py`. Verify and pin a compatible SDK. Add local default, separate disabled activation and live-test flags, empty key placeholder, immutable request and usage contracts. Create `tests/unit/test_provider_config.py`. Verify missing, conflicting and unsupported settings fail safely. No user-facing provider selector.
- [x] **8.2 Durable accounting** (US-12/13/35). Create `src/travel_planner/repositories/inference_ledger.py`, `src/travel_planner/repositories/migrations/001_inference_ledger.sql` for a separate ledger only, `src/travel_planner/application/inference_budget.py`, `scripts/inference_budget.py`, `tests/unit/test_inference_budget.py`, `tests/integration/test_inference_ledger.py` and `tests/property/test_inference_budget.py`. Implement operator initialization, reconciliation, rate checks, bounded reservations and sanitized reports. Verify integer math, cached tokens, duplicate dispatch, crash recovery, concurrency across processes, deletion, phase isolation and missing ledger denial. Preserve existing trip tables.
- [x] **8.3 Provider contract** (US-01/02/04/09/12/23). Update `src/travel_planner/adapters/model.py` for explicit capabilities. Create `src/travel_planner/adapters/openai_responses.py`, `src/travel_planner/adapters/model_schema.py`, `tests/unit/test_openai_responses.py` and `tests/property/test_model_schema.py`. Implement bounded text-only requests and structured results. Verify output caps, redaction, unknown usage, timeouts, 429, malformed output, refusals, omission versus removal and local compatibility using offline transports.
- [x] **8.4 Integrate all model paths** (US-01–07/09–13/21–25/30/41). Create `src/travel_planner/application/inference.py` under C03. Update `src/travel_planner/main.py`, `src/travel_planner/coordinator.py`, `src/travel_planner/application/advisor.py`, `src/travel_planner/application/chat_edits.py` and `src/travel_planner/application/day_review.py`. Route every eligible invocation through scoped admission and settlement. Keep sample local. Replace transport-specific review with capability checks. Create `tests/integration/test_provider_routing.py` and update `tests/api/test_conversation_integrity.py`. Verify no direct bypass, real input rejection, no silent fallback, saved-trip parity and deterministic validation.
- [x] **8.5 Build comparison harness offline** (US-01–07/09–13/22–27/30/41). Create `scripts/compare_inference.py`, `tests/fixtures/inference_scenarios.json` for synthetic criteria only and `tests/integration/test_inference_comparison.py`. Freeze private sanitized fixture hashes and compare identical inputs per the design. Test accounting and metrics with fake providers. No fresh search, paid calls or production-store access in ordinary runs.
- [x] **8.6 Verification and review** (all mapped criteria affected above). Run the existing suite, coverage and seeded Hypothesis with shrinking, including PBT-02/03/07/08/09. Verify local startup and rollback, secret exclusions and offline egress denial. Update `README.md`, `tech-env.md`, `aidlc-docs/construction/plans/U01-code-generation-plan.md`, `aidlc-docs/audit.md` and `aidlc-docs/aidlc-state.md`. Create `aidlc-docs/construction/U01/code/inference-verification.md` covering logic, API, repository, unchanged frontend, test results, failure cases, outstanding limitations and live cost preflight. Stop for separate live authorization. No new CI secrets or deployment changes.
- [ ] **8.7 Separately gated pilot**. Only after offline review, explicit live authorization and verified existing credits, use the 8.5 harness and update the 8.6 verification record, plan, audit and state. Apply the USD 1 pilot and USD 0.30 per-city limits. Report incomplete cases. Stop before any optimization, expanded exposure, default change or acceptance. Reopen the plan for changed paths or material scope.

[Approval record](U01-hosted-inference-questions.md) · Keep the public branch documentation synchronized at required gates. Verify the remote and remind the team to reset context. Never merge PR #1 as part of this plan.

### Step 8.7 amendment · December 15, 2026

The attached Step 8.7 instruction in audit event u01-87-authorized-1215 authorizes the live comparison and supersedes the former financial and activation limits. Earlier entries remain historical. Use existing provider, coordinator, ledger, API and comparison paths from 8.1–8.6. Add scripts/configure_openai.py, scripts/live_comparison.py and a Step 8.7 verification record. No default switch or merge.

- [x] Verify working checkout and synchronize reviewed 0cf8f58 changes via the existing public branch. Public checkpoint 44a7d07.
- [x] Verify official rates and active promotional coverage privately. Recheck before spending.
- [x] Test persistent private credentials, new ceilings, admission and accounting before allowing live dispatch.
- [x] Diagnose Busan and preserve comparable evidence for all three destinations.
- [x] Run matched live replays, and one representative authenticated browser journey. Keep metrics and attribution separate.
- [x] Only after baseline, evaluate isolated optimizations and document the recommendation.
- [x] Publish reviewed changes and verify PR head and evidence. Retain outstanding checks.

- [x] Isolated Mendoza browser check on 8079. Two edits persisted after reopening and refresh. No park, no confirmed prices, zero of three locations matched. Account checks remain separate.

#### Step 8.7 evidence recovery

- [x] Reconcile original receipts and compare saved outputs with transport results.
- [x] Capture complete private schedules, stage timing and transport outcomes on repeat runs. Retain one-use admission and the original limits.
- [x] Compare interest coverage, pricing and geographic evidence. Record gaps separately from confirmed causes.

### Step 8.8 · Option C

The initial direction and design approval was followed by offline approval in u01-option-c-offline-approval-1215. The [planning and tool design](../U01/nfr-design/option-c-planning.md) and [approval question](U01-option-c-questions.md) govern this amendment. Existing Step 8 findings remain open. No user stories are newly accepted.

- [x] 8.8 Review measured failures and record planner responsibilities, six contracts, evidence lifecycle, limits, recovery, verification and rollback.
- [x] Align requirements, application and unit designs, technical decisions, infrastructure boundaries and workflow state.
- [x] Obtain the team's explicit implementation decision before touching code.

#### Approved offline sequence through 8.12 only

Paths below are relative to src/travel_planner unless explicitly marked as repository paths. Each increment requires tests and evidence before proceeding. Option B approved offline Steps 8.9–8.12. All later actions remain gated.

- [x] 8.9 Define typed tool and proposal contracts in contracts.py and application/planning_tools.py. Extend adapters/openai_responses.py and application/inference.py behind a disabled evaluation setting in config.py. Exercise tool results, refusals, strict parsing and final responses with synthetic transports. Deny real dispatch. Test unknown fields, unauthorized operations, loop limits and redaction.
- [x] 8.10 Connect application/research.py, venue_record.py, venue_quality.py, adapters/search.py, currency and geography through C03. Use injected fixtures for all external services. Preserve source boundaries, aliases, pricing units and consent. Test multilingual names, missing rates, ambiguous locations and discovery permits.
- [x] 8.11 Add structured planning and correction in coordinator.py and application/planning.py. Reuse day_plan.py, day_review.py and timing.py validators. Test changing interests, duplicate branches, included meals, impossible schedules and a failed second repair. Keep the accepted plan intact.
- [x] 8.12 Integrate draft-only conversational revisions in application/advisor.py, working.py, revisions.py and web/routes.py using existing repository version checks and UI contracts. Verify save/reopen, interruption, protected stops, voice fallback and local rollback. Extend repository tests under tests/unit, tests/integration, tests/api and tests/property. Record offline results under aidlc-docs/construction/U01/code. Stop for review.
- [x] 8.13 planning only · [Readiness, limits, budget and paired evaluation protocol](U01-step-8-13.md). Offline checkpoint accepted.
- [x] 8.13 offline implementation · [R1–R3 evidence](../U01/code/step-8-13-readiness.md). Synthetic traffic only.
- [x] 8.13 [Offline corrections and protocol review](../U01/code/step-8-13-v2.md) prepared.
- [x] 8.13 [Controlled study plus supplemental Tromsø](../U01/code/step-8-13-v2-live.md) executed. Acceptance criteria unmet. Separate approval required for changes to application/inference_budget.py or repositories/inference_ledger.py. Reconcile prior spend, review city and itinerary limits, verify promotional coverage and reserve each operation. Compare original orchestration with GPT-led Tavily on matched fixtures, then authorized live research. Integrated OpenAI search requires its own approval before testing B or hybrid fallback. No automatic spending.
- [ ] 8.14 Present measured quality, latency, cost, safety and rollback evidence. Obtain a separate team decision before switching the default, retiring any legacy path or proceeding to formal Code Generation acceptance or Build and Test. Keep PR #1 unmerged.
