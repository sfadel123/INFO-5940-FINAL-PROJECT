# U01 Code Generation Plan

**Status:** Team approved all steps and file paths at 2026-12-12T01:08:13Z (UTC recording time). The team approved generated code under the [amended scope](U01-scope-review.md). See [formal results](../build-and-test/build-and-test-summary.md). Earlier unchecked criteria remain visible.

## Authority and sequence

U01 is the sole application unit. Follow the [approved unit story and requirement map](../../inception/application-design/unit-of-work-story-map.md) for each of the 41 stories and 176 acceptance criteria and the [25-edge direct dependency matrix](../../inception/application-design/unit-of-work-dependency.md) for the fourteen modules. [Functional Design](../U01/functional-design/business-logic-model.md), [NFR Design](../U01/nfr-design/nfr-design-patterns.md) and [Infrastructure Design](../U01/infrastructure-design/infrastructure-design.md) govern implementation. Existing standalone examples are outside the change set. All file paths below are explicit and relative to repository root. Keep application code at the root under src/ and tests/; workflow summaries go under aidlc-docs/. No paid provider, hosting or additional application unit is in scope.

The first milestone is a thin end-to-end typed trip flow with synthetic fixtures, followed by the approved live model and provider connections and the remaining features. Synthetic fixture checks do not count as live results. Run early Qwen qualification in Step 2 before model-dependent implementation. If environment setup is blocked, record the blocker, advance only independent steps after plan approval, and return to the blocked integration when verified. Adjust exact file paths or substantive design through documented review before acting. Mark checkboxes as executed and record actual results in state and audit.

## Approved-scope execution steps

- [x] **Step 1 — Scaffold and private paths.** Create `pyproject.toml`, `requirements.txt`, `requirements-dev.txt`, `.env.example`, `src/travel_planner/__init__.py`, `src/travel_planner/config.py`, `src/travel_planner/contracts.py`, `tests/conftest.py`, and `tests/fixtures/trip_cases.json`. Update `.gitignore` to cover private runtime and secrets, SQLite/journals, virtual/test artifacts and ratings. Verify ignore rules before data creation. Resolve and record actual compatible package versions for Python 3.12 and local test stack. Preserve typed boundaries, version IDs and explicit result states.
- [ ] **Step 2 — Early setup and qualification.** Verify/reference-laptop Python 3.12 and Ollama availability and loopback binding. Create `scripts/qualify_model.py` as a standalone synthetic benchmark harness and `tests/fixtures/model_qualification.json`. Test qwen3:4b with small extraction/query/sourced-draft and response-rejection cases plus the ten-day multi-variant workload; log actual time, memory, schema/citation outcomes and failures. Keep malformed-output simulation distinct from observed model behavior. Record evidence in `aidlc-docs/construction/U01/code/environment-verification.md`. If blocked, keep Step 6 gated and advance independent steps. No confirmed higher-memory fallback host.
- [ ] **Step 3 — Pure business rules and tests.** Create `src/travel_planner/preferences.py`, `src/travel_planner/currency/__init__.py`, `src/travel_planner/currency/costs.py`, `src/travel_planner/validation/__init__.py`, `src/travel_planner/validation/evidence.py`, `src/travel_planner/validation/schedule.py`, `src/travel_planner/validation/plan.py`, `tests/unit/test_preferences.py`, `tests/unit/test_costs.py`, `tests/unit/test_validation.py`, `tests/property/test_properties.py`. Implement input confirmation, mode ranking, source ownership contracts, budget and interval validation. Track round-trip and invariant evidence, seeds/shrinking and the ≥80% required coverage target. Trace intake/cost/schedule via US-01/02/03/04/05/06/07/23/24/25/30/41 and their mapped FRs.
- [ ] **Step 4 — Persistence and identity.** Create `src/travel_planner/repositories/__init__.py`, `src/travel_planner/repositories/sqlite.py`, `src/travel_planner/repositories/migrations/001_initial.sql`, `src/travel_planner/repositories/evaluation_file.py`, `src/travel_planner/identity/__init__.py`, `src/travel_planner/identity/accounts.py`, `src/travel_planner/identity/mail.py`, `src/travel_planner/sessions.py`, `src/travel_planner/profiles/__init__.py`, `src/travel_planner/profiles/history.py`, `tests/unit/test_repositories.py`, `tests/integration/test_identity.py`. Cover account/challenge/credential, profiles/trips, evidence/quota/replay, protection and rating, public cache and detached anonymous publication. Exercise restart, owner isolation, expiry/revocation and deletion. Actual Gmail activation waits for authorized configuration. Trace US-13/18/19/20/35–40.
- [x] **Step 5 — First typed-trip milestone.** Create `src/travel_planner/main.py`, `src/travel_planner/coordinator.py`, `src/travel_planner/application/__init__.py`, `src/travel_planner/application/planning.py`, `src/travel_planner/web/__init__.py`, `src/travel_planner/web/routes.py`, `src/travel_planner/templates/index.html`, `src/travel_planner/static/app.css`, `src/travel_planner/static/app.js`, `tests/api/test_typed_trip.py`. Demonstrate typed intake, confirmation, an authorized fixture-backed proposal, validation and accepted plan through real local app paths. Test permissions, typed results and request IDs. Keep fixture providers confined to tests and make unavailable live capabilities visible. Trace US-01/02/05/06/12/14.
- [ ] **Step 6 — Bounded live planning adapters and orchestration.** Create `src/travel_planner/adapters/__init__.py`, `src/travel_planner/adapters/model.py`, `src/travel_planner/adapters/search.py`, `src/travel_planner/adapters/sources.py`, `src/travel_planner/currency/ecb.py`, `src/travel_planner/application/admission.py`, `src/travel_planner/application/revisions.py`, `tests/integration/test_planning.py`, `tests/api/test_streaming.py`. Update `src/travel_planner/main.py`, `src/travel_planner/coordinator.py`, `src/travel_planner/application/planning.py`, `src/travel_planner/web/routes.py`. Apply provider access/policy checks before relying on each integration. Enforce one app-wide slot, per-trip checks, preserved quotas, deadlines, streaming/disconnect recovery, source claims, baseline, currency and variant rules. Verify actual model/provider results deliberately. Trace US-03/04/07/09–13/22–25/28–30/35/41.
- [ ] **Step 7 — Geography, exports, history and evaluation.** Create `src/travel_planner/geography/__init__.py`, `src/travel_planner/geography/locations.py`, `src/travel_planner/geography/weather.py`, `src/travel_planner/exports/__init__.py`, `src/travel_planner/exports/html.py`, `src/travel_planner/exports/calendar.py`, `src/travel_planner/evaluation/__init__.py`, `src/travel_planner/evaluation/metrics.py`, `src/travel_planner/evaluation/service.py`, `src/travel_planner/application/trip_views.py`, `tests/integration/test_geography.py`, `tests/integration/test_exports_evaluation.py`. Update `src/travel_planner/coordinator.py`, `src/travel_planner/profiles/history.py`, `src/travel_planner/web/routes.py`, `tests/property/test_properties.py`. Cover scoped cached/weather and deliberate discovery, safe HTML/ICS, favoriting/ratings/feedback/recaps, deliberate anonymous cleanup and actual final-only denominators. Trace US-08/15–17/26–29/31–34/36–40.
- [ ] **Step 8 — Complete browser flows and test gates.** Update `src/travel_planner/templates/index.html`, `src/travel_planner/static/app.css`, `src/travel_planner/static/app.js`, `src/travel_planner/web/routes.py`. Create `tests/api/test_browser_contracts.py`, `tests/api/test_trip_actions.py`, `.github/workflows/ci.yml`. Implement remaining account, profile/history, editable speech text, map/nearby/weather, confirmation and export controls. Verify progress, responsive Chrome/Safari, typed fallback, and safe age/source labels. Record actual browser/voice results and limitations. CI runs synthetic pytest, coverage and seeded Hypothesis without credentials. Trace US-08–21/26–40 via acceptance map.
- [x] **Step 9 — Document and review generated unit.** Update `README.md`. Create `aidlc-docs/construction/U01/code/business-logic-summary.md`, `aidlc-docs/construction/U01/code/api-summary.md`, `aidlc-docs/construction/U01/code/repository-summary.md`, `aidlc-docs/construction/U01/code/frontend-summary.md`, and `aidlc-docs/construction/U01/code/implementation-verification.md`. Document intentional design decisions before dependent code, setup/start/test commands, API semantics and evidence. Confirm actual names/NetIDs separately if absent. Reconcile all exact story criteria and tests; preserve measured failures and incomplete integrations. Have the team read and run generated code and approve it separately before whole-product Build and Test.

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

