# Unit of Work Story Map

Status: **Revised Inception complete.** UA1=A recorded 2026-12-10T19:08:08Z; final consistency checkpoint recorded 2026-12-10T19:13:11Z. Construction NOT STARTED. Generated under UGR1=A approval recorded 2026-12-10T18:49:43Z; no implementation or runtime-test success is claimed.

## Mapping rules

Every one of the 41 approved stories is assigned exactly once to **U01 — Cultural Travel Planner**, retaining the nine existing journey groups. Full acceptance text remains authoritative in [stories.md](../user-stories/stories.md); all 176 labeled criteria are referenced below without alteration.

The primary module carries central technical responsibility; contributors support the outcome, potentially through transitive calls. They do not imply new direct dependencies, additional units or named teammate assignments. All calls remain constrained by [unit-of-work-dependency.md](unit-of-work-dependency.md). Shared ownership is retained from UG1=A and UGR1=A.

The primary/contributor allocations are generated detail within the approved plan and are explicitly approved through UA1. They build on DA1 component/service coverage, including supporting model, evidence, repository and session responsibilities. All fourteen modules contribute. Persona/role associations remain those in the authoritative story file.

## 1. Create an account and reusable profile

| Story / outcome | Unit | Primary; contributors | Existing requirements | Existing criteria | Later verification focus |
| --- | --- | --- | --- | --- | --- |
| US-18 — Create and verify an account | U01 | C10; C01, C08, C14 | FR-20, NFR-02 | US-18.AC1 through US-18.AC4 (4) | Real permitted Gmail delivery; valid/expired/incorrect codes; secret exclusion and honest delivery failure. |
| US-19 — Sign in to my own saved data | U01 | C10; C01, C08, C14 | FR-20, FR-16, NFR-02 | US-19.AC1 through US-19.AC4 (4) | Verified sign-in, invalid credentials, cross-owner denial and reauthorization after expiry/restart. |
| US-20 — Save a reusable profile | U01 | C11; C01, C02, C14 | FR-20, FR-02, NFR-02 | US-20.AC1 through US-20.AC4 (4) | Required/optional profile fields, explicit none/declined values, owner scope and limited correctable context. |

## 2. Describe and confirm the trip

| Story / outcome | Unit | Primary; contributors | Existing requirements | Existing criteria | Later verification focus |
| --- | --- | --- | --- | --- | --- |
| US-01 — Confirm valid trip facts | U01 | C02; C01, C03, C08, C11, C14 | FR-01, FR-10, NFR-02 | US-01.AC1 through US-01.AC5 (5) | One-city/1–10-day and party/category bounds, required fields and explicit valid-summary confirmation. |
| US-02 — Confirm an adaptive preference conversation | U01 | C03; C01, C02, C04, C08, C11, C14 | FR-02, FR-27, NFR-02 | US-02.AC1 through US-02.AC5 (5) | Adaptive follow-ups, supplied/inferred distinctions, optional-turn cap and confirmation before generation. |
| US-21 — Use an English spoken interview with text fallback | U01 | C01; C03, C04, C08 | FR-21, FR-02, FR-17, NFR-02, NFR-04 | US-21.AC1 through US-21.AC5 (5) | Notice/permission, editable transcripts, turn-taking replies, unavailable/denied speech and typing fallback; no retained raw audio. |

## 3. Discover and assess recommendations

