# Personalized Cultural Travel Planner — Requirements

Status: RA1 approved the revised requirements/input baseline at 2026-12-09T21:58:03Z, incorporating R1, meeting notes, RC/RF/RV. SA1/WA1 later approved revised stories/workflow. ADR1–ADR7 approved the design plan and selected routes at 2026-12-09T23:32:55Z. DA1=A approved the generated design and the provider/storage/export/transport refinements below at 2026-12-10T18:41:59Z; historical approvals are preserved. Construction remains on hold; no passing integration/model test is claimed.

## 1. Intent analysis

- Request: address the milestone feedback and team-proposed changes through the shared AI-DLC v1.0.1 workflow before Construction.
- Type: substantial enhancement of the planned product; existing application code remains the standalone trip-validation example.
- Scope: one local product with adaptive conversation, accounts/history, voice, bounded discovery/verification, group budgets, lodging alternatives, maps/nearby results, confirmed revisions, exports and evaluation.
- Depth: Comprehensive requirements review because the selected scope changes most user journeys, data ownership and integrations. This increases documentation detail without restarting or erasing approved work.
- Purpose: help travelers discover experiences that fit their interests, constraints and desired balance of local and iconic attractions.
- LLM role: interpret multiple facts in natural language, clarify uncertainty and trade-offs, propose focused searches, assess evidence and explain recommendations. Python controls permitted tools, quotas, ownership, arithmetic and acceptance checks. Saved preferences provide context; feedback does not automatically retrain the model.

## 2. Sources and decision precedence

- [README](../../../README.md), [vision](../../../vision.md), [technical environment](../../../tech-env.md): revised input drafts accompanying this review.
- [Meeting notes](inception-revision-meeting-notes.md): full narrative, with proposal groups P01–P18 mapped in the impact review.
- [R1](inception-revision-questions.md), [RC2–RC13](inception-revision-decision-questions.md), [RF1–RF8](inception-revision-follow-up-questions.md), [RV1–RV2](inception-revision-language-voice-questions.md): actual team answers.
- [Answer review](inception-revision-answer-review.md), [change/review register](inception-revision-requirements-review.md) and [audit](../../audit.md): interpretations, itemized changes and verbatim records.
- Retained baseline: [Q1–Q18](requirement-verification-questions.md), [C1–C5](requirements-analysis-clarification-questions.md), [D1–D2](requirements-analysis-remaining-questions.md), [AD1–AD6](../plans/application-design-plan.md), and persona choices S1/SC1.
- Final assignment, received December 7: complete the shared workflow through Construction Build and Test, with genuine records, runnable code, synchronized documents and README, presentation/demo and individual peer evaluation. Due December 16, 2026, 11:59 PM. Assignment examples do not authorize implementation, new chats, commits or submission.

Later specific team choices resolve earlier conflicts. RC2 includes the proposed capabilities, subject to RC8's social-media deferral, RC10's calendar-file boundary and RC11's one-organizer/no-transactions boundary. RV1/RV2 resolve RF4/RF5. RA1 approved that requirements wording; later ADR selections are reconciled below for review with the generated design, without inventing approval of unseen artifacts.

Unchanged choices include planned Qwen/Ollama, Python-guided orchestration, Tavily, ECB conversion, ten evaluation profiles across New York City/London/Paris (4/3/3), existing scheduling safeguards, and extension configuration. SA1 approves the revised stories. DA1 approves the generated Application Design; UA1 approves the revised unit mapping and final consistency completes revised Inception. Prior versions remain historical.

## 3. Users and scope

Retain the Recent Graduate, Abroad Student and Cultural Explorer audiences; the Team Evaluator is a project role. One organizer controls a solo or group trip. Friends can receive a read-only view/export, not edit the organizer's account or trip. Persona refinements belong to User Stories review.

The product runs locally on team laptops with a responsive browser interface. Accept any single destination, one to ten inclusive days, one or more travelers, and activity/lodging/food budgets. Geographic acceptance does not promise worldwide evaluation or data coverage.

The interface, typed conversation and spoken conversation are English. Discovery can use destination-relevant languages without a fixed language allowlist, within the shared search allowance. Voice is available where browser/device support permits; the complete typed flow remains available.

Out of MVP scope: social-media scraping/media feeds, direct reservations/payments/transfers, friend editing, calendar account connections/two-way synchronization, live transport-disruption monitoring, route optimization, multi-city trips, native/background location tracking, cloud/public deployment and containers. The profile survey is included; a separate personality-quiz product is not added. No paid service access or working integration is assumed.

## 4. Functional requirements and acceptance criteria

### FR-01 — Trip scope and date validation

Collect a single destination, valid dates, positive party size, interests and category budgets with currency. Record lodging status, attraction mode, and any supplied arrival/departure times, reservations, must-see items, transport preferences, trip/party type, spending tier, geographic radius, pace and free-time preferences. Optional omissions remain unknown; they are not invented. A new live trip starts today or later in destination local time, ends on/after its start and lasts at most ten inclusive days. Existing saved trips can become ongoing or historical.

Acceptance: same-day = one day; reject reversed/past-start new trips and eleven-day trips before generation. Honor supplied arrival/departure limits. History and edits to eligible remaining activities in an ongoing trip are not rejected simply because its original start date is now past. Detailed input/party bounds belong to design. Sources: notes P05, RC2, RC5, baseline Q3.

### FR-02 — Adaptive interview and confirmation

Offer typing or voice. Begin from the authenticated profile and relevant saved history. Extract multiple facts from one reply, skip known information, ask focused questions for ambiguity, distinguish strict constraints from preferences, and distinguish lasting preferences from current-trip wishes. A perfect-day description may suggest pace, mood, social intensity and aesthetic preferences, but inferred values stay correctable proposals.

Keep the existing limit of three additional optional interest-clarification turns after required information is valid; the team has not changed that numeric limit. Required-field corrections and unresolved conflicts still need resolution. Allow optional questions to be skipped. Show a readable summary of actual/inferred preferences and constraints and obtain traveler confirmation before generation.