The original nine steps above are the approved baseline. Earlier progress notes describe individual runs. This table records the December 13 status. A step stays open when only some of its checks passed.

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
- [x] 8.14 Present measured quality, latency, cost, safety and rollback evidence. Obtain a separate team decision before switching the default, retiring any legacy path or proceeding to formal Code Generation acceptance or Build and Test. Keep PR #1 unmerged.

## Interactive refactor

**Step 8.13 · U01 · R1–R3 offline candidate at first handoff.** This was the execution order for the 8091 [approved design](../U01/nfr-design/8091-planning-refactor.md). Existing steps and unresolved obligations remain. R labels identify work inside Step 8, not new AI-DLC stages. The [authorization record](U01-8091-review.md) controls execution.

**Deliver first:** R1–R3 produce one real frontend workflow with intact conversation, sourced activities and meals, compound changes and durable acceptance. Exercise it offline with isolated provider responses under the recorded approval. The first working candidate must remain useful with unresolved prices and map points. A live browser demonstration requires a separate decision. Do not wait for optional polish, launch a fourth planner or call a fixture demonstration proof of live intelligence.

### R0 · Planning record

- [x] Reconcile D01–D07 against FR-01–29, NFR-01–06, the 41-story U01 mapping, existing C01–C14 responsibilities and historical Step 8 evidence.
- [x] Define the tool, state, permission, financial, completeness and recovery boundaries in the design amendment. Preserve original product and experimental baselines.
- [x] Prepare the numbered change sequence, file inventory, evidence requirements and decision record.
- [x] Receive explicit approval for implementation and separately for offline verification before acting on either.

**Execution rules.** Paths in backticks below are repository-relative. A leading S/ expands to src/travel_planner/ and A/ to src/travel_planner/application/. T/ expands to tests/ and D/ to aidlc-docs/construction/U01/code/. Files are edits unless marked new. The unit is an existing local application with no dependent application unit. No scaffold, runtime installation, deployment artifact, database migration or provider change is planned. Use additive versioned JSON in SQLite. Stop for a plan amendment if new persistent structures, dependencies or files are needed. Keep secrets, databases, usage traces and traveler data outside Git.

For each slice, keep the new behavior isolated until its paired checks pass. Retain the last usable build on failure. Mark a checkbox only after the listed work is performed, recording actual evidence and outstanding issues. No release, provider dispatch, Git checkpoint or publication is implied. Request a recoverable Git checkpoint before implementation if desired. Preserve the working 846c21b and public 839471f references and the separate uncommitted documentation. Do not roll back ledgers, trip permits or newer accepted records.

### R1 · Prose and state across the real interface · high complexity

US-01/02/09/10/11/12/13/14/30/35. FR-01/02/13–17. D01/02/06. Starts after approval. Pair steps 1–4 to prevent an incompatible browser and server.