| Story / outcome | Unit | Primary; contributors | Existing requirements | Existing criteria | Later verification focus |
| --- | --- | --- | --- | --- | --- |
| US-22 — Get discovery within a clear shared allowance | U01 | C03; C01, C05, C08, C14 | FR-03, FR-04, FR-28, FR-15, NFR-02, NFR-06 | US-22.AC1 through US-22.AC6 (6) | Shared attempt reservations, separate cached baseline, variants/retries/languages/nearby reuse and no reset on recovery. |
| US-03 — Choose an evidenced local or iconic balance | U01 | C05; C01, C03, C04, C07, C08, C14 | FR-04, FR-05, FR-28, NFR-02 | US-03.AC1 through US-03.AC4 (4) | Hidden/Mixed/Iconic rules, cited locality evidence, normalized baseline overlap and honest shortfalls. |
| US-23 — Understand evidence-based fit and freshness | U01 | C05; C01, C03, C04, C07, C14 | FR-28, FR-09, FR-05, FR-06, NFR-02 | US-23.AC1 through US-23.AC6 (6) | Discovery versus verification, seven-factor evidence-based fit, fresh/dated claims, strict constraints and unsupported claims omitted/labeled. |
| US-04 — Inspect trustworthy source references | U01 | C05; C01, C03, C07, C08, C14 | FR-06, FR-09, FR-28, NFR-02 | US-04.AC1 through US-04.AC5 (5) | Working/original-language source references, forged/cross-owner IDs, citation ownership and safe permitted link checks. |

## 4. Compare costs, alternatives and daily plans

| Story / outcome | Unit | Primary; contributors | Existing requirements | Existing criteria | Later verification focus |
| --- | --- | --- | --- | --- | --- |
| US-07 — Understand category budgets and party costs | U01 | C06; C01, C02, C03, C07, C14 | FR-10, FR-22, FR-25 | US-07.AC1 through US-07.AC5 (5) | Per-person/category/party totals, room/night basis, unknown exclusions, selected-variant costs and no silent category transfer. |
| US-41 — Understand dated currency comparisons | U01 | C06; C01, C02, C03, C07, C14 | FR-11, FR-10, FR-13, NFR-06 | US-41.AC1 through US-41.AC6 (6) | Dated ECB snapshot/direction, UTC freshness, original currency/estimates, decimal comparisons and missing-conversion pause. |
| US-24 — Choose a lodging-based itinerary | U01 | C03; C01, C04, C05, C06, C07, C08, C14 | FR-22, FR-03, FR-04, FR-10 | US-24.AC1 through US-24.AC4 (4) | Booked anchor versus up to three hotel-based variants, shared allowance, honest availability and exactly one accepted plan. |
| US-25 — Review suitable dining suggestions | U01 | C03; C01, C02, C04, C05, C06, C07, C14 | FR-22, FR-10, FR-07, FR-08, FR-06 | US-25.AC1 through US-25.AC4 (4) | Separate dining suggestions, evidence-backed strict diet/accessibility, available detail and food-budget uncertainty. |
| US-05 — Review a clear daily plan and its gaps | U01 | C01; C03, C06, C07, C14 | FR-07, FR-17, FR-22 | US-05.AC1 through US-05.AC4 (4) | Complete readable days and source/cost/uncertainty fields; activity/dining/lodging distinctions and fewer/zero honest results. |
| US-06 — Review a feasible destination-local schedule | U01 | C07; C01, C02, C03, C05, C06, C14 | FR-08, FR-09 | US-06.AC1 through US-06.AC6 (6) | Destination-local intervals, hours/duration labels, event dates, buffers, arrival/departure and fixed commitments. |

## 5. Use the plan during the trip