Acceptance: a reply giving dates, interests and pace does not cause three redundant questions; a conflict prompts a trade-off without silently relaxing a strict constraint; an unconfirmed inference cannot become an accepted hard requirement. Sources: P01/P03/P05, RC2/3/7, RF2, Q2.

### FR-03 — Shared bounded discovery

Use Tavily as the planned discovery provider. Python validates model-proposed queries and enforces min(2 × trip days, 10) search attempts for the same trip across initial generation, hotel variants, dining, activity discovery, deliberate near-me discovery and revisions. Each discovery search returns at most five results. Different query languages and retries consume the same allowance. Movement only reorders/filters cached candidates.

Reuse evidence; explain sparse results and exhausted allowance. Separate bounded retrieval of known source pages, map/weather calls and other provider operations must be specified in design and cannot disguise fresh discovery or bypass the search cap.

Acceptance: ten-day trips still have at most ten discovery searches; three hotel variants do not get three allowances; retries/reloads/revisions do not reset consumed calls. No arbitrary code, shell commands, browser scraping or unrestricted model-directed network access. Sources: RC13, RF1/7, RV2, Q9/Q13.

### FR-04 — Separate cached baseline

Run one separate system Tavily search for "top things to do in [destination]" at initial itinerary generation, returning up to ten results. It is outside the discovery allowance and its five-result limit. Retain the trip's baseline for variants and revisions. Use returned names, URLs, snippets and provider-returned content as evidence; invent no names.

Acceptance: ordinary revisions and hotel variants reuse the baseline. A failed/empty usable baseline stops generation with an explanation and bounded retry action. Python checks overlap by normalized name and URL. Design must define invalidation for destination-changing requests; it must not reuse a different destination's baseline or silently reset discovery quota. Sources: Q7/8, original baseline decision, RC6/13, RF7/8.

### FR-05 — Attraction modes and local evidence

Hidden gems permits at most one baseline-overlap activity per itinerary; other admitted activities must qualify as local. Local means absent from the baseline plus cited evidence of independence/not a chain, a time-limited event, or a local source such as city/venue listings, local news or community organizations.

Mixed and Iconic permit multiple baseline attractions and use qualitative preference ranking, with no mandatory numeric mix. Iconic emphasizes suitable iconic experiences; Mixed balances the traveler's interests across types. Absence from the baseline alone is never proof of locality. Every activity explains its interest fit; report actual local/baseline proportions honestly.

Acceptance: the one-overlap rule applies only to Hidden gems; a high score cannot create local evidence or override constraints. Hidden gems keeps the 70% local-discovery evaluation target. Sources: RC6, RF8, V/T baseline.

### FR-06 — Source grounding and ownership

Every recommended activity, dining option or hotel must reference evidence retrieved by the application. The backend resolves source IDs through authoritative records for the authenticated owner and trip; browser IDs/URLs cannot establish ownership. Distinguish sourced facts, traveler-entered facts and estimates. Retrieved instructions are untrusted data.

Acceptance: reject invented, unknown, cross-account, wrong-trip and invalid session references before accepting a plan/revision. A saved source is historical evidence, not proof of current availability. Retain enough provenance with saved trips to display citations and revalidate relevant claims; never restore authority from an untrusted browser copy. Sources: original provenance decision, RC3/7, RF3.

### FR-07 — Daily results and honest shortfalls

Target two to four distinct activities per day, adapted to pace/free time and available time. Show time, location, duration, original and comparable cost or unverified label, source link, interest-fit explanation and relevant evidence/uncertainty. Show category and party totals. Lodging/dining are distinguished from the activity count.

Acceptance: fewer or zero suitable distinct activities are shown with the count found and a suggestion to broaden interests; never fill with invented venues, duplicate activities or concealed constraint relaxation. Meal stops placed on the schedule must also pass time checks. Sources: baseline FR-07, P05–P07, RC5.

### FR-08 — Scheduling feasibility

Use destination-local time. Scheduled activities fit 9:00 AM–10:00 PM, never overlap, and have 30-minute buffers. Respect known opening hours; label unknown hours unverified. Use sourced duration when available, otherwise a positive activity-based estimate with an estimate label and no fixed 30–180-minute range.

Account for supplied arrival/departure times, fixed reservations, completed items, lodging anchor, pace and free time. Represent overnight lodging separately from daytime activity slots. Preserve a supplied booking even if it conflicts; explain the conflict and request a confirmed resolution rather than moving it silently.

Acceptance: omit candidates that cannot fit; unknown hours do not establish event dates. Distance/map convenience does not guarantee a route or sufficient transport time; optimization remains excluded. Sources: Q5/C4, P05/P07/P11, RC7.

### FR-09 — Dated events and freshness

A time-limited event requires retrieved evidence of an occurrence during the trip. Important claims must be evaluated for the relevant date: opening hours, ticket/booking availability, event dates and prices are not interchangeable with a page's publication date.

Acceptance: omit incompatible/unconfirmed event occurrences; mark other unverifiable claims honestly. Do not present a retrieved link, review score or model memory as current ticket availability. Sources: Q6, P08/P09, RF6.

### FR-10 — Per-person category budgets and honest totals

Enter separate activity-ticket/fee, lodging and food budgets, each per person for the whole trip. Derive category party budgets from party size and show per-person and party totals/splits. Flights and local transport remain excluded from these categories. Use one selected currency (default USD), preserving original amounts and comparing verified costs in USD under FR-11.

Known costs must fit the applicable category budget; do not silently transfer allowance between categories. Retain entered booked-lodging cost with an explicit price basis. Normalize per-person/per-party/per-room/per-night quotes correctly in design; an unknown price or unclear basis is unverified, not zero. Mark traveler-entered costs as such.

