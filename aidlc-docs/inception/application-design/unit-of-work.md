# Unit of Work — Cultural Travel Planner

Status: **Revised Inception complete.** UA1=A recorded 2026-12-10T19:08:08Z; final consistency checkpoint recorded 2026-12-10T19:13:11Z. Construction NOT STARTED. Generated under UGR1=A approval recorded 2026-12-10T18:49:43Z; no implementation or runtime-test success is claimed.

## 1. Unit definition

| Field | Definition |
| --- | --- |
| Unit | U01 — Cultural Travel Planner |
| Boundary | One local Python/FastAPI application, browser interface, fourteen internal modules, selected adapters/repositories and team evaluation support |
| Business outcome | Help a traveler or group organizer confirm preferences, discover sourced experiences, compare feasible plans and costs, control changes and reuse saved travel history |
| Story allocation | All US-01–US-41 assigned once to U01; all 176 existing acceptance criteria retained |
| Quality scope | FR-01–FR-29, NFR-01–NFR-06 and the remaining obligations of DEF-01–DEF-15 |
| Deployment | One loopback-bound application; Ollama and other providers are integration dependencies, not extra application units |
| Ownership | Shared team ownership retained from UG1=A and UGR1=A; work allocated in team meetings |
| Future workflow | One U01 Construction loop through the approved design/code gates, followed by whole-product Build and Test |
| Current approval | UGR1 plan and UA1 generated package approved; revised Inception complete; stopped before Construction |

This implements the approved [revised unit plan](../plans/unit-of-work-plan.md) and [Application Design](application-design.md). The November unit artifacts are archived verbatim in [audit.md](../../audit.md). Their old nine-module, five-day, activity-only and anonymous-session scope is superseded by the approved December design.

Fourteen modules provide internal work boundaries within U01. They do not create fourteen deployments, independently versioned services or mandatory named owners. P01 Recent Graduate, P02 Abroad Student, P03 Cultural Explorer, R01 Team Evaluator and R02 Read-only Recipient retain the meanings in [personas.md](../user-stories/personas.md).

## 2. Included product behavior

The complete authoritative behavior remains in [requirements](../requirements/requirements.md), [stories](../user-stories/stories.md) and the five approved design artifacts. The unit includes:

- Real accounts/email verification, reusable profiles, favorites, private post-trip feedback, saved trips/history and truthful monthly/yearly recaps. Durable data is owner-scoped; account deletion and post-demo cleanup are required.
- Adaptive English typed or conditional spoken interviews, editable recognized text, external-processing notice and typing fallback. Confirm required facts and inferred preferences; limit additional optional clarification to three turns.
- One destination and 1–10 days, solo or group planning. Preserve the three attraction modes, party size and distinct per-person whole-trip activity/lodging/food budgets; show comparable category and party totals with original currencies, ECB estimates and honest unknown price/basis labels.
- A shared discovery allowance of min(2 × trip days, 10) attempts, up to five results each, covering variants, dining/lodging, translated queries, deliberate nearby discovery, revisions and retries. The separate up-to-ten baseline runs once, is cached and reused; failed/empty baseline stops dependent generation.
- Retrieved original-language evidence, English explanations, deterministic source/owner checks and evidenced local discovery. Hidden gems permits at most one baseline-overlap activity; Mixed/Iconic retain their approved qualitative balance and measured proportions. Scores cannot override hard constraints.
- Up to three lodging-based alternatives when applicable, with one accepted plan; booked lodging is an anchor. Activities, dining and lodging remain separately typed. Target 2–4 distinct activities per day, report fewer/zero honestly and never invent recommendations, availability or prices.
- Destination-local scheduling between 09:00 and 22:00, no overlaps, thirty-minute buffers, known opening hours/event-date evidence and labeled unknown hours/estimated durations. Preserve arrival/departure and booked/protected commitments under the approved rules.
- One-to-five-star ratings, explicit locks, traveler-reported bookings/completion and confirmed revision previews. Ratings alone do not mutate the plan; accepted changes preserve unaffected preferences and protected items. A genuinely new trip is confirmed while retaining authorized history.
- Maps, sourced date-covered weather and nearby filtering with permission/manual fallback. Filtering cached candidates does not spend searches; new discovery requires a deliberate request within the existing allowance. No continuous location history is retained.
- External booking links/checklists and arithmetic cost splits, plus sanitized styled static HTML and .ics downloads. One organizer edits; recipients receive read-only copies. Downloaded/shared copies cannot be remotely revoked.
- Explicit team evaluation with the ten approved New York City/London/Paris synthetic inputs in the 4/3/3 distribution. Actual outcomes and latest ratings produce only allowlisted anonymous records and the approved KPI denominators; private feedback is separate.