| Story / outcome | Unit | Primary; contributors | Existing requirements | Existing criteria | Later verification focus |
| --- | --- | --- | --- | --- | --- |
| US-14 — Use the responsive English flow accessibly | U01 | C01; C03, C10, C11, C12, C13 | FR-17, FR-21, NFR-04 | US-14.AC1 through US-14.AC4 (4) | Responsive English presentation, keyboard/focus/labels, visible states and useful fallbacks across reviewed browsers. |
| US-26 — Inspect the trip on a map | U01 | C01; C03, C07, C12, C14 | FR-23, FR-22, NFR-02 | US-26.AC1 through US-26.AC4 (4) | Sourced/labeled map markers, unavailable coordinates, provider attribution, safe public-place lookup and list fallback. |
| US-27 — See sourced weather in my preferred temperature unit | U01 | C12; C01, C03 | FR-29, FR-13 | US-27.AC1 through US-27.AC4 (4) | Source/time/date-covered Open-Meteo weather, Celsius/Fahrenheit and honest out-of-range/unavailable states. |
| US-28 — Explore nearby cached recommendations | U01 | C12; C01, C03, C07, C08, C14 | FR-24, FR-03, NFR-02 | US-28.AC1 through US-28.AC5 (5) | Permission/manual location, default/adjustable radius, cached filtering, uncertainty and no hidden new searches. |
| US-29 — Deliberately discover additional nearby options | U01 | C03; C01, C05, C07, C08, C12, C14 | FR-24, FR-03, FR-13, NFR-06 | US-29.AC1 through US-29.AC4 (4) | Deliberate nearby discovery spends remaining allowance; no automatic new search or accepted-plan mutation. |

## 6. Give ratings, confirm changes and recover

| Story / outcome | Unit | Primary; contributors | Existing requirements | Existing criteria | Later verification focus |
| --- | --- | --- | --- | --- | --- |
| US-08 — Rate an activity without changing the plan | U01 | C03; C01, C09, C14 | FR-12, FR-13, NFR-02 | US-08.AC1 through US-08.AC3 (3) | One-to-five stars, latest rating, no immediate replacement and separate explicit lock meaning. |
| US-30 — Protect accepted activities from changes | U01 | C03; C01, C07, C14 | FR-13, FR-12, FR-08, FR-25 | US-30.AC1 through US-30.AC4 (4) | Independent locks, booked/completed protection, clear conflicts and preserved unaffected content. |
| US-09 — Confirm a targeted itinerary change | U01 | C03; C01, C04, C05, C06, C07, C08, C14 | FR-13, FR-03, FR-04, FR-06, FR-14, NFR-06 | US-09.AC1 through US-09.AC5 (5) | Previewed scope/difference, confirmation/version guards, protected content and preserved shared allowance/preferences. |
| US-10 — Understand an unavailable replacement | U01 | C03; C01, C05, C07, C14 | FR-13, FR-03, FR-07 | US-10.AC1 through US-10.AC3 (3) | Unavailable/exhausted replacements retain the accepted plan and explain limits without invention. |
| US-11 — Choose where preference changes apply | U01 | C03; C01, C02, C07, C11, C14 | FR-14, FR-13 | US-11.AC1 through US-11.AC4 (4) | Current-trip versus lasting-profile scope, explicit confirmation/invalidation and unaffected data preserved. |
| US-35 — Start a genuinely new trip while keeping history | U01 | C03; C01, C02, C08, C14 | FR-14, FR-16, FR-03, FR-04, FR-01, FR-02, NFR-02 | US-35.AC1 through US-35.AC4 (4) | Confirmed new-trip boundary, independent new controls and preserved authorized prior history. |
| US-12 — Recover safely from bounded failures | U01 | C03; C01, C04, C05, C06, C07, C08, C12, C14 | FR-15, FR-04, FR-17, NFR-02, NFR-06 | US-12.AC1 through US-12.AC5 (5) | Finite attempts/deadlines, untrusted outputs, concurrency/replays, failures and preserved accepted state/consumed quota. |
| US-13 — Resume authorized saved trips and evidence | U01 | C08; C01, C03, C05, C07, C10, C14 | FR-16, FR-06, FR-15, NFR-02, NFR-03, NFR-06 | US-13.AC1 through US-13.AC5 (5) | Temporary expiry/restart versus durable state, owner/source reauthorization, historical evidence and no browser authority. |

## 7. Track arrangements and share or export

