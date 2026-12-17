# Consolidated Application Design — December Revision

Status: DA1=A explicitly approved this five-document design, disclosed upstream updates and ten revised synthetic inputs at 2026-12-10T18:41:59Z. Original November versions/approvals are preserved in audit.md. No Construction, implemented capability, passing test, verified provider account or achieved KPI is claimed.

## 1. Authority and decisions

The design implements the approved December requirements (29 FRs/six NFRs) and SA1 stories (41 stories/176 scenarios), using WA1's workflow and the actual [ADR answers](../plans/application-design-plan.md). [Answer analysis](../plans/inception-revision-application-design-answer-review.md) records completeness and scope; no additional question answer is invented.

| Decision | Actual choice | Scope and remaining verification |
| --- | --- | --- |
| ADR1 | Separate added responsibilities | Fourteen logical components within one local application; unit/module mapping remains the later Units review |
| ADR2 | SQLite with storage interfaces | Local durable repositories; exact schema/transactions/protection and tests are later |
| ADR3 | Gmail SMTP/TLS, access planned | Narrow encrypted-mail transport exception; account permission/configuration/delivery unverified |
| ADR4 | Leaflet + OSM tiles + Nominatim | Deliberately selected after policy explanation; whole-app pacing/caching/privacy/attribution and switchable provider required |
| ADR5 | Open-Meteo | Noncommercial use, attribution and actual date/availability limits |
| ADR6 | Read-only browser HTML file | Sanitized static snapshot, source/cost labels, website-compatible visual styling; no hosted editing |
| ADR7 | Approve plan/shared approach and .ics default | Authorizes this generated package for review; does not approve it in advance |

Retain original AD1 Python-guided orchestration and AD2 bounded open requests, the planned Qwen/Ollama/OpenAI client stack, Tavily, ECB policy and NYC/London/Paris 4/3/3 evaluation destinations. December accounts, 1–10 days/groups, three category budgets, modes, voice, variants, maps/weather/history and stars supersede incompatible five-day/one-person/thumbs/session-only defaults. The original answers/history remain unchanged.

## 2. Components and principal interfaces

| Component | Purpose and principal interfaces |
| --- | --- |
| C01 — Browser UI and HTTP boundary | handle_command; render_trip; capture_voice; speak_reply; present_download |
| C02 — Preference interpretation rules | validate_profile; merge_preference_proposal; validate_trip; build_confirmation |
| C03 — Trip application services | converse; confirm_preferences; generate_variants; select_variant; preview_revision; accept_revision; prepare_export |
| C04 — Model adapter | interpret_message; propose_queries; assess_candidates; draft_plan |
| C05 — Discovery and source verification | fetch_baseline; discover; verify_known_sources; check_links |
| C06 — Currency and price arithmetic | acquire_ecb_snapshot; validate_snapshot; compare_currency; normalize_quote; summarize_costs |
| C07 — Domain validation | validate_sources; compare_baseline; validate_candidates; validate_schedule; validate_plan; validate_change |
| C08 — Temporary session context | create_session; require_session; update_workspace; close_session_or_owner |
| C09 — Anonymous team evaluation | evaluate_final; calculate_metrics; write_record; clear_evaluation_store |
| C10 — Identity and verification | register; send_or_resend_code; verify_email; authenticate; sign_out; delete_account |
| C11 — Profile and history | get_or_save_profile; relevant_context; set_favorite_or_feedback; list_history_or_recap |
| C12 — Location and weather | resolve_public_places; weather; nearby_cached; map_view |
| C13 — Read-only exports | render_html; render_calendar |
| C14 — Durable storage and repositories | load_trip; reserve_attempt; record_evidence_or_attempt; commit_trip_change; scoped repositories and cleanup |

These are internal boundaries, not separate servers or invented teammate assignments. C03 holds focused use-case services, adapters return proposals/results, C07/C02 and C06 arithmetic remain pure, and C14 hides SQLite/file details. [components.md](components.md) contains the full responsibility catalog; [component-methods.md](component-methods.md) defines signatures and types.

The internal dependency graph is acyclic: UI calls trip/identity/profile entry points; C03 coordinates subordinate services; model/search/currency/session/repository leaves never call back into orchestration. C07 may use C06 pure functions only. C09's C14 access is restricted to anonymous evaluation storage, C12's to the public place cache. Full matrix/validated diagrams and text alternatives are in [component-dependency.md](component-dependency.md).

## 3. Service flows

| Service | Flow | Required outcome |
| --- | --- | --- |
| S01 | Register, verify and authenticate | Real Gmail verification, verified-owner access and temporary session lifecycle |
| S02 | Maintain reusable profile | Required/optional fields; private saved context and current/future edit scope |
| S03 | Adaptive text/voice interview | Multi-fact extraction, focused clarification, conditional voice and confirmed summary |
| S04 | Discover/verify/assess/draft | Shared Tavily quota, cached baseline, evidence/score/rate validation and hotel variants |
| S05 | Select one plan | Validate current variant and save one accepted version with correct costs |
| S06 | Ratings/protection/checklist | Separate stars, favorites, explicit locks, completion and traveler-reported bookings |
| S07 | Confirmed revisions | Targeted previews, protected/unaffected state and current-version commit |
| S08 | New trip | Explicit new context/allowance while retaining old saved history |
| S09 | Maps/weather/nearby | Selected providers, honest unavailable states and cached movement without discovery |
| S10 | HTML/calendar export | Sanitized styled read-only snapshot and .ics file import with copy limits |
| S11 | History/feedback/recap | Owner-scoped retained context, honest periods and no automatic training |
| S12 | Team evaluation | Final-once anonymous projection, actual ratings/link checks and correct denominators |
| S13 | Deletion/cleanup | Owner authorization, access revocation and real post-demo deletion checks |
| S14 | Recovery/concurrency/failures | Reauthorization, retained quota/evidence, idempotent commands and bounded retries |

