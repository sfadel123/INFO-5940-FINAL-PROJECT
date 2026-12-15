# U01 Environment Verification

## Observed results

| Check | Actual result |
| --- | --- |
| Reference shell | arm64, command-line tools Python 3.9.6. Python 3.12 and Ollama not found on PATH or in checked standard paths. |
| Package access | PyPI connection timed out after five seconds. pytest, Hypothesis, FastAPI, Pydantic, Jinja2 and HTTPX are unavailable to the current Python. |
| Local Ollama | Loopback port 11434 refused connection. Qualification harness rejected the synthetic malformed reply, then stopped on the first live request; no model output, latency or memory result measured. |
| Direct Python smoke | Passed on Python 3.9.6 for discovery limits, room/night arithmetic, USD ratios, half-up rounding, scoring, a synthetic proposal and SQLite ownership/version/replay. |
| Syntax | Initial compileall hit a denied macOS bytecode cache path. Retried with a temporary writable cache and compiled source, harness and test files. |
| Private-path checks | Git ignores representative runtime database path, .env and ratings.jsonl. |
| Full suite | pytest could not start because it is unavailable. Hypothesis, Python 3.12 compatibility, dependency pins, coverage and provider behavior remain unverified. |

The approved Python 3.12 target remains in place. Dependency files contain provisional compatibility ranges; resolve, test and pin them in the approved runtime. The benchmark harness is preliminary; complete memory measurement and cold/warm qualification on the reference laptop. No live provider checks or full typed browser milestone completed. SQLite currently covers initial trip/version/replay persistence only.

## Python installation follow-up

Recorded 2026-12-12T01:18:37Z. Python 3.12.16 works at /opt/homebrew/bin/python3.12 and .venv was created. pip returned no matching distribution for FastAPI in this shell. Ollama was not found on PATH and loopback refused connection.

## Initial local Qwen results

Recorded 2026-12-12T01:29:37Z. Local Ollama responded and listed qwen3:4b. User terminal screenshot shows synthetic malformed response rejected, multi_fact_intake passed in 93.74s and typed_query passed in 44.15s. Remaining case outputs and package-install outcome were not visible.

## Full initial harness output

Recorded 2026-12-12T01:32:10Z from the supplied Terminal screenshot. Intake passed in 93.74s and typed query passed in 44.15s. Sourced draft returned but failed validation in 25.28s; the harness did not print which field failed. Ten-day variants timed out at 120.01s. The existing configuration did not qualify on this run. A separate environment check found FastAPI, pytest, Hypothesis and openai still absent. No fallback or scope change selected.

## Package installation follow-up

Recorded 2026-12-12T01:36:53Z. Verified distributions in .venv: FastAPI 0.168.0, pytest 9.2.0, Hypothesis 6.173.2 and OpenAI 2.54.0. Dependency check and pytest were started; results pending at this observation.

## Python 3.12 test results

Recorded 2026-12-12T01:42:24Z. .venv/bin/python -m pytest -q completed with 9 passes in 168.98 seconds. This is the current suite, including the existing property tests. The separate pip check has not reported a result at this checkpoint. No live-model qualification inferred.

Recorded 2026-12-12T01:43:57Z: the separate pip check reported no broken requirements, and its pytest run passed all 9 tests in 9.92 seconds.

## Source-backed case diagnosis

Recorded 2026-12-12T01:47:01Z. Reproduced the failure in 110.47 seconds. The model returned a valid E1 evidence ID at the top level, omitting the required activities array. Added single-case selection and synthetic failure output to the harness. Clarified the fixture prompt to require one object inside activities. Existing checks and time budget are unchanged. A targeted rerun was started.

Recorded 2026-12-12T01:48:01Z: the clarified sourced_draft case passed in 66.34 seconds. This was an isolated rerun. The ten-day multi-variant workload remains unqualified.

## Ten-day timeout investigation

Recorded 2026-12-12T01:51:53Z. Reference endpoint reported Ollama 0.40.22 and Qwen3 4B with 4096 loaded context and 3180247121 bytes reported as size_vram (resident model report, not peak process memory).