| Story / outcome | Unit | Primary; contributors | Existing requirements | Existing criteria | Later verification focus |
| --- | --- | --- | --- | --- | --- |
| US-31 — Track my own bookings using external links | U01 | C03; C01, C06, C07, C14 | FR-25, FR-13, FR-10, NFR-02 | US-31.AC1 through US-31.AC3 (3) | External booking links, traveler-reported checklist and arithmetic shares; no reservation/payment claims. |
| US-32 — Share an intentionally read-only trip | U01 | C13; C01, C03, C07, C14 | FR-25, FR-10, NFR-02 | US-32.AC1 through US-32.AC4 (4) | Static styled HTML allowlist, preserved evidence/estimate labels, no scripts/private state and non-revocable distributed copies. |
| US-33 — Read a shared plan without editing access | U01 | C13; C01, C03, C07 | FR-25, NFR-02 | US-33.AC1 through US-33.AC3 (3) | Recipient opens a read-only snapshot, with useful labels/links and no editing or account authority. |
| US-34 — Download a calendar file for my accepted plan | U01 | C13; C01, C03, C07, C14 | FR-26, NFR-02, NFR-04 | US-34.AC1 through US-34.AC4 (4) | Accepted-version .ics, destination zones, sourced/estimated event detail and reviewed duplicate-import behavior. |

## 8. Keep useful history and control retention

| Story / outcome | Unit | Primary; contributors | Existing requirements | Existing criteria | Later verification focus |
| --- | --- | --- | --- | --- | --- |
| US-36 — Save favorites for later planning | U01 | C11; C01, C02, C03, C14 | FR-12, FR-27, FR-16, NFR-02 | US-36.AC1 through US-36.AC3 (3) | Owner-scoped favorites, deliberate changes and correctable future preference context. |
| US-37 — Give private post-trip feedback | U01 | C11; C01, C02, C14 | FR-12, FR-27, FR-16, NFR-02 | US-37.AC1 through US-37.AC4 (4) | Private post-trip feedback, bounded owner use, no training/live telemetry and exclusion from anonymous exports. |
| US-38 — Revisit history and use it as correctable context | U01 | C11; C01, C02, C03, C08, C14 | FR-27, FR-16, FR-02, NFR-02 | US-38.AC1 through US-38.AC4 (4) | Authorized history, relevant correctable context and preservation across new trips/recovery. |
| US-39 — View truthful monthly and yearly recaps | U01 | C11; C01, C14 | FR-27, NFR-02 | US-39.AC1 through US-39.AC3 (3) | Recap windows with real stored history, empty states, privacy and explicitly labeled synthetic demo fixtures. |
| US-40 — Delete my account and retained data | U01 | C10; C01, C08, C14 | FR-20, FR-16, FR-27, NFR-02 | US-40.AC1 through US-40.AC4 (4) | Owner-confirmed deletion, revoked access, erasure scope and no late-request resurrection. |

## 9. Evaluate the product as a team

| Story / outcome | Unit | Primary; contributors | Existing requirements | Existing criteria | Later verification focus |
| --- | --- | --- | --- | --- | --- |
| US-15 — Record an anonymous team evaluation round | U01 | C09; C01, C03, C05, C07, C14 | FR-18, NFR-02, NFR-04 | US-15.AC1 through US-15.AC4 (4) | Ten-profile team round, accepted final snapshot, exact anonymous allowlist, latest stars and final-once publication. |
| US-16 — Calculate reproducible final-itinerary KPIs | U01 | C09; C03, C05, C14 | FR-19, FR-18, NFR-04 | US-16.AC1 through US-16.AC6 (6) | Rated/all-activity/test-itinerary denominators, per-mode locality/baseline, link outcomes, failed revisions and N/A. |
| US-17 — Remove evaluation and demo data after the demo | U01 | C14; C08, C09, C10 | FR-18, FR-16, FR-27, NFR-02 | US-17.AC1 through US-17.AC3 (3) | Actual demo-end deletion of private stores and ratings output, ignored/uncommitted data and honest cleanup verification. |


## 10. Functional-requirement coverage

The following is derived from the Requirements field of each approved story. All 29 FRs belong to U01. These references do not create duplicate story assignments or change scope.