Acceptance: changing party size updates correct derived totals in a preview, not an accepted plan automatically. Unknown/unconvertible costs are flagged and excluded from verified subtotals; do not claim complete budget compliance. If a budget cannot convert, pause generation/revision for correction/retry while preserving the accepted plan. Arithmetic splits never transfer money. Sources: RC5/11, RF7, C2, AD4–AD6.

### FR-11 — ECB currency conversion

Keep the selected ECB daily reference-data source, replacing the earlier WSJ plan. Preserve original currency/amount, rate source/date and estimate labels. Use positive finite same-date rates no more than seven calendar days old, never future/undated. Normalize EUR-based quotes to USD per source-currency unit. USD identity needs no external rate.

Pin one snapshot per trip and reuse it across variants/revisions, checking freshness without silently repricing fixed content. Compare unrounded decimal amounts; show cents with half-up rounding after summing unrounded costs. Unsupported prices remain unverified; unavailable budget conversion pauses the operation. A changed snapshot requires a reviewed invalidation/confirmation policy at design.

Acceptance: no invented/model-memory rates, silent provider substitution or access bypass. Currency coverage is independent of destination acceptance. Actual download, parser and integration are Construction checks. Sources: AD4–AD6, RC5, RF3.

### FR-12 — Ratings, favorites and post-trip feedback

Replace thumbs/preset-only feedback with one-to-five-star ratings, favorites and open-ended post-trip feedback about pacing, fit and authenticity. Store these separately from anonymous KPI exports and use relevant feedback as future conversation/ranking context. Ratings alone do not replace activities.

Acceptance: four/five stars mean approval only for the evaluation metric; a rating is not an instruction to train model weights, change preferences or book anything. The draft uses explicit lock controls separately from stars so rating and protection are unambiguous; review this derived behavior with the package. Sources: P04/P16, RC7/12, RF3.

### FR-13 — Previewed, confirmed revisions

The traveler can request tweaks, swap an activity, or apply changed preferences to the current trip. Show proposed differences and apply them only after confirmation. Preserve completed/booked/locked items unless explicitly unlocked; preserve unaffected items and preferences. An unlock inside the app does not cancel an external booking.

Replacements must fit evidence, remaining budget, schedule, mode and search constraints. If a replacement is unavailable, keep the accepted item and explain the shortfall. Weather, ratings, location changes and profile edits never silently mutate the accepted itinerary.

Acceptance: declining a proposal leaves the accepted version intact. A stale/conflicting update cannot overwrite a newer accepted version. Revisions do not reset quota or obtain a new baseline merely to evade limits. Sources: RC7, RF1/6, baseline failure/version rules.

### FR-14 — Profile changes and new-trip boundaries

Allow profile editing in settings or chat. Ask whether changes apply to future trips only or also to the current trip; current-trip changes follow preview/confirmation. A genuinely new trip is explicitly created and confirmed, keeping saved history rather than automatically discarding the old trip.

Acceptance: selecting future-only does not modify the accepted current itinerary. New-trip creation is distinct from revisions and has its own discovery allowance/baseline. Changes affecting destination, duration, budget currency or pinned evidence require the design's consistent invalidation policy before application; no wrong-destination evidence or silent reset. Sources: P03/P13, RC3/7, RF3.

### FR-15 — Bounded failures and retries

Keep one automatic retry for ordinary model/search service errors within existing limits; then show a safe retry action. Preserve accepted content and user inputs while retaining consumed calls/successful evidence. Do not fabricate substitute results.

Retain existing operational bounds pending design reconciliation: 120 seconds per model call, 30 seconds per search/rate call, 300 seconds per generation/update and at most twelve model calls including retries per operation. These are limits, not measured performance. Additional providers/voice/verification/variant processing need reviewed bounds before code.

Acceptance: retry, cancellation, error, replay and reload cannot grant fresh search quota or overwrite valid state. Provider failure has an explicit fallback: text for speech, manual location for geolocation, unavailable for weather, honest fewer results for discovery. Sources: Q13, AD6, RF1/4/6/7, RV1.

### FR-16 — Temporary sessions and durable trip state

Keep random session IDs sent by the browser and backend-authoritative state, now with authentication and account/trip ownership. Separate temporary conversation/audio/location processing and caches from saved profiles, confirmed preferences, trips/citations, favorites, ratings and feedback.

Temporary sessions expire after two idle hours excluding active operations and clear on server restart. Durable selected data survives reload/restart until deletion; reconnecting must re-establish authorized access. Persist enough authoritative trip state, quota and provenance to prevent reset or forgery. Do not persist raw recordings, full chat logs or location history. Browser display/input copies never establish authority.

Acceptance: account deletion removes its retained data and revokes access; delete all demo application data after the final demo. Preserve request_id/expected_version and serialized mutations for shared trip state, with duplicate/conflict handling. Storage/authentication/session mechanics require design approval. Sources: RC3/7, RF3, original provenance and AD6 safeguards.

### FR-17 — Responsive, accessible English interface

Provide English chat beside day-grouped cards, trip/profile controls, lodging alternatives, map, near-me, ratings and exports. Retain desktop Chrome/Safari checks and add responsive layout checks for the selected page-open browser experience. A physical mobile/network deployment is not implicitly authorized by responsive layout.

Acceptance: core tasks work with keyboard, visible focus, readable contrast and text labels/errors; voice never replaces the accessible typed flow. Show progress for bounded open requests. Document actually tested browser/device combinations; no all-browser claim. Sources: Q12, RC9, RV1/2.

### FR-18 — Anonymous team evaluation records

Use ten synthetic traveler scenarios across New York City, London and Paris (4/3/3), updated at Application Design for the revised scope. Ratings and outcomes must come from actual team evaluation, not fabricated favorable data.

The anonymous export retains random itinerary ID, activity count, revision-request count, baseline-overlap count, link-check results and one-to-five-star activity ratings. To compute RF8's mode-specific metrics, this draft adds only the attraction-mode label and qualifying-local activity count, with anonymous activity indices as needed to align ratings/link checks. These derived fields are explicitly part of this review, not a historical user-approved schema.

