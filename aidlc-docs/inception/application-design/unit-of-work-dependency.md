# Unit and Module Dependencies

Status: **Revised Inception complete.** UA1=A recorded 2026-12-10T19:08:08Z; final consistency checkpoint recorded 2026-12-10T19:13:11Z. Construction NOT STARTED. Generated under UGR1=A approval recorded 2026-12-10T18:49:43Z; no implementation or runtime-test success is claimed.

## 1. Application-unit matrix

| Unit → dependency | U01 |
| --- | --- |
| U01 — Cultural Travel Planner | — |

U01 is the entire local modular application and has no other application-unit dependency. The empty diagonal means no inter-unit self-edge; it does not erase the internal calls below. Fourteen modules, SQLite and external adapters do not become separate Construction units.

## 2. Approved internal-module matrix

X means the row module may call the column module's documented interface. The matrix reproduces [component-dependency.md](component-dependency.md) from DA1 exactly: fourteen modules and 25 direct permissions. Return values/data flow do not create extra reverse call permissions.

| Caller → dependency | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 | C09 | C10 | C11 | C12 | C13 | C14 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C01 | — | — | X | — | — | — | — | — | — | X | X | — | — | — |
| C02 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| C03 | — | X | — | X | X | X | X | X | X | — | X | X | X | X |
| C04 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| C05 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| C06 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| C07 | — | X | — | — | — | X | — | — | — | — | — | — | — | — |
| C08 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| C09 | — | — | — | — | X | — | — | — | — | — | — | — | — | X |
| C10 | — | — | — | — | — | — | — | X | — | — | — | — | — | X |
| C11 | — | X | — | — | — | — | — | — | — | — | — | — | — | X |
| C12 | — | — | — | — | — | — | X | — | — | — | — | — | — | X |
| C13 | — | — | — | — | — | — | X | — | — | — | — | — | — | — |
| C14 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |

The graph is acyclic. Shared contracts/configuration are neutral support code and do not import implementations. Startup may wire dependencies; ordinary requests still follow this matrix. C03 coordinates focused application services. Adapters and repositories never call the coordinator or browser layer.

Narrow permissions are mandatory:

- C07 calls C02 and only the pure part of C06; validation cannot acquire rates or perform other I/O.
- C09 accesses C05 for permitted link checks and only C14's anonymous evaluation-file interface. It cannot read private account/profile/trip repositories through that dependency.
- C10 uses C08/C14 account/session boundaries. C11 uses C02 and profile/history repositories. C12 uses C07 and only the non-personal public geocode cache.
- C13 uses C07 to validate a prepared export projection. It cannot query repositories or fetch arbitrary sources.
- C01 calls C03/C10/C11. C03 receives server-authenticated context from the HTTP boundary; this does not add a C03-to-C10 dependency.
- Shared types, return values and contributor labels in the story map are not permission to bypass owner/source/version checks or the call graph.

## 3. Contracts and handoffs

| Handoff | Modules / shared contract | Required boundary |
| --- | --- | --- |
| Identity to protected requests | C01 → C10; AuthContext, SessionRef; C10 → C08/C14 | Server-established verified identity; submitted owner IDs are not authentication; credentials/codes excluded from downstream model/search context |
| Profile to interview | C01 → C11/C03; C11 → C02/C14; ProfilePatch, PreferenceDraft | Use only relevant owner context; preserve supplied/inferred/confirmed and current-versus-lasting distinctions |
| Discovery reservation to provider call | C03 → C14/C05; RequestMeta, RetrievalPermit, EvidenceRecord | Reserve consumed discovery durably before issue; separate baseline/discovery/verification/link permits; failed work does not reset allowance |
| Proposal to accepted plan | C03 → C04/C06/C07/C08/C14; PlanVariant, ValidationContext, ItinerarySnapshot | Immutable server facts, evidence/constraints, one selected variant, explicit acceptance and expected version; model output cannot write accepted state |
| Rating or requested change | C01 → C03; RevisionPreview, protected-difference report | Ratings alone do not mutate the plan; confirm scoped changes and preserve unaffected/locked/booked/completed content |
| Saved-trip recovery | C01 → C10/C03; C03 → C08/C14 | Reauthorize owner/trip/sources into new temporary context; preserve durable baseline/rates/consumed attempts; browser copies cannot restore authority |
| Geographic/weather display | C03 → C12; C12 → C07/public-cache C14; GeoPoint, WeatherView | Sourced/labeled coordinates, supported dates, separate finite provider bounds; cached filtering does not create discovery |
| HTML/calendar download | C03 → C13; C13 → C07; ExportView, CalendarView | Frozen accepted-version allowlist with uncertainty/source labels; no credentials, private feedback, scripts or live authority |
| Anonymous evaluation | C03 → C09; C09 → C05/evaluation-file C14; AnonymousEvaluationRecord | Team-triggered final snapshot, exact allowlist, no persistent owner-to-anonymous-ID crosswalk; actual link outcomes/latest stars |
| Deletion and cleanup | C10 → C08/account C14; explicit team evaluation cleanup through C09/file C14 | Revoke access and erase applicable retained data; version/owner checks prevent late requests from resurrecting deleted data |