| Requirement | Unit | Approved story coverage |
| --- | --- | --- |
| FR-01 | U01 | US-01, US-35 |
| FR-02 | U01 | US-02, US-20, US-21, US-35, US-38 |
| FR-03 | U01 | US-09, US-10, US-22, US-24, US-28, US-29, US-35 |
| FR-04 | U01 | US-03, US-09, US-12, US-22, US-24, US-35 |
| FR-05 | U01 | US-03, US-23 |
| FR-06 | U01 | US-04, US-09, US-13, US-23, US-25 |
| FR-07 | U01 | US-05, US-10, US-25 |
| FR-08 | U01 | US-06, US-25, US-30 |
| FR-09 | U01 | US-04, US-06, US-23 |
| FR-10 | U01 | US-01, US-07, US-24, US-25, US-31, US-32, US-41 |
| FR-11 | U01 | US-41 |
| FR-12 | U01 | US-08, US-30, US-36, US-37 |
| FR-13 | U01 | US-08, US-09, US-10, US-11, US-27, US-29, US-30, US-31, US-41 |
| FR-14 | U01 | US-09, US-11, US-35 |
| FR-15 | U01 | US-12, US-13, US-22 |
| FR-16 | U01 | US-13, US-17, US-19, US-35, US-36, US-37, US-38, US-40 |
| FR-17 | U01 | US-05, US-12, US-14, US-21 |
| FR-18 | U01 | US-15, US-16, US-17 |
| FR-19 | U01 | US-16 |
| FR-20 | U01 | US-18, US-19, US-20, US-40 |
| FR-21 | U01 | US-14, US-21 |
| FR-22 | U01 | US-05, US-07, US-24, US-25, US-26 |
| FR-23 | U01 | US-26 |
| FR-24 | U01 | US-28, US-29 |
| FR-25 | U01 | US-07, US-30, US-31, US-32, US-33 |
| FR-26 | U01 | US-34 |
| FR-27 | U01 | US-02, US-17, US-36, US-37, US-38, US-39, US-40 |
| FR-28 | U01 | US-03, US-04, US-22, US-23 |
| FR-29 | U01 | US-27 |

## 11. Non-functional obligations

All six NFRs remain U01 obligations. Test paths are future locations approved in UGR1, not existing implementation or measured success.

| NFR | Responsible areas in U01 | Later evidence and verification location |
| --- | --- | --- |
| NFR-01 Local runtime/model | C01/C03/C04 and selected integration/repository adapters | Actual Qwen quality/latency/memory and fallback hardware, permitted provider setup and reproducible local startup; tests/integration/ plus actual team runs |
| NFR-02 Account/evidence/privacy | All modules; especially C05/C07/C08/C09/C10/C13/C14 | Owner/forgery/injection/secret/transport checks, source validation, deletion and export/record allowlists; tests/unit/, tests/api/, tests/integration/ and controlled browser checks |
| NFR-03 Maintainability/contracts | Shared contracts/configuration/startup and C01–C14 | Typed snake_case/ISO/decimal contracts, approved /api/v1/ meanings, finite errors, matrix permissions and dependency/license/version review |
| NFR-04 Meaningful verification | All 41 stories; pure C02/C06/C07/C09 plus integrations | All 176 criteria translated to meaningful checks; at least 80% line coverage target for deterministic preference/itinerary-validation modules; mocked API/boundary tests, deliberate live checks, every teammate run and fresh-laptop README setup |
| NFR-05 Partial PBT | Shared serialization; pure C02/C06/C07/C09 and storage/export transformations where applicable | tests/property/ and reusable fixtures/strategies; round-trips or justified lossy projections, invariants, shrinking, reproducible seeds and CI; framework remains DEF-05 |
| NFR-06 Bounds/performance | C03/C14 permits/versions; C01 waiting/errors; all bounded provider adapters | Deterministic concurrency/replay/failure cases and actual expanded-workload timing/memory; retain 300-second/twelve-model-call limits until a reviewed change |