Preserve the detailed bounded operations, trust rules and temporary/durable lifecycles in [methods](component-methods.md), [services](services.md), [dependencies](component-dependency.md) and [the consolidated design](application-design.md). No limit, provider, currency policy or product feature changes through this decomposition.

The product still excludes multi-city planning, social-media scraping, route optimization, background tracking, reservations/payments/transfers, live calendar-account synchronization and public/cloud deployment. The static sharing file is not a hosted collaboration service. Detailed implementation decisions remain at their named later gates; they are not permission to silently cut approved features.

## 3. Fourteen internal modules and code locations

The component IDs are the module IDs. The locations below were approved in UGR1; no directories or source files have been created.

| Module | Approved future location | Responsibility and boundary |
| --- | --- | --- |
| C01 Browser UI/API | src/travel_planner/web/, templates/, static/ within that package | Responsive English pages, accessible controls, conditional voice, map display and download actions; typed calls to C03/C10/C11 |
| C02 Preference rules | src/travel_planner/preferences.py | Pure profile/trip validation, supplied/inferred/confirmed distinctions and constraint rules |
| C03 Trip application services | src/travel_planner/coordinator.py plus src/travel_planner/application/ | Thin coordinating entry point and focused use-case functions for intake, discovery/variants, accepted selection, ratings, confirmed changes, recovery and export |
| C04 Model adapter | src/travel_planner/adapters/model.py | Planned Ollama/OpenAI-client proposals within approved bounds; no autonomous retrieval or accepted-state writes |
| C05 Discovery/evidence | src/travel_planner/adapters/search.py plus src/travel_planner/adapters/sources.py | Tavily permits, known-source verification and safe link checks; separate discovery from verification |
| C06 Currency/costs | src/travel_planner/currency/ | ECB acquisition separated from pure price-unit, category/party and conversion arithmetic |
| C07 Domain validation | src/travel_planner/validation/ | Pure provenance/locality, constraints, time/cost, protected-difference, geographic and safe-export checks |
| C08 Temporary sessions | src/travel_planner/sessions.py | Owner-bound transient context, working evidence/proposals and expiry; no durable quota reset |
| C09 Team evaluation | src/travel_planner/evaluation/ | Anonymous final-record projection, actual ratings, link-check orchestration and pure KPI calculations |
| C10 Identity | src/travel_planner/identity/ | Real account verification through planned Gmail, authentication/owner context and access revocation |
| C11 Profiles/history | src/travel_planner/profiles/ | Reusable profile, favorites, private feedback, saved history and truthful recap projections |
| C12 Location/weather | src/travel_planner/geography/ | Bounded known-place lookup, public geocode cache, supported weather and cached nearby filtering |
| C13 Exports | src/travel_planner/exports/ | Sanitized styled static HTML and .ics from a frozen accepted snapshot |
| C14 Repositories | src/travel_planner/repositories/ | Scoped SQLite account/profile/trip/evidence/quota/history/cache interfaces plus a separate anonymous evaluation-file adapter |

Shared support remains inside U01:

| Approved future location | Purpose |
| --- | --- |
| src/travel_planner/contracts.py | Neutral typed commands, contexts, proposals, views and records; no reverse imports from implementations |
| src/travel_planner/config.py | Runtime configuration; provider credentials remain outside Git/browser/model payloads |
| src/travel_planner/main.py | Startup/composition wiring; request-time calls still obey the module matrix |
| tests/unit/, tests/api/ | Meaningful pure-function and mocked HTTP/command checks |
| tests/integration/ | Routine boundary checks using fakes and separate deliberate live checks |
| tests/property/, tests/fixtures/ | Partial PBT and reusable synthetic/domain inputs; framework still deferred |
| config/ only if needed | Nonsecret configuration |
| Private runtime store location, settled under DEF-08 | SQLite/private data and journals excluded from Git before creation; no store created by Inception |
| ratings.jsonl at repository root | Separate anonymous team output; ignored, uncommitted and deleted after the demo |
| aidlc-docs/ | Workflow documentation only |
| examples/trip-validation/ | Existing standalone teaching example, preserved unchanged and separate from future planner implementation |