These handoffs allocate the approved interfaces and flows; exact transactions, events and failure recovery remain DEF-04/08/14 work. A contributor in [the story map](unit-of-work-story-map.md) may be reached transitively through its authorized caller; it does not create a new direct edge.

## 4. Runtime and external boundaries

| Boundary | Caller / transport | Purpose and constraint |
| --- | --- | --- |
| Browser ↔ app | C01; loopback HTTP | Existing local app, typed JSON/HTML and file downloads; identity/session transport details in NFR Design. Responsive layout does not authorize LAN/cloud exposure. |
| App ↔ Ollama | C04; local OpenAI-compatible API | Planned Qwen model with minimal typed task context and bounded calls; no paid OpenAI service or tested suitability implied. |
| App ↔ Tavily | C05; HTTPS | Distinct baseline/discovery permits and limits; consumed discovery attempts persist before issue. |
| App ↔ known source pages | C05; HTTPS and validated source/redirect policy | Legitimate bounded verification/link checks; validate destinations/redirects, prohibit private/internal fetch targets and browser scraping. Public HTTP links can remain references; without a verified secure fetch target, report verification unavailable. Do not assume an HTTPS equivalent exists. |
| App ↔ ECB | C06 network adapter; HTTPS | Selected structured reference data; same-date/freshness and snapshot policy, no invented fallback. |
| App ↔ Gmail | C10 email adapter; authenticated SMTP over TLS | Actual ADR3 choice with planned access only; no plaintext transport, secrets in runtime environment and no verification material in model/logs. |
| Browser ↔ OSM tiles | Leaflet in C01; HTTPS | Normal interactive tiles, visible attribution, browser identification/referrer and caching; no offline/bulk prefetch. |
| App ↔ Nominatim | C12; HTTPS | Known public-place lookups, switchable endpoint, whole-app maximum one request per second and cache; no personal/live-position input or generic discovery. |
| App ↔ Open-Meteo | C12; HTTPS | Public destination/date weather, attribution/coverage/freshness and explicit unavailable state; detailed finite limits before code. |
| Browser ↔ speech provider | Conditional C01 browser capability | Possible external recognition processing with notice; typed fallback, no app-retained raw audio or guaranteed browser support. |
| App ↔ SQLite | C14; local repository interface | Authoritative private selected data, ownership and durable quota/receipts; no remote database service. |
| App ↔ anonymous JSONL | C09 via C14 file adapter | Explicit team-only allowlisted evaluation; file ignored/uncommitted and deleted after demo. |
| Browser ↔ downloaded files | C13/C01; local download | Static HTML and .ics, sanitized before creation; no outgoing email/share service, hosted public URL or account sync. |

All app-initiated external HTTP requests use HTTPS, with the approved narrow authenticated SMTP-over-TLS exception for Gmail. Public HTTP source links may remain references, but app retrieval requires a legitimately verified secure target; otherwise verification is unavailable. No insecure fallback or assumed HTTPS equivalent.