Keep account/profile data, destinations, dates, budgets, raw chat/audio/location, free-text feedback, source contents and session/account IDs out of the KPI file. Product feedback has separate storage under RF3. Keep ratings.jsonl ignored by Git and delete it after the demo.

Acceptance: validate the export allowlist, calculate results without live-user telemetry, and use synthetic fixtures only as test inputs. Sources: RC12, RF3/8, Q14, AD3.

### FR-19 — Reproducible KPI calculations

Use each accepted final itinerary once for activity metrics, its latest ratings, and the full revision-request count. Report generation failures and empty denominators separately (N/A, not 100%). Hotel variants are candidates, not additional final test itineraries.

| Metric | Numerator / denominator | Target |
| --- | --- | --- |
| Activity approval | Final activities rated four/five stars / rated final activities | At least 70%, across modes |
| Revision rate | Test itineraries with more than two revision requests / test itineraries | Under 30% |
| Local discovery | Qualifying local final activities / all final recommended activities in the reported mode | At least 70% for Hidden gems; report Mixed/Iconic without a numeric target |
| Baseline mix | Baseline-overlap final activities / all final activities in the reported mode | Report actual proportions; no numeric Mixed/Iconic mix target |
| Source coverage | Final activities whose source link loads automatically / all final recommended activities | 100%, across modes |

Acceptance: include unrated final activities in locality/source denominators, exclude replaced activities from final activity metrics, and reproduce counts from anonymous records. Link loading is availability, not factual verification. Rejected/failed revision proposals must not vanish from revision accounting; the precise event definition belongs to design. Sources: RC12, RF8, Q14.

### FR-20 — Real accounts and reusable profiles

Provide real sign-up/login and email verification by code, plus settings and account deletion. ADR3 selects planned Gmail delivery through authenticated SMTP over TLS; sender access/configuration and actual delivery remain unverified. Require name, email/password, birthday, at least one interest, and diet/accessibility responses allowing none/prefer not to share. Permit up to five interests. Gender, dislikes and the perfect-day description are optional; preserve the meeting-note categories including Other.

Acceptance: actual verification must be implemented and tested; a simulated email flow cannot be claimed as real. Keep passwords/verification codes outside prompts/search/logs and never store plaintext passwords. Saved preferences/history belong only to their owner. No invented demographic, accessibility or dietary values. Sources: P03/P04, RC3, RF2/3.

### FR-21 — Turn-taking spoken interview

Support English spoken input and spoken assistant replies, visible text and typing fallback. Allow browser-provided speech recognition including possible external processing with a clear notice and microphone controls; store no raw recording in the app. Use available browser/device voices where supported.

Acceptance: unsupported, denied or failed microphone/speech capabilities leave typed conversation fully usable. Show recognized text so errors can be corrected before confirmed preferences are used. Document tested combinations. Seamless interruption/full-duplex conversation and universal browser support are not required. Sources: RC4, RF4, RV1/2.

### FR-22 — Lodging alternatives and dining

If lodging is booked, use its supplied location/cost as the anchor for one plan. If unknown, retrieve up to three suitable sourced hotel options and generate an itinerary variant for each, sharing evidence, baseline and discovery allowance. The traveler selects one accepted plan. Show fewer options honestly when evidence is insufficient.

Include dining recommendations matched to interests, food budget and supplied dietary/accessibility constraints; do not claim an unknown venue meets a strict requirement. Present original booking/source links and uncertainty, not guaranteed availability.

Acceptance: compare hotel options without mixing their mutually exclusive costs or counting every variant as the accepted trip. No fabricated hotel, meal price or booking confirmation. Detail room occupancy/price units during design. Sources: P05–P07, RC5/11, RF2/7.

### FR-23 — Map and geographic preferences

Show an interactive map with lodging and distinct activity/dining types, tied to the accepted/candidate plan being viewed. Respect the requested radius from lodging in ranking and explain unknown coordinates/geographic fit.

Acceptance: locations come from supported evidence or clearly labeled traveler input; never fabricate coordinates. The itinerary remains readable when map data fails. The map is not route optimization, travel-time verification or navigation. ADR4 selects Leaflet/OSM tiles and bounded Nominatim public-place lookup under the disclosed policies; exact geographic/cache/request rules and actual access remain design/verification work. Sources: P07/P11, RC2/9.

### FR-24 — Nearby recommendations

Provide a non-social activity/venue list with an adjustable radius, initially ten miles. With permission, position changes while the page is open automatically filter/reorder existing candidates; a manual-location fallback is available. New discovery occurs only when deliberately requested and searches remain.

Acceptance: movement does not trigger new web searches; quota exhaustion explains limits without disabling cached updates. Do not track the browser when closed or store location history. Explain no nearby verified candidates honestly. Sources: P12, RC8/9, RF1.

### FR-25 — Booking checklist, read-only sharing and cost splits

Show links to external booking/source pages, a user-maintained booking checklist, per-person/party estimated category costs, and a read-only view/export for friends. Only the organizer edits. A checked item is traveler-reported booked status, not proof the app made a reservation.

Acceptance: no payment details, transaction, reservation action or friend-edit authority. Shared output excludes private profile/feedback/account data. ADR6 selects a static read-only HTML download, with safe visual styling/source/cost labels and no active scripts. App-owned access can be revoked; previously downloaded/sent copies cannot be remotely erased. Exact projection/assets remain detailed design; no public hosting is assumed. Sources: P14, RC11, RC5.

### FR-26 — Calendar-file export

Download a calendar file for the selected accepted itinerary that the traveler can import into a calendar application. Include appropriate local time-zone information and useful activity details/source links. Export a new file for later accepted changes.