Implementation coverage is not established by counting these references. Current structural coverage and future product verification are distinct. Disabled extension rules do not remove project-specific privacy and bounded-failure requirements.

## 12. All deferred tasks assigned within U01

The design contribution and remaining gate below are preserved from DA1. Module allocation makes ownership traceable; it does not claim that the remaining design or testing is complete.

| Item | Unit / contributing modules | DA1 design contribution | Remaining gate and evidence |
| --- | --- | --- | --- |
| DEF-01 | U01; C01, C03, C09 | Ten revised synthetic inputs and coverage below | Approved through DA1; actual evaluation during Construction |
| DEF-02 | U01; C03, C06, C14 | Retained ECB adapter/snapshot/error contracts | Actual download/parser and unavailable/freshness checks in Construction |
| DEF-03 | U01; C02, C03, C06, C07, C14 | Typed price basis/category/party boundaries and retained currency invariants | Functional Design: exact occupancy/night/party math and snapshot-change cases |
| DEF-04 | U01; C01–C14 and shared contracts | Fourteen components, typed ownership, temporary/durable state, receipts/proposals/version boundaries and normalization basis | Functional/NFR Design: exact schemas, input bounds, invalidation and transaction/recovery algorithms |
| DEF-05 | U01; C02, C06, C07, C09, C13, C14 transformations and shared contracts | Pure-function/serialization seams retained | NFR Requirements selects framework; Code Generation configures meaningful PBT |
| DEF-06 | U01; C01, C03, C04 | Planned model/fallback and bounded adapter unchanged | Actual quality/tool-format/memory/latency and hardware verification |
| DEF-07 | U01; C04, C05, C06, C10, C12, C14 and startup | Actual selected provider dependencies and known terms documented | Account/quota/cost/license/version access checks before dependent integration |
| DEF-08 | U01; C01, C08, C10, C11, C13, C14 | SQLite, planned Gmail/TLS, identity/repository/deletion boundaries and static share-copy limits | NFR Design: auth library/browser credentials, code TTL/attempt/resend limits, storage protection and real delivery/deletion checks |
| DEF-09 | U01; C01, C03, C04, C08 | English turn-taking, visible transcript, notice/microphone and typing boundary | Functional/NFR: exact limits/lifecycle and supported configurations; controlled browser tests |
| DEF-10 | U01; C01, C03, C07, C12, C14 | Selected map/geocoding/weather routes and separate non-discovery permits | Functional/NFR: radius/coordinate/freshness/request/cache limits and cross-laptop pacing; live access/coverage checks |
| DEF-11 | U01; C03, C04, C05, C07 | Discovery/claim-verification/scoring separation, retained seven factors and URL/evidence boundaries | Functional Design: weights, unknown evidence/freshness rules, fetch/redirect/byte/link-check limits |
| DEF-12 | U01; C01, C02, C03, C06, C07, C14 | Hotel variants, one accepted plan, typed units, protected confirmed differences and booking labels | Functional Design: detailed room/night/meal totals, arrival/fixed conflicts and accepted-change validation |
| DEF-13 | U01; C01, C03, C07, C11, C13, C14 | HTML/.ics formats, sanitized snapshots, correctable history and copy limits | Functional/NFR: asset policy, time-zone/calendar IDs/import duplicates, recap windows and tested clients |
| DEF-14 | U01; C03, C05, C09, C14 | Exact record-field boundary/denominators retained; C09 isolated from private storage; failed requests remain represented | Functional Design: revision event definition and crash-safe final-once publication without an identity crosswalk |
| DEF-15 | U01; C01, C03, C04, C05, C06, C10, C12, C14 | Old whole-operation/model bounds retained and new workload dependency flagged | NFR Design and actual Construction benchmarks; review material changes before dependent code |

## 13. Cross-story verification carried forward