Known-source verification, geocoding, weather, tile loading and speech must obey their own approved purpose and finite limits. They cannot become hidden activity discovery. Nominatim's whole-app limit and cache policy must be coordinated across team machines; separate per-laptop limits are not an aggregate compliance claim. Actual provider permissions/setup, tested versions and controlled live behavior remain Construction work.

## 5. State lifecycles and isolation

| Data | Owner and lifetime | Trust boundary |
| --- | --- | --- |
| Authentication/verification material | C10/C14 protected records and C08 temporary challenge/session state as finalized in NFR Design | Never model/search inputs, shared HTML, anonymous metrics or diagnostics |
| Temporary conversation, working proposals/location | Owner-bound C08; two idle hours excluding active operations; cleared on restart | Browser IDs alone cannot restore or grant access |
| Selected trip/profile/history/feedback | Owner-bound C14 until account deletion/post-demo cleanup | Reauthorize on recovery; no cross-owner repository query |
| Trip quota/baseline/rates/attempt receipts | C14 durable canonical trip controls | Reload/retry/restart and variants do not reset allowance or choose a new baseline |
| Retained selected source evidence | C14 owner/trip citations with provenance; C08 working material temporary | Stored evidence is historical; bind it to new authorized sessions before reuse |
| Public geocode cache | C14 non-personal public-place cache, separate from private mappings; policy/retention in DEF-10 | No traveler identifiers/position history; cache hit does not authorize access to another trip |
| Anonymous metrics | Separate allowlisted JSONL, no persistent profile crosswalk; deleted after demo | No free text, private source content/URLs, identity or destination fields |
| Exported copy | Organizer-controlled downloaded snapshot | App cannot revoke a copy already sent or printed; no embedded live authority |

C14 is authoritative for selected durable owner/trip controls. C08's two-hour idle expiry excludes active operations and clears temporary state on restart, without clearing a saved trip's consumed allowance. Saved evidence is historical evidence, not proof that a page still loads or a claim remains current.

Short atomic accepted-state writes must preserve expected-version/ownership protections; consumed attempt reservations remain even if validation/provider work fails. Do not hold an unbounded transaction open across external work. Detailed concurrency, replay, locking and final-evaluation publication mechanisms remain the approved later design tasks.

## 6. Approved future integration order

This is the UGR1 coordination sequence inside the single U01 workflow, not a new implementation authorization or a set of separately completed unit loops.

1. Complete necessary Functional/NFR decisions, shared contracts and pure preference/money/validation/anonymous-projection rules.
2. Establish scoped repositories, temporary sessions, owner/deletion/recovery behavior and provider fakes; resolve storage/authentication controls before private files are created.
3. Connect identity/profile, bounded model/discovery/rates and focused trip services through confirmed intake to one accepted plan.
4. Integrate protected revisions, alternatives/dining, bookings/history, map/weather/nearby and exports through the same authority and quota boundaries.
5. Integrate final-snapshot evaluation and complete cross-story/failure/deletion verification, then deliberate live/model/browser evaluation during authorized Construction.

Add meaningful checks with each part. Routine tests use typed fakes rather than requiring live providers. The final assignment still requires real measured integrations, every teammate's run and fresh-laptop setup verification later; no such result is implied here.

## 7. Validation and approval boundary

The unit matrix has one unit and no inter-unit edges. The internal matrix matches DA1 exactly and is acyclic; its restricted interfaces remain unchanged. This document uses tables/text and reuses the approved design diagrams by reference, so no new diagram renderer or graphical-validation claim is needed.

All six NFRs and fifteen DEF obligations are allocated in [the story map](unit-of-work-story-map.md). Disabled extensions remain skipped; individual partial-PBT applicability is in [the unit definition](unit-of-work.md). No applicable document-stage blocker.

All three artifacts are approved through actual [UA1](../plans/inception-revision-units-approval-questions.md)=A. The [final consistency and handoff](../plans/inception-revision-completion-review.md) completes revised Inception. Work stopped before Construction; no code, runtime tests, provider actions, setup, commit or push.

## December 15, 2026 · Optional inference pilot

No additional internal permission or application unit. C04 alone owns the external model transport. C03 separately calls C14 for ledger operations.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)