- [x] 1. In `scripts/interactive_gpt.py`, `S/main.py` _assemble and `S/coordinator.py` SampleTrips.interview/offline_plan, expose the interactive mode explicitly. Preserve authenticated-only injection, guest separation, timeouts, stream cancellation and model pin. Prevent provider fallback. Trace route, phase and outcome without raw text. Do not change legacy modes.
- [x] 2. Extend `S/contracts.py` and `S/preferences.py`. Add `A/trip_state.py` (new, pure merge and projection shared by preview and reopen). Define turn, fact, scope, cohort, frequency, multi-operation diff and version. Replace superseded facts by ID, preserve unrelated facts and reject contradictions explicitly. Resolve date, local zone and group ambiguity without city switches. Stage an allocation for confirmation when only a total is given.
- [x] 3. Add `A/conversation.py` (new, one interpreter across existing routes). Adapt `S/web/routes.py` interview, confirmed_interview, chat_preview, draft and save_draft, `A/advisor.py` agent_preferences, `A/working.py` revise and `A/revisions.py` protect_visits. Use one agent turn service for all prose, including questions and fresh research. Isolate classic chat_edits.resolve and single-target EditIntent. Never pass agent state to classic move or budget writes. Keep confirmation, request digest, protected visits and scoped secondary changes.
- [x] 4. Connect `S/static/app.js` submit/editSaved/showPreview and `S/templates/index.html` to the service. Preserve explicit buttons. Bind current and pending facts, evidence revision and preview digest in `S/repositories/sqlite.py` agent_catalog/accept and `A/trip_views.py` saved_view. Isolate draft enrichment, enforce expected version and atomic acceptance. Preserve historical reads and revision counts.
- [x] 5. In `T/api/test_conversation_integrity.py`, `T/api/test_agent_drafts.py`, `T/unit/test_repositories.py` and `T/property/test_agent_contracts.py`, check corrected counts, tentative versus strict wishes, negative compound changes, no-op questions, discard, stale tabs, duplicate submit, ownership and reopen. Confirm all clauses reach one interpreter in initial preview, unsaved edit and saved states.

Exit when corrections persist without unexpected changes and legacy routes still work. If scope leaks or a stale write succeeds, disable the new turn path as a unit and keep accepted snapshots readable.

### R2 · Trustworthy previews · medium complexity

US-03/04/05/06/23/25/30. FR-05–09/13/28. D03/05. Depends on R1 fact and visit IDs. Pair with R3 before judging generation quality.

- [x] 6. Add `A/quality.py` (new, shared need and day assessment independent of schedule validation). Adapt `A/planning.py` project_schedule, `A/day_review.py` annotate, `A/timing.py` day_bounds and `S/validation/plan.py`, `S/validation/schedule.py`, `S/validation/evidence.py` fit_score. Preserve all hard checks and seven factor weights. Show lower-score tradeoffs. Require feature evidence for fulfilled needs, separate meals, detect repeats and explain partial dates or intentional rest.
- [x] 7. In `A/discovery.py` research_gaps/nominate and `S/static/app.js` renderPlan, preserve supported fit explanations and surface each unresolved item. Do not force search from raw counts. Add status and accessible diff styling in `S/static/app.css`.
- [x] 8. Update `T/integration/test_agent_schedule.py`, `T/unit/test_venue_coverage.py` and `T/unit/test_validation.py`. Reject borrowed coverage, invented locality and conflicting sessions. Verify documented rest, missing days, protected meals, score calculation and legitimate lower-score selection.

Exit when a structurally valid but incomplete plan remains visibly partial. If assessment fails, retain the prior preview and block a false success.

### R3 · Research, registration, review and first browser milestone · high complexity

US-03/04/05/09/10/12/13/22/23/25/29. FR-03–09/13/15/16/28. D01/03/04. Depends on R1–R2. Change tool schema and producer/consumer together.

- [x] 9. In `S/preferences.py` discovery_cap, `S/coordinator.py` offline_plan, `S/repositories/sqlite.py` reserve_discovery and `A/discovery.py` research, enforce D04 for amended mode only. Persist separate baseline identity and usable results. Reserve each actual search before dispatch across edits and variants. Reuse caches and return typed exhaustion. Maintain historical test policies.
- [x] 10. In `S/contracts.py`, `A/discovery.py` listing_claim/nominate, `A/research.py`, `A/venue_record.py`, `A/venue_quality.py` and `A/admission.py`, register stable branches and independent experiences. Bind spans and qualifiers per claim. Batch nominations with separate results. Retain sources, aliases and retrieval dates. Reject sibling leakage and untrusted instructions. Do not discard sound identities for optional failures.
- [x] 11. Replace interactive internals of `A/inference.py` plan_offline/review_interactive and adjust `A/planning_tools.py`, `S/adapters/interactive.py`, `S/adapters/evaluation.py` and `S/adapters/live_trial.py`. Preserve strict transport and call correlation. Keep review tools available through repair. Process every batch item, bound no-progress, reserve finalization capacity and report retained drafts. Protect count, reserve, settle, hold and cancellation paths. Do not modify ledger balances or enable live calls.
- [x] 12. Update `T/integration/test_discovery.py`, `T/unit/test_interactive.py`, `T/unit/test_planner_tools.py`, `T/api/test_streaming.py` and `T/integration/test_inference_ledger.py`. Replace tool-free review assumptions while retaining safe-draft assertions. Inject malformed proposals, rejected claims, duplicate IDs, mixed batches, denied operations, interrupted streams, uncertain charges and exhausted pools. Verify one-day 8, four-day 14, ten-day 18 plus one independent baseline.
- [x] 13. Using `T/api/test_browser_contracts.py` and `T/integration/test_preview_workflow.py`, supplement markup checks with a separately authorized offline browser rehearsal using the real JS, FastAPI routes and isolated transport. Block all outbound providers, tiles and mail. Confirm the first journey described in the amendment, including fresh tool requests, save, reload and reopen. Record before/after views, failures and actual limitations in `D/implementation-verification.md`. No synthetic itinerary may be presented as live.