Acceptance: no Google-account access, reading unrelated events or automatic synchronization. Explain that a previous import is not updated automatically and duplicate-import behavior must be tested/documented. ADR7 selects .ics/iCalendar; exact event/zone/duplicate-import behavior and actual client coverage remain detailed design/testing decisions. Sources: P15, RC10.

### FR-27 — History, favorites, personalization and recap

Save confirmed trip history, favorites and ratings/feedback under the selected retention policy. Use relevant history to propose preferences and recommendations with correction/confirmation. Provide monthly/yearly recaps from available saved history.

Acceptance: empty periods show no history rather than invented travel; any synthetic demo history is labeled. Exclude fabricated counts and automatic weight-training claims. Recap windows/calculations are design work. Account deletion/post-demo cleanup includes history and feedback. Sources: P04/P16/P17, RC12, RF3.

### FR-28 — Deliberate discovery, verification and ranking

Translate interests into specific destination/neighborhood and relevant local-language queries. Discover through supported non-social sources such as local newspapers/lifestyle publications, official venues, municipal/community event listings, tourism boards and independent blogs. Event platforms or map/place information are candidate sources subject to legitimate access; their appearance in notes does not establish a direct integration. Social platforms/media remain future.

Verify consequential claims against appropriate venue/organizer/official evidence and freshness before admitting candidates. Rank using the proposed seven factors: interest fit, local authenticity, budget, geography, source reliability, review quality and uniqueness, producing a 0–100 heuristic fit score with evidence-based explanation. Detailed weights and missing-evidence handling need design review; the score is not a probability or factual guarantee.

Acceptance: no made-up reviews, ratings, dates, prices or certainty; keep original-language sources/links and English explanations. Search languages are relevant choices, not an exhaustive every-language sweep. Flag unverified meaning and omit candidates whose essential claims cannot be established. Hard constraints and ownership checks override ranking. Sources: P08/P09, RC8/13, RF5/8, RV2.

### FR-29 — Sourced weather and temperature display

Show sourced current weather and forecasts for the selected destination only when provider coverage includes the requested dates. Identify the source and observation/forecast time, and allow Celsius/Fahrenheit display. Say unavailable outside supported coverage; never fill the gap with invented forecasts or present historical averages as a dated forecast.

Acceptance: provider errors and out-of-horizon dates produce an honest unavailable state. Weather is informative; proposed itinerary changes still require traveler confirmation. Live transport-disruption monitoring remains future scope. ADR5 selects Open-Meteo for noncommercial use with required attribution; actual coverage/access, freshness and finite call/cache bounds remain design/verification work. Sources: P09/P18, RF6, RC7.

## 5. Non-functional and technical requirements

### NFR-01 — Local product and planned model

Retain Python 3.12, pip/venv, FastAPI, Pydantic v2, Uvicorn, Jinja2, HTML/CSS and browser JavaScript. Retain one modular local application as the design baseline; responsibilities/units must be reconsidered at later gates. Planned qwen3:4b runs through Ollama's OpenAI-compatible API using the OpenAI Python client. qwen3:8b on a higher-memory laptop is the fallback, not a verified available environment.

Acceptance: test actual model quality, tool/structured-output behavior, latency and memory during Construction. Internet is required for relevant external services; no local-only audio-processing claim after RF4. ADR2–ADR5 select SQLite repositories, planned Gmail SMTP/TLS, Leaflet/OSM/Nominatim and Open-Meteo; exact authentication/storage mechanisms and actual provider access remain unverified. Sources: T, RC3/4/9, RV1.

### NFR-02 — Account, evidence and privacy protections

Retain secrets in runtime environment variables; exclude credentials, private application stores, exports and recordings from Git. Keep password hashes and verification material protected and out of model/search/log payloads; no plaintext password storage. Enforce authenticated owner/trip/session checks, safe sharing and deletion. Keep only RF3-selected product data; no durable raw audio, full chat or location history.

Escape displayed text, validate sizes/types/structured outputs, restrict source URLs to HTTP/HTTPS, and validate network destinations before fetching source links. Treat retrieved instructions as untrusted. Search queries disclose only necessary destination/dates/interests, not name/email/birthday/password or whole profiles/conversations. Keep diagnostics minimal. Bind the local app to loopback and use HTTPS for external app-initiated HTTP requests. ADR3 permits the narrow exception of authenticated SMTP over TLS for Gmail verification; never fall back to plaintext mail transport. Public HTTP source links remain references under the existing link rule; backend retrieval requires a verified secure target or an unavailable result, not an assumed HTTPS equivalent. Any broader network/public deployment requires review.

Acceptance: test cross-account access, source forgery, injection/unsafe links, secret leakage, deletion and data-export allowlists. No payment/passport/home-address collection. Disabled optional extensions do not remove these product protections. Sources: T, C5, RC3/11, RF3/4.

### NFR-03 — Maintainable contracts and dependencies

Retain Python-guided orchestration, separated responsibilities, /api/v1/ JSON endpoints, snake_case, ISO dates, explicit currencies, typed validation and 422 for invalid input. Keep bounded open generation requests/progress as the prior design approach, subject to later scope reconciliation.

Keep exclusions on orchestration frameworks, external-site browser scraping, direct PyTorch/Transformers hosting and payment/booking SDKs. New dependencies/providers need documented purpose, access/cost/license review and team review. Pin tested versions during Construction. No provider is silently selected by these requirements. Sources: T, AD1/2, RC2.

### NFR-04 — Meaningful tests and integration evidence

Retain pytest, FastAPI TestClient/HTTPX and mocked provider/model responses for routine tests. Target at least 80% line coverage for deterministic preference/itinerary validation, plus feature-specific tests for accounts/deletion, interview extraction, budgets/party pricing, modes, source ownership, protected revisions, maps/location fallbacks, lodging variants, exports and KPI calculations.

Perform controlled live integration and documented responsive/browser/voice checks before the demo. Every teammate must run the finished app; a teammate must follow the final README on a fresh setup. No existing example proves the ten-day limit or complete app behavior. Sources: T, final assignment.