C03 retains a thin coordinator and focused application-use-case files. C05 separates discovery from known-source verification. C06 keeps ECB I/O away from pure arithmetic; C09 keeps pure metrics/projections away from C14 anonymous file I/O. Exact helper files, schemas, libraries and manifests are later design/code-plan work.

## 4. Ownership, authority and coordination

All modules have shared team ownership. Sophia's session-operator role does not assign all implementation or evaluation to her. Primary-module labels in [the story map](unit-of-work-story-map.md) identify technical responsibilities only; they are not teammate assignments or new workflow instances.

C10 establishes server-authenticated owner context. C08 holds temporary sessions/working material; C14 retains selected owner/trip/history/provenance/quota/version data. Source IDs and browser state cannot independently authorize access or restore quota. Each service/repository checks the applicable owner/trip/version at the actual boundary.

Cross-module changes to contracts, source authority, protected revisions, durable attempt reservations, deletion and anonymous evaluation must be coordinated. A new session, failed call or restart does not refund consumed discovery. Accepted content changes only after validation and confirmation/version checks; exact transactions and concurrency mechanics remain later Functional/NFR work.

Public geocode caches contain public-place information without traveler identity/location history. Private profile/feedback data does not enter read-only exports or anonymous metrics. These boundaries and the approved integration order are in [unit-of-work-dependency.md](unit-of-work-dependency.md).

## 5. Future verification and stage obligations

Keep the approved local stack and planned qwen3:4b through Ollama's OpenAI-compatible API/OpenAI Python client, with untested qwen3:8b fallback. SQLite, planned Gmail SMTP/TLS, Leaflet/OSM/Nominatim, Open-Meteo, Tavily, ECB and conditional browser speech retain their approved access/policy/failure constraints. No working account, live integration or model suitability is claimed.

Once separately authorized in the discussed new Construction chat, U01 proceeds through Functional Design, NFR Requirements, NFR Design, focused local Infrastructure Design and approved Code Generation planning/execution. Whole-product Build and Test follows. Exact schemas/algorithms and all fifteen DEF tasks remain assigned to their named stages in the story map.

Meaningful examples/API/integration checks and partial PBT accompany implementation. Retain the target of at least 80% line coverage for deterministic preference/itinerary-validation modules; run actual model/provider/browser checks and ten-profile team evaluations, recording honest failures and N/A denominators. Every teammate's actual run and a fresh-laptop README setup check remain final-assignment obligations. Documentation checks are not substitutes for those results.

Keep build/test records, updated input/requirement/story documents and final README aligned with what is actually implemented. After the later Build and Test phase, stop before Operations as required by the final assignment. No Construction or Operations work is performed here.

## 6. Extension applicability

Security Baseline and Resiliency Baseline remain disabled and skipped. Project-specific account/privacy/source/failure requirements still apply. Partial PBT is enforced later only for pure functions and serialization round-trips; other PBT rules remain advisory.

| Rule | Current Units result | Rationale / retained later work |
| --- | --- | --- |
| PBT-01 | N/A | Advisory; detailed property identification belongs to Functional Design |
| PBT-02 | N/A | No serialization implementation; retain round-trips and documented lossy projections for contracts/storage transformations/exports |
| PBT-03 | N/A | No pure implementation; retain preference, money, validation and anonymous-metric invariants |
| PBT-04 | N/A | Advisory; replay/idempotence still needs functional/example verification |
| PBT-05 | N/A | Advisory; no oracle implementation is created |
| PBT-06 | N/A | Advisory; no mandatory stateful/live-provider PBT is introduced |
| PBT-07 | N/A | Domain generators and reusable strategies are later test work |
| PBT-08 | N/A | Shrinking, seeds, reproducible failures and CI remain later obligations |
| PBT-09 | N/A | Framework selection/configuration remains DEF-05 at NFR/code gates |
| PBT-10 | N/A | Advisory; all 176 scenarios retain meaningful complementary example tests |

No applicable document-stage extension blocker. This is a planning/coverage assessment, not implementation or security certification.

## 7. Generated-artifact review

UGR1 approved the plan and organization; the separate actual UA1=A now approves this [unit definition](unit-of-work.md), [dependencies](unit-of-work-dependency.md), [story map](unit-of-work-story-map.md), allocations and disclosed status updates.

Final consistency is complete; see the [completion review](../plans/inception-revision-completion-review.md). Revised Inception is complete and work stopped before Construction. No code, runtime tests, setup, provider actions, new chat, commit or push.

## December 15, 2026 · Optional inference pilot

Keep the optional provider, credit accounting and evaluation harness in U01 Step 8. No new unit or deployment.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)