**First handoff.** Present this candidate for review immediately after step 13. Report gaps in estimates, maps and lodging. Seek distinct approval before any live run or restart. If offline wiring fails, diagnose the first divergence and repeat only the affected journey. Avoid another broad study. Keep R1–R3 behind the existing mode boundary until safe.

[Offline handoff and implementation notes](../U01/code/implementation-verification.md#8091-r1r3-offline-handoff). Checks cover the offline scope only. Shared validators and transports listed as integration points were reused without edits where possible. Steps 14–25 remain unapproved.

### Step 13 · Authorized offline follow-up

- [x] R1 · Show a concise review grounded in current facts. Keep category allocation and hard obligations visible. Make other details expandable.
- [x] R2 · Include frequency, scope and matched features in the variety review. Preserve the original repeated-food correction fixture.
- [x] R3 · Exercise a separate review-stage repair, then three unsaved changes, one question, one explicit save and reload. Test discard and undo independently. [Results](../U01/code/implementation-verification.md#continuous-editing-rehearsal).
- [ ] Await team review before any new work.

### Step 13 · Contract correction after the focused live failure

- [x] Trace all active 8091 contract families and decision ownership. Preserve the live failure separately.
- [x] Derive strict typed turn schemas, stage valid fields, hold conflicting groups and provide bounded internal feedback with redacted diagnostics.
- [x] Bind tool domains, isolate optional claim errors, guard compound amendments and verify malformed replies, schema-generated examples and actual HTTP routes offline. [Evidence](../U01/code/implementation-verification.md#8091-contract-correction-and-decision-ownership).
- [ ] Wait for review before any activation, restart or live interaction. No change to steps 14–25.

### Step 13 · User-authorized intake simplification after London

Corrective work under R1 steps 2–5 and the R3 handoff. US-01/02/09/10/11/12/13/14/30/35, FR-01/02/10/13/15, D01/02/06. No new unit, permission, migration or provider.

- [x] C1. Amend U01/nfr-design/8091-planning-refactor.md. In S/contracts.py, S/adapters/evaluation.py and A/conversation.py permit native Responses text or one optional state update on 8091. Separate trip length from actual dates.
- [x] C2. In A/conversation.py, A/trip_state.py and A/turn_validation.py retain independent deltas and transient context. Move readiness checks to explicit preparation. Keep S/web/routes.py draft confirmation, edits and existing planning boundaries intact.
- [x] C3. Exercise London, Paris, flexible preferences, multi-turn correction and confirmed preview through T/api/test_conversation_integrity.py and T/integration/test_preview_workflow.py. Document offline evidence and stop before live activation.

[Offline handoff](../U01/code/implementation-verification.md#8091-conversational-simplification). Await separate live approval.

### Step 13 · Authorized transport correction after Rome

- [x] Compare count and create payloads with official documentation. Align parallel tool settings, preserve billing policy, instrument failures and test the real adapter offline.
- [x] Record [reconciliation evidence and handoff](../U01/code/8091-transport.md). Keep the above-count receipt unresolved and dispatch blocked.
- [x] Obtain approval for discrepancy resolution and separate review of one live interaction before any paid call.
- [x] Use monetary settlement across operations, remove the interactive allocation, test the actual adapters offline and conservatively close the one reviewed reservation. Verify 8091 renewal and project headroom.
- [ ] Observe the first user-led interaction once submitted. No assistant-initiated paid verification.

### R4 · Shared geographic evidence · medium complexity

US-06/26/27/28/29. FR-08/23/24/29. D05/07. Depends on stable R3 identity. Preserve manual fallback.

- [ ] 14. In `S/web/routes.py` geography, `S/coordinator.py`, `A/planning_tools.py` check_geography and `S/geography/locations.py` lookup, share scoped permission, point roles and verified variants. Enforce pacing, caching, refusal, paging and lookup limits. Permit targeted follow-up after ambiguity. No raw GPS in research or persistent records.
- [ ] 15. Bind `S/geography/preview.py` geography, `S/geography/weather.py`, `S/static/app.js` addGeography and `S/templates/index.html` to selected variant and visit IDs. Label straight-line distance and unresolved legs. Remove inferred journey minutes on 8091. Preserve forecast source, date, unavailable state and units. Page-open movement filters cached items only, with manual fallback and explicit discovery.
- [ ] 16. Extend `T/integration/test_geography.py` and `T/property/test_properties.py` for consent denial, alternate scripts, multiple branches, meeting versus pickup, paging, radius boundaries, changed variants, forecast range and reopening. Require zero wrong pins. On failure suppress unverified pins and keep itinerary text usable.

### R5 · Financial comparisons and lodging · high complexity

US-07/24/25/31/41. FR-10/11/22/25. D06. Depends on R3 entity claims and R4 anchors. Keep calculator and charts together.

- [ ] 17. In `A/spending.py`, `S/currency/offers.py`, `S/currency/costs.py`, `S/currency/ecb.py` and `A/planning_tools.py` calculate_costs, support individual offer IDs, conditions, tiers, package coverage, fees, ranges, daily and trip limits. Compare alternatives before scheduling. Verify source currency and rate freshness, prevent overlapping coverage and distinguish unverified from free.
- [ ] 18. Extend `S/contracts.py`, `A/admission.py` lodging_options, `A/discovery.py` enrich, `A/planning.py` project_schedule, `A/estimates.py` breakdown, `S/static/app.js` drawBudget/stopPrice and `A/trip_views.py`. Generate one booked-anchor plan or up to three supported hotel variants using one pool. Compare separate room-night totals. Render one selected authoritative budget across cards, charts and reopen.
- [ ] 19. Expand `T/unit/test_costs.py`, `T/unit/test_group_budget_properties.py` and `T/integration/test_planning.py`. Require independent exact Decimal agreement, original-currency preservation, strict-scope handling, unbounded costs never certified, no stale FX repricing and no mixed variant totals. On invalid conversion retain previous snapshot and pause affected change.

### R6 · Product compatibility and mandatory evidence · high complexity

US-08/11/13–21/30–40. FR-12–21/25–27 and NFR-01–06. Depends on R1–R5. Keep guest isolation. Verify existing modules first and modify only demonstrated gaps within these paths.

- [ ] 20. Reconcile `S/main.py`, `S/web/routes.py`, `S/identity/accounts.py`, `S/identity/mail.py`, `S/profiles/history.py`, `S/adapters/dictation.py`, `S/static/app.js` and `S/templates/index.html` for owner scope, verified account path, history, deletion, settings, speech, editable text, keyboard controls and progress. Never expose account routes in the isolated guest launcher. Actual delivery or external speech checks require separate permission.
- [ ] 21. Verify `S/exports/html.py`, `S/exports/calendar.py`, `S/evaluation/service.py` and `S/evaluation/metrics.py` against accepted versions. Preserve booking status, ratings, anonymous export allowlist, accurate denominators, cleanup, calendar zones and static sharing. No real deletion in verification.
- [ ] 22. Extend `T/integration/test_identity.py`, `T/api/test_voice.py`, `T/integration/test_exports_evaluation.py` and `T/integration/test_provider_routing.py`. Check owner isolation, revoked sessions, denied input, exports, 8040 and 8090 compatibility. Verify clean setup and CI gap. Proposed new `.github/workflows/ci.yml` is limited to credential-free deterministic checks after separate review of publication and CI effects. Keep incompatible features gated and record unresolved mandatory gaps.

### R7 · Verification and handoff

- [ ] 23. With offline approval, exercise the three historical cases and held-out profiles in [the amended protocol](U01-step-8-13.md#refactor-verification). Use existing pytest and Hypothesis. PBT-02 round-trip typed facts, Decimal strings and snapshots. PBT-03 check supersession, quotas, cost scopes and radius invariants. PBT-07 generate domain-valid cohorts, dates and versions. PBT-08 retain shrinking and reproducible seeds. PBT-09 retain framework and CI evidence. Record coverage, narrow and desktop Chrome/Safari, keyboard, text fallback and sub-second acknowledgement evidence or mark untested.
- [ ] 24. Only after separate live permission, reconcile credits, ledgers, remaining permits and holds. Exercise one genuine browser journey, save the original output and measured timings, cost, errors and redacted screenshots. Compare matched evidence separately. No broader testing, permanent switch or promotion by implication.
- [ ] 25. Reconcile `D/business-logic-summary.md`, `D/api-summary.md`, `D/repository-summary.md`, `D/frontend-summary.md`, `D/implementation-verification.md`, `README.md`, `vision.md` and `tech-env.md` with actual delivery. Cross-check the 176 criteria, earlier open steps, reference laptop, clean install, team KPIs and unresolved authorizations. Maintain `aidlc-docs/audit.md`, `aidlc-docs/aidlc-state.md` and this plan at actual milestones. Keep historical failures. Step 8.14, Step 9 closure, formal acceptance, Build and Test, publishing and PR merge remain separate.

The course handoff still requires real Build and Test evidence, a fresh-laptop README check, a 5–7 minute presentation followed by a 5–7 minute demo, accessible repository and video links and individual peer evaluation. No deadline permits bypassing these checks.

## 16 December 2026 · User-selected 8090 MVP foundation

[Focused stabilization plan](U01-8090-stabilization.md) awaits approval. The coordinated path takes priority over the outstanding 8091 sequence. Preserve previous decisions and incomplete obligations. No application change, live execution, default selection or advancement is authorized by this entry.

### Publication checkpoint · 16 December 2026

The team authorized publication of already completed work and its documentation. See the [comparison and requirement mapping](../U01/code/interactive-comparison.md) before resuming. The earlier 8091 order is retained for traceability. Steps 14–25 remain unexecuted under that sequence. Do not infer approval to port, abandon or implement their outstanding requirements. The next decision is review of the proposed 8090 scope.

## 16 December 2026 · 8090 stabilization approval

Audit dec16-p1-p2-approved supersedes earlier pending labels. 8090 is the primary MVP foundation. Locally implement P1 with shared identity, request coverage and one coordinated review and rescheduling pass. Verify before P2 consent batches, pricing evidence, fit, timing and display. About 35 seconds is an objective only. Preserve existing financial enforcement, privacy, mandatory constraints and deployment defaults. No live testing, Git publication or subsequent stage authorized.


## 16 December 2026 · 8090 local stabilization verification

- [x] P1 steps 1–3 implemented and checked before P2. Identity, request coverage and existing review with bounded repair. FR-02–10, 13, 15, 22, 28.
- [x] P2 steps 4–7 implemented and checked offline. Consent queue, offer scope, recommendations, durations and display. FR-06–11, 17, 23, 28, 29 and NFR-02, 06.
- [ ] User-led verification pending authorization. Measure comparable generation time, costs, actual venue and meal diversity, requested experience coverage, map precision and pricing. Exercise changes, save and reopen. Check mobile and keyboard interaction. No formal acceptance.

See [implementation verification](../U01/code/implementation-verification.md). Earlier pending labels are historical. Continue at the same Code Generation gate.

## 16 December 2026 · Follow-up to unsuccessful 8090 verification

The prior live hold was lifted for one user-led verification only. Audit dec16-8090-p1-p2-live and dec16-8090-post-stabilization-rome record that attempt. Seven stops included five meals and two activities, with two map matches. The class was covered but one day had only meals. This supersedes the pending test status without changing the historical evidence.

Audit dec16-8090-four authorizes the following coordinated-path corrections in U01 Code Generation.

- [x] C1. Use confirmed interests for discovery and reserve existing searches for activity gaps (FR-02–08).
- [x] C2. Schedule GPT nominations only. Preserve scoped evidence, constraint checks and deliberate substitutions (FR-06–10, 13).
- [x] C3. Check location conflicts and bind public sites and meeting points before map lookup, preserving consent (FR-23, 29).
- [x] C4. Review daily coverage, preferences and variety. Let GPT direct bounded supplemental searches and recheck feasibility. Test the failure and independent examples offline (FR-07–10, 13, 15, 28).

Keep current financial controls and all later gates. No live retest, commits or publication authorized.

Local implementation and offline verification complete under dec16-8090-four and dec16-8090-four-general. See [offline evidence](../U01/code/implementation-verification.md). All destinations use the same coordinated path. New trips retain their shortlist for edits. No change to formal gates.

## 16 December 2026 · 8090 simplification after Prague

Audit dec16-8090-limits authorizes the presented recommendations. Reuse the coordinator, existing providers and financial policies. Preserve historical Qwen, agent and evaluation results.

- [x] S1. Balance discovery, meals, timing, personalization and review across trips within FR-03, 07, 08 and 28.
- [x] S2. Resolve public addresses and meeting points after consent with bounded attempts, provenance and honest precision (FR-23, 29).
- [x] S3. Display provisional admission estimates separately from confirmed costs and protect hard limits (FR-09–11).
- [x] S4. Improve questions and alternatives in existing chat and retain version and owner safeguards (FR-13, 15).
- [x] S5. Verify offline, record limits, checkpoint and check publication authorization. No formal stage change.

Completed locally on 16 December 2026. See the S1–S5 verification record. Publication permission applies to the reviewed public development branch only. No live run, merge or formal gate transition.

16 December 2026 · Interactive research renewal verified locally. 467 offline tests passed with one test-client deprecation warning. Tested renewal through 100 attempts, stale snapshot rejection, exhausted and zero balances, 401/429/503 handling, strict initial failure and recovery at final review with a visible notice. Frontend syntax checked. No new live verification, publication or stage change.

### 16 December 2026 · Coordinated transport follow-up

Approved by dec16-8090-hold-approved. Shared diagnostic handling and coordinated recovery implemented and verified offline. The live ledger confirmed a single conservative reconciliation, with no unresolved hold. See the interactive GPT launch record. No live inference by the assistant or stage advancement.

### 16 December 2026 · 8090 flexible allowance

Approval dec16-8090-flex-approved covers the coordinated allowance amendment and one user-led conversational verification. The implementation and offline checks are complete. See the U01 stabilization plan and implementation verification record. Traveller submission and broader product evaluation remain distinct. No acceptance, merge or stage advancement.

### 16 December 2026 · Follow-up approved under dec16-8090-quality

- [x] P1. Display consistent stop numbers, resolve multi-stop requests in context, reuse research for replacements, check identity, meal coverage and final repairs. Verify proposals, protection and generation offline.
- [x] P2. Offer optional lookup consent before generation, reconcile supported prices and expose incomplete coverage. Verify offline and stop before live testing.

Checked for implementation and offline verification only. See [verification results and limitations](../U01/code/implementation-verification.md). Live evaluation, generated-code acceptance and Build and Test remain open.

### File inventory for the reconciled 8090 checkpoint

Recorded after implementation. This is the actual paths changed since the preceding checkpoint, including earlier interactive recovery, discovery changes, quality corrections and the reconciliation. It is not evidence of a prior file-by-file approval.

1. `README.md`
2. `aidlc-docs/aidlc-state.md`
3. `aidlc-docs/audit.md`
4. `aidlc-docs/construction/U01/code/implementation-verification.md`
5. `aidlc-docs/construction/U01/code/interactive-comparison.md`
6. `aidlc-docs/construction/U01/code/interactive-gpt.md`
7. `aidlc-docs/construction/U01/functional-design/business-rules.md`
8. `aidlc-docs/construction/U01/functional-design/frontend-components.md`
9. `aidlc-docs/construction/U01/nfr-design/logical-components.md`
10. `aidlc-docs/construction/plans/U01-8090-stabilization.md`
11. `aidlc-docs/construction/plans/U01-code-generation-plan.md`
12. `aidlc-docs/inception/requirements/requirements.md`
13. `aidlc-docs/inception/user-stories/stories.md`
14. `scripts/interactive_gpt.py`
15. `src/travel_planner/adapters/interactive.py`
16. `src/travel_planner/application/chat_edits.py`
17. `src/travel_planner/application/day_plan.py`
18. `src/travel_planner/application/day_review.py`
19. `src/travel_planner/application/establishments.py`
20. `src/travel_planner/application/outlook.py`
21. `src/travel_planner/application/venue_record.py`
22. `src/travel_planner/application/working.py`
23. `src/travel_planner/coordinator.py`
24. `src/travel_planner/static/app.js`
25. `src/travel_planner/templates/index.html`
26. `src/travel_planner/web/routes.py`
27. `tech-env.md`
28. `tests/api/test_browser_contracts.py`
29. `tests/integration/test_8091_transport.py`
30. `tests/integration/test_coordinated_mvp.py`
31. `tests/unit/test_interactive.py`
32. `vision.md`

## 16 December 2026 · Coordinated MVP correction (u01-wire-start)

Within Step 8, approved corrective sequence. Application paths relative to src/travel_planner unless qualified.
1. [x] Reproduce editing at HTTP boundary. Add tests/integration/test_8090_wire.py and update tests/integration/test_8091_transport.py (repository paths). Correct adapters/model_schema.py, adapters/interactive.py and web/routes.py.
2. [x] Repair identity, experience coverage, review and additions in application/venue_record.py, application/day_plan.py, application/venue_quality.py, application/research.py (operator evidence added to inventory during verification), application/day_review.py, application/working.py, application/chat_edits.py and coordinator.py as needed.
3. [x] Apply map and weather scope in main.py, geography/preview.py, templates/index.html, static/app.js and routes. Update tests/integration/test_coordinated_mvp.py.
4. [x] Verify offline with isolated HTTP, guest session and browser. Record results in construction/U01/code/implementation-verification.md, README, vision, tech-env, state and audit. Publish reviewed checkpoint only. No live approval.

Implementation and offline verification completed. See [evidence](../U01/code/implementation-verification.md). Git publication is independently verifiable by branch and PR heads. Live checks remain open.


## 8090 scope decision · 16 December 2026

**Plan approved under dec16-8090-authority-build · coordinated 8090 only.** Scope and decision boundaries approved under dec16-scope-authority. This is the controlling sequence for the affected files only. Source paths relative to src/travel_planner unless qualified. Reuse current APIs, guest trip, evidence, draft and version records. No migration, new provider, model default, expenditure enforcement change or modification to historical results. Earlier unrelated obligations remain open.

### P1 · Intent and confirmation

1. [x] US-01/02/07/11/35. Update application/advisor.py, application/spending.py, application/planning.py, web/routes.py, coordinator.py and contracts.py. Preserve grounded updates and relevant context. Remove hosted prose recounting and keyword overrides. Keep objective date, scope and arithmetic checks.
2. [x] US-09/10/13/30. Update static/app.js, templates/index.html, application/chat_edits.py and application/working.py. Route hosted free text consistently and support mixed edits, questions, protected drafts, explicit acceptance and reopening.
3. [x] Verify P1 through tests/integration/test_8090_wire.py and tests/integration/test_coordinated_mvp.py at repository root. Include valid totals, corrections, conflicting evidence, partial replies and saved versus unsaved parity.

### P2 · Research, selection and scheduling

4. [x] US-03/04/22/23/24/25. Update coordinator.py, application/research.py, application/establishments.py, application/venue_quality.py, application/venue_record.py, adapters/sources.py and application/day_plan.py. Use model-proposed public searches within shared limits, independent fact verification, cross-source identity and real alternatives. Preserve baseline rules per mode.
5. [x] US-05/06/07/25/26/41. Update application/experience.py, application/timing.py, application/availability.py, application/estimates.py, application/outlook.py, application/stop_info.py, application/day_plan.py, validation/schedule.py, geography/preview.py and static/app.js. Preserve feasible GPT order, flexible meal and time defaults, sourced prices, verified locations and honest gaps. Isolate shared behavior for other configurations.
6. [x] Extend the two P1 integration files for multilingual aliases, distinct branches, unknown facts, meal inclusion, strict limits, alternative currencies and failed map matches. Check unaffected 8040 and 8091 paths offline.

### P3 · Final review and verification

7. [x] US-05/09/10/12/23/30. Update application/day_review.py, application/working.py, application/chat_edits.py and coordinator.py. Feed actionable reasons to existing bounded review, preserve requested outcomes and check the actual final schedule. Capture anonymized rejection counts and first binding limit. Leave accepted state intact on failure.
8. [x] Verify using both integration files, existing regression suite and isolated guest browser with HTTP fixtures. Exercise request, confirmation, itinerary, budget, map, compound edit, fresh research, discard, accept, save and reopen. Compare structured decisions with the rendered result. Include unrelated unseen examples and failures. No live inference or formal acceptance.
9. [x] Record actual outcomes in aidlc-docs/construction/U01/code/implementation-verification.md, aidlc-docs/construction/plans/U01-code-generation-plan.md, aidlc-docs/audit.md, aidlc-docs/aidlc-state.md and README.md. Recheck [requirements](../../inception/requirements/requirements.md) and [stories](../../inception/user-stories/stories.md) for drift. Keep separate live, generated-code and formal Build and Test gates.

Implementation authorized by dec16-8090-authority-build. Offline results recorded under dec16-8090-authority-result. Await separate live verification and code review.

## Focused 8090 follow-up under dec16-diagnostic-approval

1. [x] Align application/advisor.py, coordinator.py, web/routes.py and templates/index.html under src/travel_planner with the amended intake contract. Use existing local adapter diagnostics.
2. [x] Exercise mixed updates, missing dates and redaction in tests/integration/test_8090_wire.py. Run regressions. Test the actual coordinated browser within existing controls, correct demonstrated defects and disclose any unverified behavior.
3. [ ] Record the actual evidence in implementation-verification.md, audit.md and aidlc-state.md and publish reviewed changes. No formal gate advancement.

Step 2 live correction uses the same intake, coordinator, route, fixture and template files. Also update src/travel_planner/static/app.js to render the model note before a confirmation. Keep raw prompts and provider replies out of Git.
Step 2 also covers application/day_plan.py and application/day_review.py for scoped request fit and dining review, with regression checks in tests/integration/test_coordinated_mvp.py.

Step 2 continued after module 51 live evidence. Use the same advisor, coordinator, routes, template and HTTP fixture files to remove reply ambiguity, separate readiness from inquiry intent, preserve applicable search terms and verify through the actual provider boundary. Retain failed observations.
Additional observed defects in step 2 affect application/venue_record.py, coordinator.py and tests/integration/test_coordinated_mvp.py. Confirm identity and repair behavior offline before deploying.

### Approved 8090 dining and identity correction · Step 8

1. Update src/travel_planner/coordinator.py, application/day_plan.py, application/venue_record.py and application/day_review.py under the same package for context, evidence, coverage, identity and repair.
2. Align application/chat_edits.py and application/working.py for edit discovery. Update templates/index.html build marker.
3. Exercise tests/integration/test_coordinated_mvp.py and the offline suite before one actual browser retest. Preserve failures in U01/code/implementation-verification.md, audit.md and aidlc-state.md. Publish to the existing public branch without merge.

4. Follow-up to the live admission trace. Correct public food routing in coordinator.py, exercise confirmed versus unconfirmed topics in tests/integration/test_coordinated_mvp.py and update templates/index.html to distinguish the offline build. No additional live run.

5. Clarify the existing application/chat_edits.py resolution prompt and application/working.py guard messages. Use tests/integration/test_8090_wire.py to exercise the real interview boundary for search terms.

6. Adjust application/establishments.py scoped restaurant evidence and add an independent positive and negative case to tests/integration/test_coordinated_mvp.py.

### 8090 coverage correction
1. Update src/travel_planner/application/establishments.py, application/day_review.py and coordinator.py for venue evidence, follow-up research and request attribution.
2. Update static/app.js and templates/index.html for map control placement and accurate status.
3. Check tests/integration/test_coordinated_mvp.py and offline suite. Record results in U01/code/implementation-verification.md, audit.md and aidlc-state.md. No paid retest.

### 8090 P1–P3 decision fidelity follow-up
1. Review active module, approval history, requirements, stories and existing overrides. Preserve module 55. No changes to financial controls.
2. Update src/travel_planner/coordinator.py, application/day_plan.py, application/establishments.py, application/day_review.py, application/working.py, application/chat_edits.py and templates/index.html. Isolate unsupported heuristics and record outcomes through the existing validation channel.
3. Compare identical inputs before/after and exercise tests/integration/test_coordinated_mvp.py and tests/integration/test_8090_wire.py including privacy and real adapter decoding. Run regression suite. Check one focused live journey only after verified restart and credit checks.
4. Record results, limits and any remaining uncertainty in U01/code/implementation-verification.md, audit.md and aidlc-state.md. No stage change.

### Module 57 · coordinated order correction
1. Update src/travel_planner/application/chat_edits.py, working.py and timing.py for explicit exchanges, day references and existing feasibility checks.
2. Update src/travel_planner/main.py, static/app.js and templates/index.html for daily labels and header cleanup.
3. Check tests/integration/test_8090_wire.py, offline London replay and regression suite. Record outcomes in U01/code/implementation-verification.md, audit.md and aidlc-state.md. No stage advancement.

4. Update tests/api/test_browser_contracts.py for day-aware accessibility labels after the old global-index assertion failed. Align the offline request text with the two actual museum stops.

### Module 58 · reliability follow-up
1. Update src/travel_planner/coordinator.py, adapters/interactive.py and web/routes.py for intake instructions, transient interruption handling and safe UI messages.
2. Update geography/locations.py, geography/preview.py, static/app.js and templates/index.html for bounded map resolution, visibility and build identification.
3. Exercise tests/integration/test_8090_wire.py, tests/integration/test_8091_transport.py and tests/integration/test_coordinated_mvp.py plus existing financial and regression checks. Document outcomes in U01/code/implementation-verification.md, audit.md and aidlc-state.md. Reconcile only the reviewed snapshot using the existing launcher.

### Module 59 · Focused corrective work in U01
1. Under src/travel_planner/application update advisor.py, day_plan.py and establishments.py for distinct dining wishes, scoped evidence and admission names.
2. Update chat_edits.py and working.py for edit research and incomplete operations. Update static/app.js and templates/index.html for continuous editing.
3. Exercise tests/integration/test_8090_wire.py and replay available evidence offline. Record results in U01/code/implementation-verification.md, aidlc-state.md and audit.md. No stage change.

### Module 60 · Geography correction
1. Update src/travel_planner/geography/locations.py and preview.py for city, venue, retry and diagnostic handling including saved records.
2. Connect explicit assisted lookups in src/travel_planner/web/routes.py. Update static/app.js and templates/index.html in that package for progressive mapping.
3. Verify tests/integration/test_geography.py, saved itinerary and browser output. Record findings in U01/code/implementation-verification.md, audit.md and aidlc-state.md. Publish reviewed changes on the public development branch only.

## Module 60 review preparation · 16 December 2026

Documentation-only continuation of the approved review sequence. Approval to prepare is distinct from approval of the generated code.

1. Reconcile the original file checklist and scoped story index with observed results in U01/code/implementation-verification.md and U01/code/gate-review.md. Preserve prior checks and failures.
2. Update README.md, tech-env.md, vision.md and the four U01/code summaries (api-summary.md, business-logic-summary.md, frontend-summary.md and repository-summary.md). Preserve the 8090 requirements and story amendments.
3. Present the measured Step 8.14 decision using plans/U01-review-decision.md. Update aidlc-state.md and audit.md. Reconcile outstanding work before closing Step 9 or requesting final generated-code acceptance. No formal Build and Test artifacts in this preparation.

### Step 8.14 · Option A selected 16 December 2026

The team authorized the verification path in [the decision](U01-review-decision.md). The provider default, legacy paths and acceptance criteria remain in place. No new scope, live spend or final approval. Requirements and user stories unchanged.

1. Complete Step 8's tests/api/test_trip_actions.py with rejected save and ownership checks. Add .github/workflows/ci.yml for clean Python 3.12 setup, pip check, seeded offline pytest and the NFR-04 aggregate threshold.
2. Verify against the public source checkpoint in isolation. Update the review, team run sheet, verification log, README, state and audit. Keep remote CI execution and human observations separate from local results.

## Option A verification follow-up · 16 December 2026

Steps 3, 7, 8 and 9 only. Keep the application frozen.

- [x] Extend tests/property/test_properties.py for schedule buffers, USD identity, anonymous projection and metric denominators. Execute the seeded suite on the public tree.
- [x] Reconcile the story IDs, amended requirements, actual test paths and partial results. Update README and review records.
- [x] Record the shared team run, reported review and decision on the four scope gaps.
- [x] Obtain separate generated-code approval. Keep unverified criteria open.

- [x] Record Q1 C and Q2 A and submit specific scope changes for review.
- [x] Record the decision on those changes and propagate any approved amendments before a separate code decision.

- [x] Finish Step 3 verification in tests/property/test_properties.py for category isolation, mode eligibility and active request round trips. Repeat the offline workflow on both trees.

- [x] Present the [U01 generated-code review](U01-code-approval.md) for a distinct team decision. No approval assumed.

### Step 9 · UTC verification follow-up

- [x] Align the mock ECB date in tests/api/test_readiness.py with both the host and Mendoza calendars. Preserve the original USD and NOK assertions. Repeat both cases across date boundaries and repeat the seeded public suite in UTC. No application or acceptance changes.