| Request | Actual result |
| --- | --- |
| Original request | Timed out at 120.01 seconds in first run. |
| Reasoning disabled, generic JSON | 28.60 seconds; day 7 emitted as a string, failed validation. |
| Reasoning disabled, explicit schema | 25.37 seconds; three ten-day arrays returned but at least one was out of order, failed validation. |
| Same schema with explicit numeric ordering | Passed at 25.13 seconds; H1/H2/H3 each contained days 1–10 and the correct evidence IDs. |
| Reproduction using the checked-in harness | Passed at 23.95 seconds. |

Updated only the synthetic ten-day request construction in the harness. Kept the same cases, validator, ceilings and approved requirements. This was a warmed targeted case; no integrated or cold-run claim, and no peak-memory measurement. Ollama option documentation: https://docs.ollama.com/api/openai-compatibility.

## Browser sample flow checkpoint

Recorded 2026-12-12T02:01:49Z. New Python source syntax validated. A direct Python 3.12 smoke test passed for sample proposal, acceptance, command replay and SQLite persistence. Initial local Chrome navigation returned connection refused. A separate FastAPI import diagnostic timed out while reading package bytecode; server startup and pytest were still pending. Browser interaction remains unverified at this observation.

Recorded 2026-12-12T02:09:13Z: user completed the sample preview and acceptance in the browser on port 8001. A read-only SQLite query independently confirmed one accepted plan. The new automated API test still had no result at this observation.

Recorded 2026-12-12T02:12:10Z: isolated Step 5 API test passed (369.95s), and the full suite passed 10 tests (542.53s). Both report the Starlette TestClient httpx deprecation warning. Step 5 is complete.

Recorded 2026-12-12T02:32:14Z: 8004 served the corrected module and created the sample session. The live preview probe timed out while waiting for response headers; subsequent user preview requests showed 503. Ollama version endpoint responded and reported no loaded models. A separate eight-second import diagnostic timed out in file reads under .venv while importing OpenAI. This supports a slow dependency import before inference as the current blocker; no browser Qwen success inferred.

Recorded 2026-12-12T02:34:38Z: direct loopback transport in the sample path passed a live Python smoke check. Qwen chose Sample gallery visit, the coordinator validated it, and acceptance persisted the same choice in temporary SQLite. The replacement web server on port 8005 had not started listening. Browser verification remains open.

Recorded 2026-12-12T02:47:08Z: end-to-end local HTTP probe on the direct transport returned session 200, Qwen preview 201 (Sample gallery visit, 20.68 s) and acceptance 200 with the matching plan. The homepage separately returned 200 headers but failed to send its declared body. Changed the sample app to load its three browser resources once and return complete in-memory HTTP responses; launched the updated app on 8004. Human/browser verification remains pending.

Recorded 2026-12-12T02:50:32Z: port 8004 remained unavailable; 8005 returned the full homepage (HTTP 200, 1844 bytes). The focused adapter suite passed two tests and the combined adapter/route suite passed four tests, with the existing TestClient deprecation warning.

Recorded 2026-12-12T02:56:51Z: user confirmed Qwen preview and browser save via the temporary 8006 frontend forwarding to 8005. Read-only SQLite check: 2 accepted Qwen sample plans. This verifies the model-backed sample walkthrough; real travel sources are still pending.

### Tavily keyless verification

- Recorded at 2026-12-12 16:25:27 EST.
- Tavily's keyless search returned a real Louvre result. A separate coordinator run used real Tavily search, local Qwen and temporary SQLite, then verified that the saved plan matched the preview. The selected source was https://museumpass.paris/best-activities-in-paris.
- This verifies a preview and save with one sourced activity at the coordinator level. Browser verification and the remaining live planning scope are pending.

- Recorded at 2026-12-12 16:43:21 EST. The user's 4:43 PM screenshot confirms “Live preview saved” in the browser on port 8004, with a Museum Pass Paris result, a visible source link, and unverified cost. This confirms the partial browser preview and save. The result was a general travel guide, so specific venue, hours, and price validation remain open.

### Named venue preview implementation

Step 6 uses one bounded model call to extract named venues and match each to a supplied search result. The server checks that each name appears verbatim in its cited result, rejects repeated venue names, and schedules at most one suggestion per trip day. Search snippets establish a name citation only. Opening hours and prices remain unverified until their dedicated validation is implemented. These choices refine the existing partial preview without changing approved requirements or stories.

- Recorded at 2026-12-12 16:47:00 EST. Direct fixture integration check passed for two venues on separate days, the two distinct source URLs, unverified hours and costs, and saving the same preview to SQLite. Updated real-provider browser verification is pending.