[services.md](services.md) gives each flow's order, participating components and failure/confirmation boundaries. One accepted itinerary exists per trip; hotel variants are alternatives and share search/baseline/rate state. The model interprets and proposes; Python chooses permitted steps, enforces limits and commits only validated confirmed content.

## 4. Canonical data and command contracts

Authenticated context is established by C10, not a submitted owner ID. Commands carry a random valid session reference and, for trip mutations, request_id and expected_version. Same-ID/different-payload or stale updates are conflicts. Typed /api/v1/ boundaries retain 422 for invalid shapes/values; proposed auth/not-found/conflict/throttle/unavailable status mappings are in the methods document for this review.

Key aggregates are Profile/PreferenceDraft/ConfirmedPreferences, TripContext, EvidenceRecord/BaselineSnapshot, RateSnapshot/MoneyQuote/CostSummary, Candidate/PlanVariant/ItinerarySnapshot, RevisionPreview, ValidationContext, GeoPoint/WeatherView, ExportView/CalendarView and AnonymousEvaluationRecord. They explicitly distinguish user statements, inferences, sourced facts and estimates. All source references resolve through server-owned records.

| State | Contents and lifetime | Recovery/deletion rule |
| --- | --- | --- |
| Temporary owner session | Bounded working conversation, pending proposals, working evidence and transient location; two idle hours excluding active operations | Clears on restart/expiry/sign-out; raw full chat/audio/location history is never made durable |
| Durable owner data in SQLite | Selected profile/preferences, accepted trips, selected citations, favorites, stars, private feedback and history | Owner-only access after reauthorization; delete on account deletion and wipe demo data afterward |
| Durable trip control state | Successful baseline and pinned rates, consumed attempt ledger, version/protection state and receipts needed for safe recovery | Never reset by reload/retry/restart, ordinary revisions or unselected variants |
| Pending identity material | Protected verification/account state under the later expiry/attempt design | Never sent to prompts/search/logs; invalid/expired verification cannot grant access |
| Public geocode cache | Only public destination/venue lookup keys, coordinates, provider provenance and cache metadata | Separate from private source mappings; no identifiers/live-position history; policy/freshness and post-demo cleanup apply |
| Anonymous evaluation | Separate ratings.jsonl allowlist, no persistent profile/anonymous-ID crosswalk | Explicit team evaluation only; ignored/uncommitted and deleted after demo |
| Downloaded export | Safe frozen selected version | App-owned data/access can be removed; already sent/downloaded copies cannot be remotely revoked |

Save sufficient trip controls as soon as attempts/baseline matter, even before a final itinerary is accepted. Detailed unselected-variant retention and incomplete-operation recovery are DEF-04; neither may lose consumed quota or turn a browser copy into evidence authority.

Reserve an outbound discovery attempt durably before network use. Persist the actual outcome/evidence separately from final acceptance; failure/cancellation cannot refund calls. Recheck owner existence, expected version, protections and validation at commit so account deletion or a newer revision prevents a late overwrite. Exact SQLite transactions, credentials, schemas and concurrency mechanics remain Construction design work.

## 5. Provider decisions and constraints

These sources were consulted during the December 9 design review. Documentation establishes an available interface/policy, not our account access, actual integration, speed or recommendation quality.

