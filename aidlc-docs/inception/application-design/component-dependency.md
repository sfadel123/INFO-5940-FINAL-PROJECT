# Component Dependencies and Data Flow

Status: DA1=A approved this revised logical dependency design at 2026-12-10T18:41:59Z. It is not an installed deployment or completed unit decomposition. Construction remains on hold.

## Internal dependency matrix

X means the row component may call the column component's documented interface. The dependency direction is call/import permission, not every returned data message. Shared domain types/policy objects are a neutral contract layer and never depend on adapters or services.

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

**Narrow dependencies:** C07 uses only C06 pure arithmetic, never its ECB network adapter. C09 reaches only C14's anonymous evaluation-file interface; C10 uses the account repository, C12 the public geocode cache, and C11 profile/history repositories. These are capability boundaries to preserve in later module design, not permission for every caller to read every table.

The graph is acyclic. C03 coordinates services; adapters and repositories never call the coordinator or UI. C14 contains no model/provider orchestration. No network hop exists between these logical components.

### Dependency diagram

```mermaid
flowchart TD
    C01["C01 Browser UI and HTTP boundary"]
    C02["C02 Preference interpretation rules"]
    C03["C03 Trip application services"]
    C04["C04 Model adapter"]
    C05["C05 Discovery and source verification"]
    C06["C06 Currency and price arithmetic"]
    C07["C07 Domain validation"]
    C08["C08 Temporary session context"]
    C09["C09 Anonymous team evaluation"]
    C10["C10 Identity and verification"]
    C11["C11 Profile and history"]
    C12["C12 Location and weather"]
    C13["C13 Read-only exports"]
    C14["C14 Durable storage and repositories"]
    C01 --> C03
    C01 --> C10
    C01 --> C11
    C03 --> C02
    C03 --> C04
    C03 --> C05
    C03 --> C06
    C03 --> C07
    C03 --> C08
    C03 --> C09
    C03 --> C11
    C03 --> C12
    C03 --> C13
    C03 --> C14
    C07 --> C02
    C07 --> C06
    C09 --> C05
    C09 --> C14
    C10 --> C08
    C10 --> C14
    C11 --> C02
    C11 --> C14
    C12 --> C07
    C12 --> C14
    C13 --> C07
```

**Text alternative:** C01 invokes trip, identity and profile services. C03 coordinates C02/C04–C09/C11–C14. C07 depends only on pure C02/C06 logic. Identity uses temporary sessions/accounts; profiles use profile/history storage; geography uses pure validation/public cache; exports use validation; evaluation uses safe link checks/its own file store. C02/C04/C05/C06/C08/C14 are leaves in this component graph. The matrix above is the complete direct-call list.

## Runtime and external communication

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

External app-initiated HTTP requests require HTTPS; the selected mail path is the narrow SMTP-over-TLS exception. Public source links may be HTTP/HTTPS under the existing link rule, but fetching requires a legitimately verified secure target and safe redirect/destination policy; otherwise mark verification unavailable. No silent insecure fallback.

## Source, proposal and accepted-state flow

```mermaid
flowchart TD
    Guard["Authenticate and load canonical trip"]
    Reserve["Reserve permitted discovery attempts"]
    Evidence["Retrieve and register evidence"]
    Proposal["Model proposes bounded candidates"]
    Validate["Validate constraints and ownership"]
    Preview["Present variant or change preview"]
    Confirm["User confirms current version"]
    Commit["Commit validated accepted state"]
    Failure["Preserve accepted state and spent quota"]
    Guard --> Reserve
    Reserve --> Evidence
    Evidence --> Proposal
    Proposal --> Validate
    Validate --> Preview
    Preview --> Confirm
    Confirm --> Commit
    Evidence --> Failure
    Validate --> Failure
    Confirm --> Failure
```

**Text alternative:** Authenticate and load canonical state. Reserve any needed discovery attempts before network use; reuse cached evidence when possible. Register returned sources to the authorized owner/trip/session. The model proposes candidates against bounded context. Pure validation checks evidence, constraints, costs, mode and protected differences. Show the variant/change for confirmation. Confirm against the current version and commit atomically. Retrieval/validation failures or stale/declined confirmation preserve accepted content and spent quota. Failures after a successful retrieval retain appropriate evidence and the cached baseline.

This diagram shows a generation/revision proposal flow; cached-only updates skip unnecessary outbound steps. Ratings, history reads and exports use their own service contracts and do not trigger generation automatically.

## Lifecycles and isolation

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

## Integration-order implications

Later unit planning should preserve this dependency order: shared types/pure rules; repositories/temporary contexts and identity; provider adapters; focused application services; UI/export/evaluation integration. This is a dependency implication, not a new unit count, coding sequence approval or teammate assignment. Units Generation must reconcile the old U01/nine-module documents after DA1 approval.

## December 15, 2026 · Optional inference pilot

Reuse C03 → C04 and C03 → C14. Neither adapter invokes another component. The approved 25 internal edges remain unchanged.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)