For mixed-quality model responses, retain distinct suggestions whose names are supported by their cited source. Label the result partial and fail when no supported suggestion remains. This keeps the approved requirements and stories intact.

- Recorded at 2026-12-12 16:58:01 EST. Mixed-quality fixture passed: two source-supported venues survived an unsupported suggestion and saved with both citations. Live browser retry is pending.

- Recorded at 2026-12-12 17:09:58 EST. The user's 5:09 PM screenshot shows “Live preview saved” with four named Paris venues over December 13–16, a source link per venue, and unverified cost and hours on every entry. This verifies the updated partial multi-day flow in the browser. The evidence does not establish that the venues are open or available at the suggested times.

### Venue hours and admission evidence

Use the existing bounded discovery and model call to surface short, exact source excerpts about opening hours and admission prices. Check each excerpt against the same cited snippet as the venue. Present these excerpts as published information. Date-specific opening and price applicability require further validation before adjusting the schedule or budget. This checkpoint implements part of the approved source-evidence rules without changing requirements or stories.

- Recorded at 2026-12-12 17:13:32 EST. Fixture integration passed for displaying matching hours and admission excerpts, omitting an unsupported price, and persisting the same preview in SQLite. Live provider and browser verification remain pending.

- Recorded at 2026-12-12 17:25:08 EST. The 5:24 PM screenshot confirms a live browser save with cited hours and admission excerpts. Two suggestions used street addresses as venue names. The December 13 visit was suggested at 10:00 despite the quoted Sunday opening at 11:00. The December 15 visit was suggested on a Tuesday despite the quoted Tuesday closure. Venue identity and schedule validation remain open.

### Venue identity and opening-hour conflicts

Step 6 filters common address-only suggestions and uses recognizable weekday hours and closures in cited excerpts to choose a one-hour preview slot. Date-specific exceptions and unrecognized hours still need verification. This implements part of the approved scheduling rules with no change to requirements or stories.

- Recorded at 2026-12-12 17:27:10 EST. Focused scheduling checks passed for Sunday 11:00 opening, Tuesday closure, daily opening, and a window too short for the suggested visit.

- Recorded at 2026-12-12 17:28:16 EST. Bundled preview fixes guard against late responses after form edits, show coverage for partial itineraries, and explain network and non-JSON failures. JavaScript syntax and diff whitespace checks passed. Browser checks remain pending. No requirements or user stories changed.

- Recorded at 2026-12-12 17:36:10 EST. The 5:35 PM browser screenshot shows five named Paris venues on separate days with source links, including Galeries Lafayette scheduled at the quoted Sunday opening time of 11:00. The screenshot does not show save confirmation, trip date range, or a Tuesday closure case.

- Recorded at 2026-12-12 17:37:39 EST. User confirmed the 5:35 PM preview saved. AM/PM formatter passed four cases. Updated browser display verification remains pending.

- Recorded at 2026-12-12 17:47:22 EST. The 5:47 PM screenshot confirms “Live preview saved” with AM/PM destination-local visit times and the original published hours. Displayed “From €13” and “From €16” are starting prices, and the preview still marks costs unverified.

### Admission cost and currency

Use explicitly priced standard admission per person or per party from the cited excerpt. Adult-only offers, starting prices and ranges stay visible without entering the budget. Use one dated ECB snapshot per preview for foreign currency, preserving the quoted price and reporting unknown conversions. This implements the approved budget rules for the partial venue preview without changing requirements or stories.

- Recorded at 2026-12-12 17:50:31 EST. Fixture integration passed for party-level EUR conversion, stale-rate rejection, unverified starting price, over-budget rejection and matching SQLite save. Live ECB and browser tests remain pending.

### Scoped budget revision

The first revision changes only the USD per-person activity cap on an accepted live plan. Record its request ID before validating the proposed amount. Keep the preview in memory, show whether known costs meet or exceed the cap and whether any are unknown, and only write the revised budget on explicit versioned confirmation. Keep existing venues, dates, source excerpts and discovery attempts. This is an implementation slice of the approved revision rules without a requirements or story change.

- Recorded at 2026-12-12 17:54:56 EST. A temporary SQLite check passed for budget preview without mutation, over-cap warning with an unknown admission cost, exact replay, conflicting replay rejection, and explicit versioned confirmation preserving venues. Browser testing remains pending.