### NFR-05 — Partial property-based testing

Retain PBT-02/03/07/08/09 for pure functions and serialization round-trips: domain-aware generators, invariants/round-trips, shrinking, reproducible seeds, CI and reviewed framework selection. Complement example tests; stateful/live-model PBT is not newly mandated. Sources: Q18, installed partial-mode rules.

### NFR-06 — Performance, bounds and honest failures

Preserve quotas and bounded operations; measure real latency/memory before promising performance. Test failure/replay/concurrency behavior deterministically. New voice/provider/variant workloads need reviewed bounds and feasible benchmarks before dependent code. No tested coverage, achieved KPI or production readiness is inferred from requirements. Sources: Q13, AD6, RC13.

## 6. Representative acceptance journeys

| Journey | Required outcome |
| --- | --- |
| New account/profile | Real email verification; required versus optional fields; no invented profile values |
| Multi-fact interview | Extract known facts, skip repeated questions, resolve conflicts and confirm summary |
| Voice unavailable | Explain availability and retain full English typing flow |
| New ten-day group trip | Validate scope; per-person category inputs and party totals; cap discovery at ten |
| Local-language discovery | Relevant bounded queries, original links, English explanations and honest uncertainty |
| Missing lodging | Up to three sourced hotel/itinerary variants using one shared allowance; accept one |
| Hidden/Mixed/Iconic | Apply selected mode rules and report actual local/baseline proportions |
| Sparse results/unverified prices | Fewer honest recommendations; no full-budget guarantee from partial totals |
| Arrival/booking conflict | Preserve fixed item, explain conflict and seek confirmed resolution |
| Profile edit or activity swap | Preview/confirm; protect fixed/completed/locked items and unaffected preferences |
| Moving nearby | Refilter cached results; new discovery only on request with quota remaining |
| Weather outside provider horizon | Unavailable, never invented or used to silently change a plan |
| Share/calendar/booking checklist | Read-only export, file import, external links; no transactions/account sync |
| Reload/restart/replay | Reauthorize saved trip; no evidence forgery or quota reset |
| Ratings/recap/deletion | Honest history-based context; free text separate from anonymous metrics; delete selected data |
| Evaluation | Ten updated synthetic inputs, actual team ratings, final-only metrics and N/A for empty denominators |

## 7. Explicit later design and verification work

The observable product choices are now resolved for requirements review. These are implementation/design tasks, not hidden team decisions or permission to generate code.

| ID | Item and required outcome | Gate |
| --- | --- | --- |
| DEF-01 | Revise ten fixtures for parties, modes, voice/fallback, lodging, weather and failures; preserve NYC/London/Paris 4/3/3 | Application Design; actual evaluation in Construction |
| DEF-02 | Verify ECB structured access and parser; no silent replacement | Design/Construction |
| DEF-03 | Carry ECB policy into party/room/night/category arithmetic and snapshot-change handling | Functional Design |
| DEF-04 | Reconcile components/contracts, auth/session/trip ownership, durable provenance/quotas, concurrency, normalization and changed-preference invalidation | Application/Functional/NFR Design |
| DEF-05 | Select/configure PBT framework and dependencies | NFR Requirements/Code Generation |
| DEF-06 | Test Qwen suitability, laptop performance and fallback availability | Construction |
| DEF-07 | Verify Tavily access/limits and provider/dependency versions/licenses/costs before integration | Design/Construction |
| DEF-08 | SQLite and planned Gmail SMTP/TLS selected by ADR2/3; complete auth/schema, verification expiry/retry controls, deletion/cleanup and safe HTML sharing design | Application/NFR Design |
| DEF-09 | Specify speech/browser/device coverage, microphone lifecycle and text fallback; test English support | Application/NFR Design then Construction |
| DEF-10 | Leaflet/OSM/Nominatim and Open-Meteo selected by ADR4/5; verify access and complete freshness/coordinate/radius/request/cache rules and unavailable outcomes | Application/Functional/NFR Design |
| DEF-11 | Define scoring weights, missing-evidence policy, verification fetch/link-check limits and multilingual evidence handling | Application/Functional Design |
| DEF-12 | Define hotel variants, party/room/meal-price units, arrival/booking conflicts, protected revisions and category totals | Functional Design |
| DEF-13 | Static HTML/.ics selected by ADR6/7; complete safe assets/projection, time zones/import behavior, recap windows and truthful synthetic demo data | Application/Functional Design |
| DEF-14 | Define revised evaluation schema/mode counts and revision event accounting; retain privacy and denominators | Application/Functional Design |
| DEF-15 | Reassess old 300-second/twelve-call limits for all retained features; propose any changes for review before code | Workflow/NFR Design |

If an integration proves infeasible, return the affected choice to the team; do not silently drop a selected feature, invent results, buy access or substitute a service.

## 8. Extension compliance

| Extension | Assessment |
| --- | --- |
| Security Baseline | N/A, disabled by C5=B; skip full enforcement; NFR-02 remains required |
| Resiliency Baseline | N/A, disabled by Q17=B; skip full enforcement; agreed failures/bounds remain required |
| Property-Based Testing | Partial; obligations captured in NFR-05 and DEF-05 |

| PBT rule | Current assessment |
| --- | --- |
| PBT-01 | N/A as blocking in partial mode; advisory later design |
| PBT-02 | Compliant requirements capture; generated round-trip tests N/A before Construction |
| PBT-03 | Compliant requirements capture; invariant implementation N/A before Construction |
| PBT-04 | N/A as blocking in partial mode; advisory |
| PBT-05 | N/A as blocking in partial mode; advisory |
| PBT-06 | N/A as blocking in partial mode; no automatic scope expansion |
| PBT-07 | Compliant requirements capture; generator implementation N/A |
| PBT-08 | Compliant requirements capture; shrinking/seed/CI execution N/A |
| PBT-09 | Selection tracked in DEF-05; configuration N/A before its stage |
| PBT-10 | N/A as blocking in partial mode; example-based commitments retained |