| Route | Planned design and concrete boundary | Primary reference |
| --- | --- | --- |
| SQLite | Local file behind repositories; no separate database server. Coordinate writes and keep private DB/journal files outside Git before creation. | [Appropriate uses](https://www.sqlite.org/whentouse.html) |
| Gmail | Authenticated SMTP with required TLS; no plaintext fallback. Sender access is explicitly planned. Verify the account's permitted authentication route before integration; no ordinary login password is assumed sufficient. | [Google authentication guidance](https://support.google.com/mail/answer/185833?hl=en), [Python SMTP support](https://docs.python.org/3.12/library/smtplib.html) |
| Leaflet / OSM tiles | Browser map, visible attribution, normal browser headers/referrer and HTTP caching; no bulk/offline prefetch or guarantee of availability. Keep readable plan fallback. | [Leaflet](https://leafletjs.com/examples/quick-start/), [tile policy](https://operations.osmfoundation.org/policies/tiles/) |
| Nominatim | User-triggered known public-place queries only, identifying headers, attribution, cache and endpoint configurable without code changes. At most one request/second across the application; no autocomplete/systematic POI sweeps or personal/live-position submissions. | [Nominatim policy](https://operations.osmfoundation.org/policies/nominatim/) |
| Open-Meteo | Noncommercial forecast/current weather with attribution and source/time/date coverage. Finite provider/request/cache limits; unavailable outside coverage or on failure. | [Forecast API](https://open-meteo.com/en/docs), [terms](https://open-meteo.com/en/terms) |
| Calendar | .ics using iCalendar; downloaded file only, no account access/sync. Proper zone/client/duplicate behavior still needs design and real checks. | [RFC 5545](https://www.rfc-editor.org/info/rfc5545/) |

The team deliberately chose the Nominatim route after its restrictions were explained; this is a project-specific use, not a generic geocoding service. Coordinate Nominatim-dependent live team tests through one active instance at a time unless a reviewed mechanism enforces the aggregate limit across laptops. Local per-process throttles alone cannot guarantee a whole-app limit across independent instances. Use cached/mock data for routine tests; if simultaneous live use becomes necessary, review the access/coordination choice first.

Selected routes remain behind adapters. Do not silently switch to Mapbox/Resend/OpenWeather, buy access or claim successful verification if a provider is unavailable. Public source lookup is separate from traveler geolocation: nearby filtering can use temporary location inside the app, while Nominatim receives only known public place/address data. Public location queries and source-fetch validation cannot become free extra discovery.

All external app-initiated HTTP requests use HTTPS under NFR-02; authenticated SMTP over TLS is the selected mail exception. Public source links may retain HTTP URLs under the original link rule, but app fetching must follow the secure validated retrieval policy; without a legitimately verified secure target, mark verification unavailable rather than silently assuming a secure equivalent or relaxing transport. External HTTP API calls never downgrade.

The updated input documents disclose these selections; versions, credentials, provider quotas/licenses and actual runtime behavior remain DEF-07/08/09/10/15. Browser speech support remains conditional with external-processing notice and full typing fallback; no new hosted speech vendor is selected.

## 6. Business rules carried into the design

### Interview, scope and scheduling

Accept one destination, positive party size and one-to-ten inclusive days. New live starts are today or later in destination-local time; saved ongoing/history trips remain usable. Supplied arrival/departure, bookings, pace/free time, interests, mode, radius and lodging wishes remain visible; unknowns are not invented.

Use one adaptive conversation over saved relevant context, extracting multiple facts and distinguishing strict/flexible/current/lasting/inferred preferences. Three optional clarification turns after required facts are valid remains the limit. Required corrections/conflicts must still be resolved. Confirm the readable summary before generation.

Target two-to-four distinct activities per day, with honest fewer/zero counts and broader-interest suggestions. Dining/lodging have distinct types and are excluded from activity counts. Scheduled meals obey the same time checks. Use destination-local 9 AM–10 PM, no overlap, 30-minute buffers, known opening hours or unverified labels, and sourced or positive labeled estimated duration. Preserve fixed bookings and seek confirmed conflict resolution. Overnight lodging remains separate; map distance never guarantees transport feasibility.

### Evidence, baseline and scoring

Baseline query: top things to do in the confirmed destination, up to ten evidenced results, once per trip at initial generation and outside discovery allowance. Reuse it across variants/revisions; a failed/empty usable baseline cannot certify everything as local. Bounded explicit retry does not become an automatic loop.

Keep original normalization principles: Unicode normalization/case folding and whitespace normalization for names; normalized host, no fragment/known tracking parameters and meaningful path/query identity for URLs; aliases must be source-evidenced. A shared listing URL alone does not prove two differently named venues are one attraction. Ambiguous identity cannot justify a nonbaseline/local classification by guesswork. Exact false-match/alias handling remains DEF-04 Functional Design.

Hidden gems: at most one baseline activity; other admitted activities must be absent from baseline and have cited independence, time-limited-event or local-source evidence. Mixed/Iconic permit multiple suitable baseline activities without an invented numeric mixture. Source ownership, essential strict constraints and event-date evidence override ranking.

C04 proposes assessments using interest, local authenticity, budget, geography, source reliability, review quality and uniqueness. Keep the 0–100 score heuristic and explain missing evidence. Detailed weights/freshness and permissible missing-data behavior are DEF-11, not silently equal-weighted. Verify consequential claims against appropriate sources; distinguish event occurrence, opening hours, publication dates, review quality and ticket availability. Original-language evidence remains linked with English explanations; essential unresolved meaning prevents admission.

### Category/party prices and ECB

Activity tickets/fees, lodging and food each have a per-person whole-trip budget and derived party budget. Flights/local transport remain excluded. Keep categories separate. Original quote currency and per-person/party/room/night basis must be explicit; unclear basis/cost is unverified and excluded, not zero. Traveler-entered booked costs are labeled. Variants do not combine mutually exclusive lodging costs; price normalization/occupancy is DEF-03/12.

Keep original ECB selection and same-date positive finite rates, maximum seven days old using the current UTC calendar date, and no future/undated value. Retain this original deterministic date basis; verify date-boundary behavior later. Convert EUR-based rates to USD per original-currency unit, retain original values/source/date/estimate and use USD identity without retrieval. Pin a valid snapshot across variants/revisions. Use decimal unrounded comparisons/sums and half-up cents display afterward. Missing budget conversion pauses with accepted state preserved; unsupported prices remain unverified. Required snapshot changes must follow reviewed confirmation/invalidation rather than silently repricing fixed content.

### Changes and exports

Only confirmed requested differences change accepted content. Preserve unaffected preferences/items and completed/booked/explicitly locked items unless unlocked. Rating/favorite/weather/movement/profile edits do not auto-accept changes. An unavailable replacement keeps the old item with explanation. Replays/stale versions cannot create another allowance or overwrite later acceptance.

HTML exports are static sanitized snapshots of one accepted version, styled consistently with the app where permitted. Embed appropriate trusted styles/assets rather than account state or executable scripts; preserve source/cost/uncertainty labels and readable locations. No live map tiles are bundled for offline use. Exact visual design and asset licensing remain later review/checks, not new selected artwork.

Calendar downloads are .ics snapshots with useful details and time-zone context, with a new file after accepted changes. Explain that previous imports do not synchronize and copies already distributed cannot be erased from recipients. Event IDs, formatting/zone rules and duplicate-import behavior are DEF-13.

## 7. Bounds and unresolved design dependencies

| Operation | Current approved bound / guard |
| --- | --- |
| Discovery | min(2 × trip days, 10) attempts for one trip; up to five results; variants/retries/languages/nearby/revisions share it |
| Baseline | Separate up-to-ten-result system search; cache/reuse; failed/empty stops dependent generation |
| Optional interview clarification | At most three additional optional turns after required fields are valid |
| Model | 120 seconds per call; at most twelve calls including retries per generation/update; retained 8,192 output-token and 64 KiB structured-response ceilings |
| Search/rate calls | 30 seconds per call, within remaining overall deadline |
| Generation/update | 300 seconds for whole operation, including all variants; one ordinary model/search retry only inside remaining bounds |
| Session | Two inactive hours excluding active operations; restart clears temporary state |
| Historical general input guardrails | Destination 1–120 characters, aggregate interests text up to 1,000, chat message up to 2,000 and request body up to 64 KiB; exact new-field/schema reconciliation in DEF-04 |
| Money | Finite nonnegative decimal inputs, retained maximum 1,000,000,000 and six fractional digits; detailed party/room/night aggregate validation in DEF-03/12 |
| Result capacity | At most four activity slots per day, forty for ten days; honest fewer/zero results; other recommendation types separately bounded before code |
| Nominatim | Absolute maximum one request/second across the app plus moderate use; cache and coordinate team runs |
| New provider/verification/speech work | Additional finite per-operation/size/cache/rate limits must be reviewed before dependent code, within existing overall limits where applicable |

These are constraints, not measurements. The expanded workload may need reviewed scope/limit changes after feasibility work; no such change is made now. Historical model/input guardrails do not justify dropping features or silently enlarging limits. The new auth/profile/source/exports schemas and body-size needs must be reconciled before coding.

| Deferral | Design contribution in this package | Remaining gate and evidence |
| --- | --- | --- |
| DEF-01 | Ten revised synthetic inputs and coverage below | Approved through DA1; actual evaluation during Construction |
| DEF-02 | Retained ECB adapter/snapshot/error contracts | Actual download/parser and unavailable/freshness checks in Construction |
| DEF-03 | Typed price basis/category/party boundaries and retained currency invariants | Functional Design: exact occupancy/night/party math and snapshot-change cases |
| DEF-04 | Fourteen components, typed ownership, temporary/durable state, receipts/proposals/version boundaries and normalization basis | Functional/NFR Design: exact schemas, input bounds, invalidation and transaction/recovery algorithms |
| DEF-05 | Pure-function/serialization seams retained | NFR Requirements selects framework; Code Generation configures meaningful PBT |
| DEF-06 | Planned model/fallback and bounded adapter unchanged | Actual quality/tool-format/memory/latency and hardware verification |
| DEF-07 | Actual selected provider dependencies and known terms documented | Account/quota/cost/license/version access checks before dependent integration |
| DEF-08 | SQLite, planned Gmail/TLS, identity/repository/deletion boundaries and static share-copy limits | NFR Design: auth library/browser credentials, code TTL/attempt/resend limits, storage protection and real delivery/deletion checks |
| DEF-09 | English turn-taking, visible transcript, notice/microphone and typing boundary | Functional/NFR: exact limits/lifecycle and supported configurations; controlled browser tests |
| DEF-10 | Selected map/geocoding/weather routes and separate non-discovery permits | Functional/NFR: radius/coordinate/freshness/request/cache limits and cross-laptop pacing; live access/coverage checks |
| DEF-11 | Discovery/claim-verification/scoring separation, retained seven factors and URL/evidence boundaries | Functional Design: weights, unknown evidence/freshness rules, fetch/redirect/byte/link-check limits |
| DEF-12 | Hotel variants, one accepted plan, typed units, protected confirmed differences and booking labels | Functional Design: detailed room/night/meal totals, arrival/fixed conflicts and accepted-change validation |
| DEF-13 | HTML/.ics formats, sanitized snapshots, correctable history and copy limits | Functional/NFR: asset policy, time-zone/calendar IDs/import duplicates, recap windows and tested clients |
| DEF-14 | Exact record-field boundary/denominators retained; C09 isolated from private storage; failed requests remain represented | Functional Design: revision event definition and crash-safe final-once publication without an identity crosswalk |
| DEF-15 | Old whole-operation/model bounds retained and new workload dependency flagged | NFR Design and actual Construction benchmarks; review material changes before dependent code |

No row implies successful code/provider tests or completion of its remaining stage. Generated high-level design and fixtures are reviewable here; detailed Construction decisions stay at their named gates.

## 8. Ten revised synthetic evaluation inputs

These are synthetic test inputs approved through DA1, not fabricated traveler histories, available venues, actual bookings or successful recommendations. They replace the old five-day/activity-only fixtures while retaining the approved three-city 4/3/3 distribution.

For each round, R is its starting date in that row's destination time zone. Start = R + offset; end = start + days minus one. Keep resolved inputs fixed during the round. Budget entries below are **per person, whole trip**, ordered activity / lodging / food in the selected currency; derive party totals. Do not force spending, suitable venues, counts or favorable ratings.

| Fixture | Destination / persona | Offset / days / party | Mode | Currency and category budgets | Lodging input |
| --- | --- | --- | --- | --- | --- |
| F01 | New York City / Recent Graduate | +7 / 1 / 1 | Hidden gems | USD 40 / 200 / 40 | Booked anchor in Midtown; price/basis unspecified and unverified |
| F02 | New York City / Abroad Student | +14 / 2 / 2 | Mixed | USD 120 / 350 / 120 | Unknown; compare up to three evidenced hotel variants |
| F03 | New York City / Cultural Explorer | +21 / 3 / 4 | Iconic | EUR 180 / 400 / 180 | Booked anchor in Lower Manhattan; clarify entered room/night basis before normalizing |
| F04 | New York City / Cultural Explorer | +28 / 10 / 2 | Hidden gems | GBP 300 / 1500 / 500 | Unknown; shared cap remains ten attempts across all variants |
| F05 | London / Recent Graduate | +7 / 2 / 1 | Hidden gems | GBP 90 / 250 / 80 | Booked Bloomsbury anchor; price unknown |
| F06 | London / Abroad Student | +14 / 3 / 3 | Mixed | USD 140 / 600 / 180 | Unknown; preserve independent variant totals |
| F07 | London / Cultural Explorer | +21 / 4 / 2 | Iconic | EUR 220 / 700 / 240 | Booked South Bank anchor; price unknown |
| F08 | Paris / Recent Graduate | +7 / 1 / 1 | Hidden gems | EUR 25 / 150 / 40 | Booked Latin Quarter anchor; price unknown |
| F09 | Paris / Abroad Student | +14 / 3 / 2 | Mixed | USD 150 / 550 / 180 | Unknown; request dietary suitability evidence |
| F10 | Paris / Cultural Explorer | +21 / 5 / 4 | Iconic | GBP 300 / 1000 / 300 | Unknown; review party totals and protected revision |

Booked anchors above are synthetic traveler-supplied neighborhood descriptions, not claims that a hotel exists, is reserved or has known coordinates/costs. The app must ask for necessary price/occupancy/night details or retain uncertainty; it may not invent them. These are initial traveler profiles for the adaptive interview, not pre-validated final preference objects.

### Profile and interaction inputs

Use synthetic profile names “Evaluation Traveler F01” through “F10”, birthday 1998-01-01, the row's one-to-five interests, optional gender/dislikes/perfect-day omitted unless specified below, and explicit none/prefer-not-to-share diet/accessibility answers as noted. These are fictional input values, not demographics collected from real testers. Each real verification check uses a team-controlled test mailbox supplied privately at runtime; no mailbox, password or code is stored in this fixture document. No account is created during Inception.

| Fixture | Interests and supplied preferences | Interaction/coverage to observe, without invented outcomes |
| --- | --- | --- |
| F01 | Street art, independent galleries; quiet pace; diet/accessibility prefer not to share | Supply dates/interests/pace in one typed reply; no repeated known-field questions; one-day scheduling and unknown lodging cost labels |
| F02 | Pottery, community cultural events; vegetarian as strict; accessibility none | Try supported English voice then correct recognized text; fallback remains valid if unavailable; compare/select one variant |
| F03 | Local history, small live-music venues; diet/accessibility none | Supply party facts and arrival 14:00 on first day/departure 17:00 on last; correct any ambiguous price basis before comparison |
| F04 | Printmaking, small museums; slow pace/free time; diet/accessibility none | Ten-day upper limit and honest sparse results under ten total discovery attempts; weather unavailable where actual horizon excludes dates |
| F05 | Architecture, public art; quiet pace; diet/accessibility prefer not to share | Deny microphone permission and complete typed flow; inspect a map and readable fallback when a controlled map failure is separately exercised |
| F06 | Theater workshops, local history; step-free access strict; diet none | Essential accessibility/event-date evidence, relevant local-source queries, original links and honest unsuitable-candidate omissions |
| F07 | Textile arts, independent exhibitions; diet/accessibility none | Verify optional iconic mode, then lock one accepted activity and request a change elsewhere; actual revisions remain recorded |
| F08 | Free galleries, sketching; diet/accessibility none | Low activity budget, honest few/zero results, cached nearby filtering at the initial ten-mile radius and manual location fallback |
| F09 | Local music, cultural classes; vegetarian strict; accessibility none | Inspect original-language evidence/English explanations and dining uncertainty; select a variant and download static HTML/.ics |
| F10 | Pottery, photography exhibitions; diet/accessibility none | Inspect category/party splits; mark an accepted item traveler-reported booked, preview a change and check protection; rate actual results |

All profiles start without invented past trips; supplied history must be labeled synthetic or genuinely produced during evaluation. Post-trip feedback, ongoing/completed-trip time boundaries, empty/monthly/yearly recaps, deletion, cross-owner access, unavailable-provider paths and malicious-input cases also require separate controlled deterministic/integration fixtures. They are not made-up successful events in these ten live evaluation records.

Execute voice/weather/map capabilities only where actually supported. Report unavailable states honestly, not as proof of successful voice/weather integration. Controlled injected failures are additional tests and must be labeled separately from live provider outcomes.

## 9. Anonymous records and KPI meaning

Allowed durable KPI fields remain: random itinerary ID, number of activities, number of revision requests, number of baseline overlaps, link-check results, latest one-to-five-star activity ratings, attraction mode, qualifying-local count and anonymous activity indices where needed. No names, email/password, owner/session IDs, destination/date/budget, raw chat/audio/location, free-text feedback or source URLs/text. Product ratings/feedback live separately under owner access.

Use each accepted final itinerary once; replaced activities/unselected variants are excluded. Full revision accounting includes rejected/failed requests under the later reviewed event definition. Record generation failures and incomplete evaluation rounds separately, not as fabricated successes or a 100% empty score. A round with fewer than ten completed evaluation cases is incomplete.

| Metric | Calculation / target |
| --- | --- |
| Approval | Final activities rated four/five stars divided by rated final activities; at least 70% across modes |
| Revision rate | Test itineraries with more than two revision requests divided by test itineraries; under 30% |
| Local discovery | Qualifying local final activities divided by all final activities in that mode; at least 70% only for Hidden gems |
| Baseline mix | Baseline-overlap final activities divided by all final activities in that mode; report actual Mixed/Iconic proportions |
| Source coverage | Final activities whose source link loads divided by all final recommended activities; 100% target across modes |

Unrated final activities stay in local/source denominators. Zero denominators are N/A. Loaded links are availability checks, not factual truth. Do not write live-user telemetry or an identifying evaluation crosswalk. Keep ratings.jsonl ignored/uncommitted and delete it after the final demo. This document contains no observed ratings, completed rounds or achieved metrics.

## 10. Traceability

### All functional requirements

| Requirement | Stories | Components | Services |
| --- | --- | --- | --- |
| FR-01 — Trip scope and date validation | US-01, US-35 | C02, C03, C14 | S03, S04, S08 |
| FR-02 — Adaptive interview and confirmation | US-20, US-02, US-21, US-35, US-38 | C01, C02, C03, C04, C11, C14 | S02, S03, S08, S11 |
| FR-03 — Shared bounded discovery | US-22, US-24, US-28, US-29, US-09, US-10, US-35 | C03, C05, C06, C07, C12, C14 | S04, S05, S07, S08, S09, S14 |
| FR-04 — Separate cached baseline | US-22, US-03, US-24, US-09, US-35, US-12 | C03, C05, C06, C07, C08, C14 | S04, S05, S07, S08, S09, S14 |
| FR-05 — Attraction modes and local evidence | US-03, US-23 | C04, C05, C07 | S04 |
| FR-06 — Source grounding and ownership | US-23, US-04, US-25, US-09, US-13 | C03, C04, C05, C07, C08, C10, C14 | S04, S07, S14 |
| FR-07 — Daily results and honest shortfalls | US-25, US-05, US-10 | C01, C03, C07 | S04, S05, S07 |
| FR-08 — Scheduling feasibility | US-25, US-06, US-30 | C03, C07 | S04, S06, S07 |
| FR-09 — Dated events and freshness | US-23, US-04, US-06 | C04, C05, C07, C14 | S04, S07, S14 |
| FR-10 — Per-person category budgets and honest totals | US-01, US-07, US-41, US-24, US-25, US-31, US-32 | C01, C02, C03, C06, C07, C13 | S03, S04, S05, S06, S07, S10 |
| FR-11 — ECB currency conversion | US-41 | C06, C07 | S04, S07 |
| FR-12 — Ratings, favorites and post-trip feedback | US-08, US-30, US-36, US-37 | C03, C07, C09, C11 | S06, S07, S11, S12 |
| FR-13 — Previewed, confirmed revisions | US-41, US-27, US-29, US-08, US-30, US-09, US-10, US-11, US-31 | C01, C03, C05, C06, C07, C09, C11, C12 | S02, S04, S06, S07, S08, S09, S12 |
| FR-14 — Profile changes and new-trip boundaries | US-09, US-11, US-35 | C03, C07, C11, C14 | S02, S07, S08 |
| FR-15 — Bounded failures and retries | US-22, US-12, US-13 | C03, C05, C08, C10, C14 | S04, S09, S14 |
| FR-16 — Temporary sessions and durable trip state | US-19, US-35, US-13, US-36, US-37, US-38, US-40, US-17 | C03, C08, C09, C10, C11, C14 | S01, S03, S06, S08, S11, S13, S14 |
| FR-17 — Responsive, accessible English interface | US-21, US-05, US-14, US-12 | C01, C03, C04, C08, C14 | S03, S04, S05, S09, S10, S14 |
| FR-18 — Anonymous team evaluation records | US-15, US-16, US-17 | C09, C10, C14 | S12, S13 |
| FR-19 — Reproducible KPI calculations | US-16 | C09 | S12 |
| FR-20 — Real accounts and reusable profiles | US-18, US-19, US-20, US-40 | C02, C08, C10, C11, C14 | S01, S02, S13, S14 |
| FR-21 — Turn-taking spoken interview | US-21, US-14 | C01, C04 | S03, S09, S10, S14 |
| FR-22 — Lodging alternatives and dining | US-07, US-24, US-25, US-05, US-26 | C01, C03, C06, C07, C12 | S04, S05, S07, S09 |
| FR-23 — Map and geographic preferences | US-26 | C01, C12 | S09 |
| FR-24 — Nearby recommendations | US-28, US-29 | C03, C05, C07, C12 | S07, S09 |
| FR-25 — Booking checklist, read-only sharing and cost splits | US-07, US-30, US-31, US-32, US-33 | C01, C03, C06, C07, C13 | S04, S05, S06, S07, S10 |
| FR-26 — Calendar-file export | US-34 | C13 | S10 |
| FR-27 — History, favorites, personalization and recap | US-02, US-36, US-37, US-38, US-39, US-40, US-17 | C02, C03, C04, C08, C09, C10, C11, C14 | S03, S06, S11, S13 |
| FR-28 — Deliberate discovery, verification and ranking | US-22, US-03, US-23, US-04 | C03, C04, C05, C07, C14 | S04, S09, S14 |
| FR-29 — Sourced weather and temperature display | US-27 | C12 | S09 |

### All stories and acceptance-criterion groups

| Story / outcome | All existing criteria | Components | Services |
| --- | --- | --- | --- |
| US-01 — Confirm valid trip facts | US-01.AC1 through US-01.AC5 (5) | C02, C03 | S03, S04 |
| US-02 — Confirm an adaptive preference conversation | US-02.AC1 through US-02.AC5 (5) | C02, C03, C04 | S03 |
| US-03 — Choose an evidenced local or iconic balance | US-03.AC1 through US-03.AC4 (4) | C05, C07 | S04 |
| US-04 — Inspect trustworthy source references | US-04.AC1 through US-04.AC5 (5) | C05, C07, C14 | S04, S14 |
| US-05 — Review a clear daily plan and its gaps | US-05.AC1 through US-05.AC4 (4) | C01, C03 | S04, S05 |
| US-06 — Review a feasible destination-local schedule | US-06.AC1 through US-06.AC6 (6) | C07 | S04, S07 |
| US-07 — Understand category budgets and party costs | US-07.AC1 through US-07.AC5 (5) | C06, C07 | S04, S05, S07 |
| US-08 — Rate an activity without changing the plan | US-08.AC1 through US-08.AC3 (3) | C03, C09 | S06, S12 |
| US-09 — Confirm a targeted itinerary change | US-09.AC1 through US-09.AC5 (5) | C03, C07 | S07 |
| US-10 — Understand an unavailable replacement | US-10.AC1 through US-10.AC3 (3) | C03, C07 | S07 |
| US-11 — Choose where preference changes apply | US-11.AC1 through US-11.AC4 (4) | C03, C11 | S02, S07, S08 |
| US-12 — Recover safely from bounded failures | US-12.AC1 through US-12.AC5 (5) | C03, C08, C14 | S14 |
| US-13 — Resume authorized saved trips and evidence | US-13.AC1 through US-13.AC5 (5) | C08, C10, C14 | S14 |
| US-14 — Use the responsive English flow accessibly | US-14.AC1 through US-14.AC4 (4) | C01 | S03, S09, S10, S14 |
| US-15 — Record an anonymous team evaluation round | US-15.AC1 through US-15.AC4 (4) | C09 | S12 |
| US-16 — Calculate reproducible final-itinerary KPIs | US-16.AC1 through US-16.AC6 (6) | C09 | S12 |
| US-17 — Remove evaluation and demo data after the demo | US-17.AC1 through US-17.AC3 (3) | C09, C10, C14 | S13 |
| US-18 — Create and verify an account | US-18.AC1 through US-18.AC4 (4) | C10 | S01 |
| US-19 — Sign in to my own saved data | US-19.AC1 through US-19.AC4 (4) | C10, C14 | S01, S14 |
| US-20 — Save a reusable profile | US-20.AC1 through US-20.AC4 (4) | C02, C11 | S02 |
| US-21 — Use an English spoken interview with text fallback | US-21.AC1 through US-21.AC5 (5) | C01, C04 | S03 |
| US-22 — Get discovery within a clear shared allowance | US-22.AC1 through US-22.AC6 (6) | C03, C05, C14 | S04, S09, S14 |
| US-23 — Understand evidence-based fit and freshness | US-23.AC1 through US-23.AC6 (6) | C04, C05, C07 | S04 |
| US-24 — Choose a lodging-based itinerary | US-24.AC1 through US-24.AC4 (4) | C03, C06 | S04, S05 |
| US-25 — Review suitable dining suggestions | US-25.AC1 through US-25.AC4 (4) | C03, C07 | S04 |
| US-26 — Inspect the trip on a map | US-26.AC1 through US-26.AC4 (4) | C01, C12 | S09 |
| US-27 — See sourced weather in my preferred temperature unit | US-27.AC1 through US-27.AC4 (4) | C12 | S09 |
| US-28 — Explore nearby cached recommendations | US-28.AC1 through US-28.AC5 (5) | C07, C12 | S09 |
| US-29 — Deliberately discover additional nearby options | US-29.AC1 through US-29.AC4 (4) | C03, C05, C12 | S09, S07 |
| US-30 — Protect accepted activities from changes | US-30.AC1 through US-30.AC4 (4) | C03, C07 | S06, S07 |
| US-31 — Track my own bookings using external links | US-31.AC1 through US-31.AC3 (3) | C01, C03 | S06 |
| US-32 — Share an intentionally read-only trip | US-32.AC1 through US-32.AC4 (4) | C07, C13 | S10 |
| US-33 — Read a shared plan without editing access | US-33.AC1 through US-33.AC3 (3) | C01, C13 | S10 |
| US-34 — Download a calendar file for my accepted plan | US-34.AC1 through US-34.AC4 (4) | C13 | S10 |
| US-35 — Start a genuinely new trip while keeping history | US-35.AC1 through US-35.AC4 (4) | C03, C14 | S08 |
| US-36 — Save favorites for later planning | US-36.AC1 through US-36.AC3 (3) | C11 | S06, S11 |
| US-37 — Give private post-trip feedback | US-37.AC1 through US-37.AC4 (4) | C11 | S11 |
| US-38 — Revisit history and use it as correctable context | US-38.AC1 through US-38.AC4 (4) | C11 | S03, S11 |
| US-39 — View truthful monthly and yearly recaps | US-39.AC1 through US-39.AC3 (3) | C11 | S11 |
| US-40 — Delete my account and retained data | US-40.AC1 through US-40.AC4 (4) | C08, C10, C14 | S13 |
| US-41 — Understand dated currency comparisons | US-41.AC1 through US-41.AC6 (6) | C06, C07 | S04, S07 |


The table covers 41 distinct stories and all 176 existing criteria by their stable IDs; it assigns design responsibility, not test-pass status or formal unit ownership. [Stories](../user-stories/stories.md) remains the complete behavioral specification. Unit story-map reconciliation is the later Units gate.

### Cross-cutting requirements

| Requirement | Design coverage | Later evidence |
| --- | --- | --- |
| NFR-01 | One local application, C01/C04 runtime and planned model; selected provider/storage adapters | Actual model quality/memory/latency and local setup |
| NFR-02 | C10/C14 owner authority; C07 validation; C05 safe retrieval; C08 temporary data; C09/C13 allowlists; selected Gmail TLS exception | Cross-owner/forgery/injection/secret/deletion/export tests and actual configured transport |
| NFR-03 | Typed internal/API boundaries, acyclic dependencies, repositories/adapters and exclusions | Reviewed module/code plans, dependency/license/version checks |
| NFR-04 | All 176 acceptance criteria and ten revised fixture inputs retained | Meaningful deterministic/mocked tests, controlled integrations, every teammate run and fresh README setup |
| NFR-05 | C02/C06/C07/C09 pure logic and shared serialization seams | Reviewed framework, domain generators, invariants/round-trips, shrinking, seeds and CI |
| NFR-06 | C03/C14 quotas/versioning and all bounded adapters/failure paths | Concurrency/replay/failure tests and measured expanded-workload feasibility |

## 11. Extension compliance and verification status

Current state configuration was consulted. Security Baseline is disabled by C5=B and skipped; Resiliency Baseline is disabled by Q17=B and skipped. Project-specific NFR-02/06 protections still apply. Partial PBT retains enforced PBT-02/03/07/08/09 for pure functions and serialization only.

| Rule | Current result | Rationale / later obligation |
| --- | --- | --- |
| PBT-01 | N/A | Advisory in partial mode; property identification belongs to Functional Design |
| PBT-02 | N/A | Serialization boundaries identified; no implementation/test generated; round-trip obligation retained |
| PBT-03 | N/A | Pure validation/arithmetic/metrics boundaries identified; invariant tests belong to Construction |
| PBT-04 | N/A | Advisory; request semantics specified without claiming stateful-PBT implementation |
| PBT-05 | N/A | Advisory; no oracle implementation or test claim |
| PBT-06 | N/A | Advisory; no mandatory stateful/live-model expansion |
| PBT-07 | N/A | Domain-aware generators are later test work |
| PBT-08 | N/A | Shrinking, reproducible failure seeds and CI are later code/build checks |
| PBT-09 | N/A | Framework selection/configuration belongs to NFR Requirements and Code Generation under DEF-05 |
| PBT-10 | N/A | Advisory; complementary example scenarios remain required |

No applicable Application Design extension blocker is identified. Documentation checks validate IDs, coverage, contracts/dependency consistency, diagram source syntax, links, visible answers and preserved unrelated work. They do not certify security, actual model performance or passing application tests.

## 12. Review boundary and next step

Review this consolidation and [components](components.md), [methods](component-methods.md), [services](services.md), [dependencies](component-dependency.md), the [itemized package review](../plans/inception-revision-application-design-review.md), affected inputs/requirements/stories and updated audit/state.

The team explicitly selected A in [DA1](../plans/inception-revision-application-design-approval-questions.md), recorded 2026-12-10T18:41:59Z. The generated design and disclosed upstream refinements are approved. UGR1 approves the [revised unit plan](../plans/unit-of-work-plan.md); the three generated unit artifacts are approved through [UA1](../plans/inception-revision-units-approval-questions.md). Final consistency is complete and revised Inception has finished; see the [completion review](../plans/inception-revision-completion-review.md). Work is stopped before Construction. No code, setup, runtime tests, new chat, commit or push is performed here.

## December 15, 2026 · Optional inference pilot

One loopback application with one optional HTTPS inference path. C03 admits and accounts for requests, C04 interprets and C07 validates independently.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)

## Step 8.8 · Option C design direction · 15 December 2026

For the proposed hosted path, amend ADR1 sequencing within the existing U01 boundary. C04 proposes research and planning actions. C03 controls permissions, dispatch, validation and persistence. C05 supplies authenticated Tavily. C06, C07 and C12 provide checked results. There is no model-accessible save or account operation. Retain the existing fourteen components and current local route.

[Proposed planning architecture and acceptance checks](../../construction/U01/nfr-design/option-c-planning.md) · Implementation pending explicit approval.