- Recorded at 2026-12-12 18:02:35 EST. The 6:02 PM screenshot confirms the live save, five-of-six-day coverage, and unverified costs for displayed starting prices and ticket options. No converted subtotal or budget revision confirmation was visible.

- Recorded at 2026-12-12 18:03:53 EST. The 6:03 PM screenshot confirms the activity-budget revision saved at $100.00 per person in the browser. It shows no converted subtotal.

- Recorded at 2026-12-12 18:05:51 EST. Live browser retry with a synthetic Paris museum search returned a Louvre suggestion with unverified cost and no qualifying admission excerpt. A separate four-day route probe returned four venues with no admission excerpts, rate date, or subtotal. A direct ECB XML connectivity probe from the command environment timed out. The planner did not get far enough to attempt ECB conversion in either live itinerary. Existing fixture conversion remains verified.

- 2026-12-12T23:08:34.549547+00:00 Live ECB conversion passed with a controlled €15 standard admission per person for two travelers. The planner fetched the December 11, 2026 rate of 1.0820 USD/EUR, produced $32.46 and saved the matching preview in temporary SQLite. An independent ECB XML download confirmed the calculation. Search and model inputs were simulated. Browser display remains unverified.

### Live preview progress

Stream request-scoped newline-delimited JSON for the local preview. Check cancellation before new provider work, keep spent reservations and store an interruption marker with the last completed evidence. Existing synchronous clients keep their route. Requirements and stories reviewed with no scope change.

- 2026-12-12T23:10:27Z. Python parsing and isolated acknowledgement, phase and result sequence passed with a stub planner. Browser delivery and disconnect recovery remain unverified.

### Consolidated Step 6 implementation
Use server-held evidence for dated closures and baseline matching. Offer up to three cited lodging choices sharing the activity schedule, with unverified rates and availability. Reserve discovery before each query. Scope moves to existing activities within trip dates, recheck schedule and confirm against saved version. Keep the last saved view recoverable during an interrupted replacement. No requirements or story changes.

Retry transient model/search errors once within the operation deadline. Charge discovery retries to the same trip and skip optional stays when depleted.

Module 10 focused checks passed using Python 3.12 with temporary SQLite, fixture model and search. Exercised a ten-day window with one activity, three hotel options, confirmation, dated closure, move and existing admission fixture. A retry edit introduced an indentation error at coordinator.py line 187. Corrected it and reran both checks successfully. Simulated phase cancellation preserved interrupted status and allowed a fresh operation. Deadline and quota rejection passed. Node syntax and simulated DOM checks passed for 1:30 PM display, move confirmation and saved-view restoration. Restoration lasts within the same page. This is not a real ten-day model benchmark or browser disconnect test.

Live Paris API test on port 8010 streamed five activity rows over ten requested days, no qualifying hotel, saved v1 and confirmed a move to January 20 as v2. Centre Pompidou and Pompidou duplicated one venue. Normalize common leading venue types for duplicate checks and preserve original displayed titles. No requirements/story change.

After duplicate correction, four distinct keys from five recorded titles. Direct fixtures passed again. Verified HTTP module 10 and byte-identical client script on 8011. Pytest processes had no reported results at checkpoint. Live browser and qualifying live lodging variants remain open.

Browser evidence at 6:44 PM shows saved plan, saved $100 budget and rejected overlapping date move. Successful browser move pending.

### Step 7 independent calculations
Browser date move reported successful. Step 6 remains open for interruption, variants, evidence and revision coverage. Begin offline great-circle filtering on already scoped public places in fit order. Keep unknown coordinates separate and never transmit the traveler position. Compute evaluation ratios from caller-supplied final records only, excluding missing ratings and reporting unavailable denominators. No new external calls or changes to requirements or stories.

### Step 7 batch
Use an owner/version-checked saved projection for both export formats. Keep private text out of exports. Persist opaque event IDs at acceptance and increment event sequence on confirmed moves. Legacy activities derive a stable fallback from the trip and source identity. Test explicit synthetic records in temporary databases, never mutate the current demo. Use destination start dates for completed history. Requirement and story scope unchanged.

Open-Meteo forecast documentation https://open-meteo.com/en/docs describes up to 16 days. Check actual returned local dates independently of the approved 30-minute cache and two-hour observation limits. Use injected public-destination responses for offline testing. Keep private feedback out of final evaluation projections.