| Boundary | Stories | Later check |
| --- | --- | --- |
| Account/profile to interview | US-18/19/20, US-01/02/21 | Verified owner context, minimal relevant preference use, editable inferred/transcribed facts and typing fallback; no secret/raw-audio model or history payload |
| Discovery/verification to accepted plan | US-22/03/23/04, US-24/25/05/06 | Shared durable discovery, separate cached baseline, distinct safe verification, grounded constraints, selected variant and honest sparse results |
| Costs and currency | US-07/41, US-24/25/31 | Correct original/basis/category/per-person/party values, pinned dated ECB estimates, unknown exclusions and missing-budget-conversion pause |
| Ratings/protections to revisions | US-08/30/09/10/11 | Ratings are separate from locks; preview/confirm changes, preserve unaffected/booked/completed items and keep consumed allowance on failure |
| Recovery/new trips/deletion | US-12/13/19/35/40 | Version/request receipts, reauthorization, history retention versus deliberate deletion, no quota reset and no stale resurrection |
| Map/weather/nearby | US-14/26/27/28/29 | Attribution, public-place/provider bounds, source/coordinate/weather uncertainty, permission/manual fallback and no automatic discovery |
| Booking/sharing/calendar | US-31/32/33/34 | No reservation/payment claims; sanitized accepted-version exports, read-only copies, honest copy limits and tested zone/import behavior |
| Favorites/feedback/history/recaps | US-36/37/38/39/40 | Private owner scope, correctable context, actual history/empty states, labeled demo fixtures and deletion |
| Final evaluation and cleanup | US-15/16/17 | Actual final-snapshot/latest-rating accounting, exact anonymous allowlist, correct denominators, real link outcomes and verified post-demo cleanup |

Anonymous evaluation retains only the approved random itinerary ID, activity/revision/baseline counts, link results, latest stars, attraction mode, qualifying-local count and anonymous activity indices where needed. No identity/session IDs, destination/dates/budgets, raw conversation/audio/location, source URLs/text or free-text feedback enters the ratings file. No durable profile-to-anonymous-ID crosswalk is added.

Use ten actual team evaluation cases with the approved NYC/London/Paris 4/3/3 inputs. Approval uses rated final activities; revision rate uses test itineraries; local discovery and source coverage use all final recommended activities in the applicable mode. Hidden gems retains its locality target; Mixed/Iconic report actual proportions. Failed/rejected revision requests remain accounted for under DEF-14. Empty denominators are N/A, and incomplete/failed rounds are reported honestly. Actual ratings/KPIs are still future work.

## 14. Coverage and final approval boundary

Coverage is 41 unique U01 story assignments, 176 existing criteria, all 29 FRs, six NFRs and fifteen DEF obligations. The approved component graph is unchanged. No named owner, new feature, provider success or passing application test is invented.

This map, the [unit definition](unit-of-work.md), [dependencies](unit-of-work-dependency.md) and [itemized review](../plans/inception-revision-units-review.md) received actual [UA1](../plans/inception-revision-units-approval-questions.md)=A generated-artifact approval separately from UGR1.

The [final consistency and handoff](../plans/inception-revision-completion-review.md) completes revised Inception; work stopped before Construction. The partial-PBT per-rule applicability is in the unit definition; Security/Resiliency remain disabled and skipped.

## December 15, 2026 · Optional inference pilot

Apply the pilot checks in the amended stories to U01 intake, discovery, scheduling, edits, failure and persistence. Map new tests to the original criteria in the implementation record. No user-facing paid tier.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../../construction/U01/nfr-design/8091-planning-refactor.md) · Implementation pending.

All 41 stories and 176 original criterion IDs stay in U01. The numbered Code Generation plan maps them to verification slices. D03 affects US-03/23, D04 US-22/29, D05 US-05/06, D06 US-02/07/41 and D07 US-26–29. US-09/10/11/13/30/35 span all turn states. No scope removal.