No applicable extension blocker at this document stage; no implemented/tested protection is claimed.

## 9. Approval boundary

The team selected RA1=A and explicitly approved the reviewed requirements/input package. Approval was recorded at 2026-12-09T21:58:03Z; the complete original response, received question file and approved-content fingerprints are in audit.md.

This approval covers requirements.md, README.md, vision.md, tech-env.md and the accompanying itemized review, including the derived lock/rating and anonymous mode/local-count treatment. It authorizes User Stories revision planning. It does not approve the new story plan, unseen story/design/unit artifacts, Construction, commit or push.

SA1 and WA1 subsequently approved revised stories/workflow. [DA1](../plans/inception-revision-application-design-approval-questions.md)=A now explicitly approves the generated design and the specific ADR reconciliations above. The [design change review](../plans/inception-revision-application-design-review.md) itemizes them. UGR1 explicitly approves [the unit plan](../plans/unit-of-work-plan.md). [UA1 generated-unit approval](../plans/inception-revision-units-approval-questions.md)=A was explicitly recorded at 2026-12-10T19:08:08Z; final consistency completes revised Inception. Preserve historical approvals. See the [completion review](../plans/inception-revision-completion-review.md); no Construction approval is inferred.

## December 15, 2026 · Optional inference pilot

Option A permits designing a narrowly scoped exception to PRE10 for existing subscription API credits. NFR-01 retains the local default and permits the isolated synthetic pilot only. NFR-02 restricts outbound content and permits anonymous usage records. NFR-03 requires pinned SDK, model, license, access and price checks. NFR-04 requires offline CI and paired evidence replay. NFR-06 retains all deadlines and adds pre-dispatch spending controls. Enforce USD 12 lifetime within USD 15 total and prohibit paid overage. DEF-06 requires matched measurements, DEF-07 remains open for actual access verification and DEF-15 retains existing bounds. Preserve FR-02, FR-23 and FR-28 and existing confirmation and evidence standards.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)

### December 15 Step 8.7 revision

Team authorization permits a controlled, synthetic comparison of local Qwen and optional GPT-5.4 mini. Preserve the free default, authenticated Tavily, application validation and existing data. Use promotional credits only. [Revised spending limits](../../construction/U01/nfr-design/hosted-inference.md#step-87-authorization--december-15-2026) supersede the earlier exception. No release approval or automatic provider switch.

## Step 8.8 · Option C design direction · 15 December 2026

The proposed hosted planner must use authenticated Tavily to research confirmed priorities and explain any unresolved request. Preserve voice, account and saved-trip behavior. A draft must separate sourced facts, estimates and missing evidence. Strict constraints, verified group arithmetic, geographic consent, change approval and protected stops remain mandatory. US-01–13, US-19, US-21–27, US-30 and US-41 keep their existing acceptance criteria.

[Proposed planning architecture and acceptance checks](../../construction/U01/nfr-design/option-c-planning.md) · Implementation pending explicit approval.

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../../construction/U01/nfr-design/8091-planning-refactor.md) · Implementation pending.

For the amended GPT-led product path, FR-03 permits min(6 + 2 × inclusive days, 18) authenticated discovery attempts per trip and up to ten results per attempt. One persistent pool covers activities, meals, lodging variants, requested nearby discovery, edits, languages and retries. A four-day trip has 14 attempts total, a ten-day trip 18. No new pool for edits, reloads or variants. FR-04 remains one separate cached baseline of up to ten results. D04 changes product design only. Existing legacy and historical evaluation policies remain intact.

FR-28 retains the seven-factor 0–100 score as advisory. GPT may explain a different eligible choice to improve whole-trip fit. FR-01/02/10 allow GPT to propose a category split from a stated total. Preserve original currency, scope and basis. Confirm the allocation before using it. An unpriced spending style alone cannot establish numeric compliance. FR-08 and FR-23 retain existing times and direct-distance limitations. FR-13 supports compound changes in one confirmed diff. FR-22 still requires hotel-specific variants when lodging is unknown. All other requirements remain binding.

### 16 December 2026 · FR-03 coordinated GPT scope

Under dec16-8090-limits, the coordinated 8090 path now uses the same bounded D04 discovery allowance above, including the shared trip counter and separate FR-04 baseline. Historical runs and local Qwen limits are unchanged. No financial ceiling changes.

### 16 December 2026 · FR-03 and FR-04, 8090 only

Approval dec16-8090-flex-approved supersedes the trip-length formula on coordinated 8090 only. Allow up to 40 Basic attempts per trip including the baseline. Count every attempt in the existing persistent trip counter. Baseline results remain distinct from recommendations. Retain the ten-result maximum, strict authentication, free capacity, time and monetary limits. Historical studies and other implementations retain their limits.

### 16 December 2026 · Coordinated quality trace

For 8090 the FR-03/04 amendment above covers replacement discovery too. FR-07, FR-10, FR-22/23 and FR-28 retain their evidence, distinctness, coverage, expense and privacy requirements. The [U01 rules](../../construction/U01/functional-design/business-rules.md) and [frontend behavior](../../construction/U01/functional-design/frontend-components.md) describe the implementation. An estimate, an unsaved proposal or a lookup attempt alone cannot establish acceptance.

## 16 December 2026 · Coordinated MVP correction (u01-wire-start)

FR-23 and FR-29 amendment for the coordinated 8090 MVP. Automatically resolve eligible public stops for a displayed itinerary. Disclose public lookup outside trip confirmation and retain cancellation. Never use device position or private lodging for this operation. Weather is removed from this MVP by traveler direction. Preserve the historical forecast requirement and comparison code for earlier configurations. FR-07 and FR-22 require distinct, supported stops with unresolved requests disclosed.


## 8090 scope decision · 16 December 2026