Keep rating, favorite and post-trip feedback in a separate owner-scoped history record. Validate the accepted version before editing, and never infer a lock or replacement from a rating. No story or requirement change.

Python 3.12 unittest test_geography test_exports_evaluation passed 12 tests in 0.057s. Includes 169 coordinate pairs, simulated radius boundary, sample forecast and freshness, temporary SQLite save/move/export sequence, owner isolation, private report edits, and evaluation denominators. No live service or calendar client exercised.

Full explicit pytest run on Python 3.12 with Hypothesis and plugin autoload disabled: 32 passed, 1 Starlette TestClient httpx deprecation warning in 1383.92s. Slow dependency imports observed. No live provider, UI or formal Build and Test approval implied.

### Saved-trip browser integration
Use the owner-scoped saved-plan version for export and private reports. Store session token digests so saved trips created with the updated server can be reopened after a restart. Use attachment responses for downloads and a script-free preview. External geography calls are explicit and use public venue names from saved evidence. These decisions implement existing requirements and stories.

Evaluation publication uses the approved detached queue and atomic JSONL replacement. The publisher consumes only anonymous rows. Finalization stores a one-time trip flag separately and compares saved version, private report and revision count against the reviewed snapshot.

Step 7 integration uses Nominatim’s explicit-query, identifying user agent and one-request-per-second rules, and uses OpenStreetMap attribution in Leaflet. Forecasts request only public venue coordinates with the saved destination time zone. Coverage is based on returned local dates. Browser nearby filtering keeps traveler coordinates in the page. Provider and target calendar-client runs require separate evidence. The anonymous CLI takes reviewed observed link results on standard input and publishes locally; the approved team evaluation still needs actual case and availability evidence.

Session storage begins with this build. The older server's in-memory session mapping is unavailable after shutdown. Its existing rows remain in SQLite, while the new session can reopen trips it saves after a restart.

### Step 7 local verification
`PYTHONPATH=src:tests/integration .venv/bin/python -m unittest test_geography test_exports_evaluation` passed 14 cases after the integration changes. Python compilation and Node syntax checks passed. The earlier 32-pass baseline predates these changes. The evaluator accepts real link outcomes from a reviewed test snapshot and supports retrying staged anonymous publication. Automated link checking, the formal ten-case evaluation, detached-data cleanup, live map and weather checks, and manual calendar import still need coverage.

The final focused unittest batch passed 15 cases, including persisted session and report isolation and scoped anonymous cleanup. The combined pytest API and Step 7 batch passed 24 cases with one Starlette TestClient dependency warning. It covered actual FastAPI routes with isolated SQLite and simulated providers. Prior audit whitespace was preserved.

Browser module 11 on isolated port 8012 loaded successfully after initial navigation and first-preview delays. A fictional Paris plan was accepted and reopened. The HTML preview and HTML/ICS download links appeared. A five-star rating and favorite persisted after reloading saved trips. API tests checked the download contents. Actual external maps, weather and calendar import remain open.

### Step 7 live verification and evaluation readiness

The app's live Nominatim lookup resolved Musée du Louvre in Paris after applying a unique exact-name preference within the destination. Open-Meteo returned destination-local forecasts for 2026-12-13 and 2026-12-14 with daily highs of 12.1 and 11.6 °C and a current observation at 02:00 local on the first date. A separate live OpenStreetMap tile request returned a PNG. Full browser map rendering in a saved itinerary still needs a live check.

Apple Calendar parsed the generated synthetic ICS and recognized a new event at its import destination chooser. The available calendar creation option was account-backed. The import was canceled before any event was added.

The automated evaluator uses bounded HTTPS HEAD checks with public-address validation, DNS pinning, duplicate suppression, one revalidated redirect at most, and a forty-request limit. Ordinary live HTTPS requests returned 200 for the Louvre, Example Domain and OpenStreetMap. The guarded checker returned unavailable for the two attempted origins in this environment. Keep those results separate from successful live verification of the checker itself. Eighteen focused tests passed, including redirect validation, deduplication, quota enforcement and exact-name tie handling.

Formal evaluation readiness was reviewed against F01–F10. The current trip-request surface and coordinator omit or fix multiple required inputs, including currency and attraction mode. See [team evaluation run sheet](team-evaluation-run-sheet.md). No formal cases, ratings or KPI outcomes were recorded.