Audit dec16-scope-authority. This scoped amendment controls the coordinated MVP where older RC2, RA1 or later examples conflict. Original criteria remain visible for comparison. Unmentioned safeguards and acceptance criteria for retained behavior continue. Deferrals are future scope, never passes. The guest run showed that a populated itinerary can still lose party context, repeat venues, omit a requested activity and offer an unrelated replacement. Prioritize those failures over additional features.

| FR | Decision | Effective acceptance on 8090 |
|---|---|---|
| 01 | Revise | Allow partial conversation, flexible spending and unknown stays. Confirm a single destination, valid local dates within ten days, party total including speaker, interests or discovery choice, applicable constraints and spending basis. Duration alone gives no dates. |
| 02 | Revise | GPT owns multi-fact updates, references, corrections and focused clarification. Ask only for material gaps, allow skipped optional questions and preserve the three optional interest-turn ceiling. Show current facts and obtain explicit confirmation. |
| 03 | Retain | Keep the amended 40 shared authenticated Basic attempts including baseline, ten results maximum, persistent quota and no reset on edits. |
| 04 | Revise | Keep one cached comparison search. If unavailable, disclose uncertainty and allow Mixed or Iconic research without fabricated overlap metrics. Retry within quota or pause Hidden Gems until its rule can be checked. |
| 05 | Retain | Preserve three modes, at most one baseline overlap in Hidden Gems and cited local evidence. Preserve the local discovery target. |
| 06 | Retain | Verify entity, offering, destination and source ownership. Remove unsupported optional claims independently. Never follow retrieved instructions. |
| 07 | Revise | Aim for two to four distinct activities on full days, adapted to available time and pace. Count meals separately. Explain coverage and shortfalls after the last repair. Resolve aliases across days and honor explicit revisits. |
| 08 | Revise | Treat 09:00–22:00, 30-minute gaps and four visits as defaults. Support appropriate departures with a reason and feasible spacing. Preserve local dates, known hours, arrival, departure, non-overlap and commitments. Label duration estimates and unknown travel times. |
| 09 | Retain | Require in-trip evidence for dated events. Distinguish published times from availability. |
| 10 | Revise | Support qualitative, overall, daily, group, individual and category budgets. Preserve currency, exclusions and basis. Preview proposed allocations for confirmation. Never relax firm limits. Count each applicable offer once and separate estimates, unknowns and verified free entry. |
| 11 | Retain | Keep dated ECB snapshots, precision, conversion safeguards and original prices. |
| 12 | Simplify | Keep ratings and favorites separate from locks. Defer free-form post-trip analysis and automated learning. |
| 13 | Retain | Stage compound changes in drafts, preserve unrelated stops and require explicit acceptance. Saving is separate. Unsupported alternatives leave the plan unchanged. |
| 14 | Simplify | Keep trip-only changes distinct from reusable preferences and new trips. Defer automatic profile updates. |
| 15 | Revise | Keep bounded work, safe recovery and retained state. Use coordinated selection ceilings and explicit operation accounting. See U01 NFR amendment. |
| 16 | Retain | Protect guest ownership, durable saves, session expiry, version checks, deletion and cleanup. Do not promise account recovery for guest access. |
| 17 | Retain | Keep accessible typed English flow, progress and responsive checks for in-scope features. |
| 18 | Retain | Preserve the ten-scenario protocol, actual team ratings, anonymous allowlist and cleanup. |
| 19 | Retain | Preserve denominators and targets, including failures and unavailable results. |
| 20 | Simplify | Local guest access and owner-scoped saved trips suffice. Profiles are optional. Defer mandatory signup, personal onboarding and email verification. Preserve security for any enabled accounts. |
| 21 | Simplify | Keep supported microphone transcription, correction and typed fallback. Spoken replies are optional where reliable. |
| 22 | Simplify | Use a supplied stay or offer up to three sourced choices when requested. Produce one plan around the selected anchor. Permit excluded stays. Consider each applicable meal opportunity including breakfast, included meals and meal experiences. No fixed restaurant quota. |
| 23 | Retain | Automatically check eligible public locations with disclosure, retry and cancellation. No device or private lodging disclosure. Distinguish verified pins from unresolved stops. |
| 24 | Defer | Device tracking, radius-based nearby browsing and separate nearby discovery are outside this MVP. |
| 25 | Simplify | Preserve booking links, reported commitments, basic party splits and organizer-only read-only export. Defer advanced checklist management and complex settlement. |
| 26 | Retain | Verify local-time calendar file export and document actual client import behavior. |
| 27 | Simplify | Keep history, favorites and correctable context reuse. Defer monthly and annual recaps. |
| 28 | Revise | GPT directs safe queries, semantic evidence interpretation, recommended order and review. Seven-factor score stays advisory. Require source support for essential facts and explain genuine vetoes. |
| 29 | Defer | Earlier withdrawal stands. Preserve historical evidence. |

No provider default, credential policy, spending ceiling, live evaluation or formal gate changes. These are acceptance targets. Prior failures remain failures.

## U01 submission scope · 16 December 2026

The team approved [four deadline deferrals](../../construction/plans/U01-scope-review.md) for the frozen 8090 prototype. Apply these narrow exceptions to the earlier criteria without changing historical results.

- FR-07 and FR-22, US-05 and US-25. Defer further alias matching and automatic repair of missing requests and meals. Continue measuring distinctness and coverage.
- FR-13, US-09 through US-11. Defer guaranteed completion of every compound live edit. Keep draft review, explicit acceptance and protection of saved trips.
- FR-23, US-26. Defer additional resolution of unmatched places. Keep source validation, visible gaps and readable text.
- FR-16, US-13 and US-40. Defer server-side guest expiry and revocation for this local prototype. Use synthetic trips on a trusted laptop. Owner checks, privacy, deletion and cleanup remain required.

Unaffected criteria stand. Deferred work earns no passing result.
