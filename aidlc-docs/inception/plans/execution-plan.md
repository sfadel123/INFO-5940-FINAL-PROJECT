# Execution Plan

Status: **Revised Inception complete.** UA1=A recorded 2026-12-10T19:08:08Z; final consistency checkpoint recorded 2026-12-10T19:13:11Z. Construction NOT STARTED. WA1/ADR1–ADR7/DA1/UGR1 actual approvals remain recorded; all current Inception checklists are complete.

## 1. Current scope and authority

Continue the same shared AI-DLC v1.0.1 workflow. This is a targeted revision of the approved November Inception, not a restart or a second team workflow. Revised requirements/input documents are approved through RA1; 41 stories/176 scenarios and the three retained personas plus evaluator/recipient roles are approved through SA1.

WA1 approved this execution plan; ADR1–ADR7/DA1 completed Application Design; UGR1/UA1 completed Units revision. The final cross-document consistency checkpoint and handoff are complete. Work stopped before Construction, which requires separate permission and the new-chat handoff already discussed with the team.

The final assignment's future finish line is approved Build and Test with real results, then STOP before Operations. Assignment requirements are planning context; they do not authorize setup, code, purchases, publication, commits, pushes, a new chat or submission in this turn.

### Sources and precedence

- [Requirements and intent](../requirements/requirements.md): FR-01–29, NFR-01–06 and DEF-01–15; approved at RA1.
- [Stories](../user-stories/stories.md), [personas](../user-stories/personas.md), [SA1](inception-revision-user-stories-approval-questions.md) and [story review](inception-revision-user-stories-review.md).
- Actual decisions: [original verification answers](../requirements/requirement-verification-questions.md), [revision answer review](../requirements/inception-revision-answer-review.md), [RC choices](../requirements/inception-revision-decision-questions.md), [RF follow-ups](../requirements/inception-revision-follow-up-questions.md) and [RV clarifications](../requirements/inception-revision-language-voice-questions.md). Later approved decisions supersede incompatible earlier rules; original answers remain unchanged.
- [README](../../../README.md), [vision](../../../vision.md), [technical environment](../../../tech-env.md) and [revision plan](inception-revision-plan.md).
- Existing-example [architecture](../reverse-engineering/architecture.md), [components](../reverse-engineering/component-inventory.md), [stack](../reverse-engineering/technology-stack.md) and [dependencies](../reverse-engineering/dependencies.md).
- Current approved [Application Design](../application-design/application-design.md), [component catalog](../application-design/components.md), [unit definition](../application-design/unit-of-work.md) and [unit story map](../application-design/unit-of-work-story-map.md): reconciled through DA1/UGR1/UA1. Original snapshots remain historical and do not override current approved behavior.
- Final assignment attachment received December 7: “Final Project: Build Your LLM Product with AI-DLC v1.0.1,” due December 16, 2026, 11:59 PM. Full source is preserved in the audit receipt; its content was read for this plan.

The product remains a local modular Python/FastAPI application with planned Qwen3:4b via Ollama/OpenAI Python client, qwen3:8b as an unverified fallback, Tavily discovery and ECB reference conversion. Real accounts/persistence, English turn-taking voice, group/category budgets, hotel variants, map/near-me/weather, confirmed revisions, sharing/calendar files, favorites/history/recaps and anonymous team evaluation are now approved scope. Their actual implementations/providers have not been verified.

## 2. Detailed scope, relationships and impact

### Existing-code transformation

Workspace detection treated this as brownfield because a standalone date-validation example existed. The planner itself is not implemented. This is an architectural expansion of the planned product, not a production migration.

| Existing component | Actual relationship | Change scope in this Inception revision |
| --- | --- | --- |
| examples/trip-validation/rules.py | Pure date calculation used by route/tests | None; preserve |
| examples/trip-validation/main.py | FastAPI route calls rules.py; tests import route | None; preserve |
| examples/trip-validation/test_trip.py | Direct rule and TestClient checks | None; preserve, no test-result claim |
| Example README | Manual example setup | None; preserve |
| Root README/vision/tech-env and requirements | Approved product constraints and context | Already revised/approved; unchanged by this workflow-plan revision |
| Stories/personas | Approved outcomes/acceptance criteria | Record SA1 status only; preserve behavioral content |

Existing dependency relation in words: the example HTTP route calls the pure rule; the test module imports the route and the rule. There is no dependency on a planner implementation and no package upgrade or code change is needed now.

No deployed planner, dependency manifest for it, infrastructure-as-code stack, API gateway, load balancer, cloud network, production database, queue or release pipeline was found in the existing-code context. Cross-package version alignment and production migration ordering are N/A. Do not add infrastructure merely to populate a template.

### Change-impact assessment

| Area | Scope / impact | Required treatment |
| --- | --- | --- |
| User experience | Major: accounts, reusable context, voice, richer planning, maps/nearby/weather, sharing/history | Preserve all 41 story outcomes and 176 criteria across supported layouts/fallbacks |
| Application structure | Major: old nine-module responsibilities no longer cover the approved interactions/lifecycles completely | Reconcile boundaries, ownership and orchestration at Application Design; do not choose new modules here |
| Data | Major: temporary sessions plus durable owner/trip records, quotas, source provenance, variants, ratings/feedback and deletion | Define authoritative data and lifecycle contracts; select storage/auth through design |
| APIs | Major planned-contract changes: auth/profile/trip operations, confirmed updates, source ownership, sharing/export, request/version guards | Define typed interfaces/errors/permissions and idempotent/serialized state behavior before code |
| Integrations | Expanded: existing model/search/ECB plus real email verification, browser speech, map/geocoding/weather and file compatibility | Verify access/cost/privacy/failure bounds; do not presume a service works or select a substitute |
| Non-functional behavior | High interaction risk: privacy, exact budgets/time/quota, latency/memory, accessibility and recoverability | Carry all six NFRs and partial PBT into per-unit design and meaningful tests |
| Local runtime/storage | New durable private stores and provider configuration, while deployment remains local | Map actual local resources, environment/secrets, restart/deletion and external HTTPS boundaries later |
| Operations | No production operations rollout selected | No public hosting/cloud/container, managed monitoring or Operations stage work |

### Affected story outcomes

This table is an impact map, not final component ownership or a build order. Every approved story has a place.

| Outcome area | Stories | Main design questions to resolve later |
| --- | --- | --- |
| Verified identity and reusable private profile | US-18, US-19, US-20, US-40 | Auth/email/storage, required fields, owner access, deletion/revocation |
| Adaptive conversation and trip boundaries | US-01, US-02, US-11, US-21, US-35 | Multi-fact extraction, correctable inferences, voice lifecycle, current/future changes, genuine new trips |
| Discovery, mode, verification and citations | US-03, US-04, US-22, US-23 | One shared discovery allowance, separate baseline, languages, evidence/claim freshness and seven-factor scoring |
| Comparable plans, lodging/dining and feasibility | US-05, US-06, US-07, US-24, US-25, US-41 | Party/category/room/night units, ECB snapshots, variants, arrival/booking/time constraints |
| Responsive in-trip use | US-14, US-26, US-27, US-28, US-29 | Map/weather coverage and bounds, cached movement, manual/typed fallback, supported browser layouts |
| Ratings, protected edits and durable recovery | US-08, US-09, US-10, US-12, US-13, US-30 | Explicit locks, preview/confirmation, stale requests, persistent quotas/provenance and safe failure |
| Arrangements and shared/exported views | US-31, US-32, US-33, US-34 | Reported bookings, read-only/private-data boundary, file formats, time zones/imports and safe sharing |
| Favorites, private feedback and history | US-36, US-37, US-38, US-39 | Retained context, empty/labeled synthetic history, recap periods and counts |
| Team evaluation and cleanup | US-15, US-16, US-17 | Ten updated synthetic inputs, anonymous schema, real outcomes, final-only/mode metrics and deletion |

### Historical components to reconcile

C01–C09 below identify old design documents only. These are proposed impact priorities for later design, not an approved replacement architecture or teammate assignment.

| Historical component | Change type / reason | Design dependency priority |
| --- | --- | --- |
| C01 UI/HTTP boundary | Major: responsive accounts/profile, voice, maps, variants, feedback, sharing/export controls | Important; depends on agreed ownership and response contracts |
| C02 Preferences | Major: profile/trip distinction, adaptive extraction, groups/categories, ten-day scope and correctable context | Critical; feeds confirmation and validation |
| C03 Trip coordinator | Major: variants, bounded verification, confirmed revisions and current/new-trip boundaries | Critical; depends on contracts, persistent state and resource accounting |
| C04 Model adapter | Expanded task/context contracts and evidence/fit proposals; model remains untrusted/bounded | Important; feasibility and prompt/data-minimization checks required |
| C05 Search/evidence | Major: shared discovery across domains, local-language queries, separate claim verification and durable provenance | Critical; quota/ownership and evidence contracts first |
| C06 Currency/arithmetic | Major price-basis/category/party extension; preserve ECB policy | Critical; pinned-snapshot and budget contracts needed |
| C07 Itinerary validation | Major: mode-specific locality, new costs, variant selection, time/protection/version invariants | Critical; typed context and pure validation boundaries needed |
| C08 Ephemeral store | Major redesign: separate transient sessions from durable authenticated records/quotas | Critical; old clear-everything-on-restart behavior is superseded |
| C09 Evaluation | Revised minimal schema, star/mode denominators, actual runs and app/KPI cleanup | Important; final accepted snapshot and anonymization contracts first |

Identity/email, persistence, speech, map/weather, export/sharing and recap responsibilities must be placed explicitly in the revised design. This plan does not assign new component IDs, choose a database or turn each responsibility into a separate service.

### Risks and recovery

Overall planning risk is **High** because the revised scope affects the whole planned system, adds private durable data and several unverified integrations, and combines scarce discovery with hotel alternatives. This describes work/verification uncertainty; it is not a production-critical deployment claim. Testing complexity is high. Document recovery remains straightforward through preserved snapshots/Git and targeted review; future data-change recovery needs designed safeguards.

| Risk | Consequence | Planned response / gate |
| --- | --- | --- |
| Qwen quality/tool/structured output, laptop memory and latency unmeasured | A local prototype may not meet the selected behavior or bounds | DEF-06: controlled actual checks during authorized Construction; confirm fallback availability, return infeasible choices to team |
| Up to three variants share min(2 × days, 10) discovery attempts and the old operation bounds | Fewer useful results or excessive runtime | DEF-11/12/15: evidence reuse and bounded strategy; honest fewer results; propose any limit/scope changes for review before code |
| Auth, saved provenance, quota and deletion interact | Cross-owner access, lost records or quota bypass if contracts are unclear | DEF-04/08: authoritative ownership, restart/expiry/replay/deletion cases before implementation |
| Party/room/night pricing, categories, dated ECB snapshots and protected bookings interact | Incorrect totals or hidden infeasibility | DEF-03/12: explicit units/invariants and deterministic edge cases; no silent repricing or budget transfer |
| Email/map/weather/speech access and coverage unverified | A key capability may need a supported fallback or reviewed choice | DEF-07/08/09/10: verify actual availability and privacy/cost; no unsupported universal-browser/forecast claim |
| Multilingual evidence, events and heuristic scoring can look more certain than they are | Unsupported activity/availability/locality claims | DEF-11: consequential-claim verification, original links, uncertainty and essential-claim rejection |
| Sharing and calendar files outlive app state | Private data exposure or misleading deletion/sync promises | DEF-08/13: safe export/access/revocation, documented imported-copy/duplicate behavior |
| Existing design/unit files still describe the older scope | Later code could implement superseded behavior | Revise and approve every affected downstream artifact; trace all stories/requirements/deferrals before handoff |
| Final deadline and expanding integration workload | Insufficient time for genuine end-to-end checks/documentation | Establish feasibility early in authorized build; return any proposed scope change to the team; no silent feature cut or invented result |

For later failed operations, preserve accepted trip/input state and consumed external-call counts; re-running must not refund quota. Code/data recovery procedures belong to approved later design, not ad hoc deletion of teammates' work.

## 3. Inception stage selection and deliverables

| Stage | Current decision / status | Depth and rationale |
| --- | --- | --- |
| Workspace Detection | REUSE completed context | Focused: repository remains the local new-product workspace with the same standalone example |
| Reverse Engineering | REUSE approved limited analysis | Focused: no changed application source to reverse-engineer again; this is reuse, not a newly skipped required stage |
| Requirements Analysis | REVISED and approved RA1 | Comprehensive: 29 FRs, six NFRs, fifteen deferrals and expanded lifecycles |
| User Stories | REVISED and approved SA1 | Comprehensive: 41 outcomes/176 scenarios, three personas and separate interaction/project roles |
| Workflow Planning | REVISED and approved WA1 | Comprehensive impact/dependency/sequence review with the existing stop boundary |
| Application Design | COMPLETE revision; DA1=A recorded | Comprehensive: multiple new responsibilities, owner/state contracts, provider boundaries and business interactions |
| Units Generation | REVISED and approved UA1; complete | Comprehensive mapping/coverage; confirm unit/module boundaries and every story's home |

No remaining required Inception stage is skipped. Reuse the unchanged example analysis and actual answers. “Comprehensive” describes the necessary detail, not extra software features or permission to manufacture additional stages.

### Application Design revision — approved through DA1

- [x] AD-R1: Load the approved revised requirements/stories/execution plan and historical design; prepare the current application-design-plan with relevant questions/checklist while preserving old answers.
- [x] AD-R2: Collect actual team decisions, resolve genuine ambiguity and obtain the required plan approval; do not re-ask unchanged settled choices or preselect providers.
- [x] AD-R3: Revise all required artifacts: components.md, component-methods.md, services.md, component-dependency.md and consolidated application-design.md.
- [x] AD-R4: Reconcile identity, temporary/durable ownership, quota/provenance, variants, conversation/voice, provider boundaries, protected revisions, budgets, exports/history and evaluation. Resolve design-stage deferrals or assign precise remaining detailed work with explicit rationale.
- [x] AD-R5: Validate scope/traceability/content and enabled-extension applicability; show all changed documents, audit/state and the generated-design approval gate.
- [x] AD-R6: Record explicit generated-design approval before proceeding to Units revision.

The checked Inception steps record completed work and actual approvals; later Construction boxes remain future work. Detailed functional algorithms and Construction tests remain in their proper stages.

### Units Generation revision — approved and complete

- [x] UG-R1: Prepare the current unit-of-work-plan and assess story grouping, dependencies, team alignment, deployment/technical boundaries, business domains and code organization.
- [x] UG-R2: Collect only actual unresolved team choices and obtain explicit plan approval; retain shared team ownership unless the team changes it.
- [x] UG-R3: Revise unit-of-work.md, unit-of-work-dependency.md and unit-of-work-story-map.md with all US-01–41/FR-01–29/NFR-01–06/DEF-01–15 coverage.
- [x] UG-R4: Confirm one local application and its logical module breakdown against the revised design; do not infer that 41 stories require 41 units or invent independent deployments.
- [x] UG-R5: Validate boundaries, dependencies, complete story ownership and actual approval records; present all generated unit artifacts for explicit approval.
- [x] UG-R6: After the team's generated-unit approval, complete the revision consistency check and mark revised Inception complete; STOP before Construction.

U01 and nine logical modules describe the historical baseline. The current DA1/UGR1/UA1 approvals retain U01 with fourteen internal modules and shared team ownership. Work allocation remains a team-meeting decision; no named-owner assignment or parallel agent work is invented.

## 4. All deferred design and verification obligations

The table keeps the full approved set, including the difference between choosing a design and proving its implementation works. None is closed by workflow-plan approval.

| ID | Required outcome | Assigned later gate / verification |
| --- | --- | --- |
| DEF-01 | Update ten synthetic evaluation inputs for the revised features; preserve NYC/London/Paris 4/3/3 | Application Design; actual ratings/outcomes in Construction |
| DEF-02 | Verify ECB structured access/parser; no silent replacement | Design/Construction |
| DEF-03 | Category/party/room/night currency arithmetic and reviewed snapshot-change handling | Functional Design; deterministic verification |
| DEF-04 | Revised components/contracts, auth/session/trip ownership, durable provenance/quotas, concurrency, normalization and input invalidation | Application/Functional/NFR Design |
| DEF-05 | Select/configure appropriate partial-PBT framework/dependencies | NFR Requirements/Code Generation |
| DEF-06 | Actual Qwen quality, laptop latency/memory and fallback availability | Authorized Construction before relying on model behavior |
| DEF-07 | Verify Tavily/provider limits/access/costs and dependency versions/licenses | Design/Construction before integration; no purchase inferred |
| DEF-08 | Local storage/auth/email, verification expiry/retry controls, deletion/cleanup and safe sharing | Application/NFR Design |
| DEF-09 | English speech/browser/device coverage, microphone lifecycle and text fallback | Application/NFR Design; actual Construction checks |
| DEF-10 | Map/geocoding/weather access, freshness/coordinates, radius and request/cache bounds | Application/Functional/NFR Design |
| DEF-11 | Seven-factor weights/missing evidence, multilingual claim verification and fetch/link-check bounds | Application/Functional Design |
| DEF-12 | Hotel variants, party/room/meal units, arrival/booking conflicts, protected edits and totals | Functional Design |
| DEF-13 | Export/sharing formats, time zones/import behavior, recap periods and truthful synthetic demo history | Application/Functional Design |
| DEF-14 | Minimal anonymous schema, mode counts and full revision-event accounting | Application/Functional Design |
| DEF-15 | Reassess old 300-second/twelve-model-call operation bounds for retained scope; obtain review of any change before dependent code | Workflow/NFR Design; actual performance measurements in Construction |

Workflow Planning flags DEF-15 as a feasibility dependency; it does not enlarge the existing limits. No selected feature is dropped because its implementation is difficult. Return concrete scope/constraint changes through requirements and affected downstream reviews.

## 5. Workflow visualization

Green means completed or always-required stages; orange means a selected conditional stage; labels state actual status. The disconnected future Construction section is intentional: there is no automatic edge through the current STOP boundary. Operations stays excluded.

```mermaid
flowchart TD
    START["Shared Inception revision"]
    subgraph INCEPTION["INCEPTION - current revision scope"]
        WD["Workspace Detection - completed context"]
        RE["Reverse Engineering - completed context"]
        RA["Requirements revision - approved RA1"]
        US["User Stories revision - approved SA1"]
        WP["Workflow Planning revision - approved WA1"]
        AD["Application Design revision - DA1 approved; COMPLETE"]
        UG["Units Generation revision - UA1 approved; COMPLETE"]
        CHECK["Consistency check and approved Units"]
        STOP["STOP - wait for Construction permission and new chat"]
    end
    subgraph CONSTRUCTION["CONSTRUCTION - later only; not started"]
        NEW["Explicit permission and new-chat handoff"]
        FD["Functional Design - future EXECUTE per unit"]
        NFRA["NFR Requirements - future EXECUTE per unit"]
        NFRD["NFR Design - future EXECUTE per unit"]
        INFRA["Infrastructure Design - future EXECUTE; local only"]
        CG["Code Generation - future EXECUTE; plan then code approval"]
        MORE{"More approved units?"}
        BT["Build and Test - after all units; actual results"]
        END["STOP after approved Build and Test"]
    end
    subgraph OPERATIONS["OPERATIONS - excluded from class project"]
        OPS["Operations - SKIP; placeholder not started"]
    end
    START --> WD
    WD --> RE
    RE --> RA
    RA --> US
    US --> WP
    WP --> AD
    AD --> UG
    UG --> CHECK
    CHECK --> STOP
    NEW --> FD
    FD --> NFRA
    NFRA --> NFRD
    NFRD --> INFRA
    INFRA --> CG
    CG --> MORE
    MORE -->|Yes| FD
    MORE -->|No| BT
    BT --> END
    style START fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style STOP fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style NEW fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style END fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style WD fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style RE fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style RA fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style US fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style WP fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style AD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray:5 5,color:#000
    style UG fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray:5 5,color:#000
    style CHECK fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray:5 5,color:#000
    style FD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray:5 5,color:#000
    style NFRA fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray:5 5,color:#000
    style NFRD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray:5 5,color:#000
    style INFRA fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray:5 5,color:#000
    style CG fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style MORE fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style BT fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style OPS fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray:5 5,color:#000
    style INCEPTION fill:#BBDEFB,stroke:#1565C0,stroke-width:2px,color:#000
    style CONSTRUCTION fill:#C8E6C9,stroke:#2E7D32,stroke-width:2px,color:#000
    style OPERATIONS fill:#FFF59D,stroke:#F57F17,stroke-width:2px,color:#000
    linkStyle default stroke:#333,stroke-width:2px
```

### Text alternative

1. Reuse completed Workspace Detection and limited Reverse Engineering.
2. Revised Requirements are approved through RA1; revised User Stories are approved through SA1.
3. Workflow Planning revision is approved through WA1.
4. Complete: Application Design plan ADR1–ADR7 and generated-design/refinements DA1 are approved.
5. Complete: UGR1 approved the revised Units plan and UA1 approved all three generated artifacts.
6. Complete: final consistency checks and the repository handoff; work STOPPED after revised Units approval. Construction is not started.
7. Only with separate permission and the required new-chat handoff: complete each approved unit's Functional Design, NFR Requirements, NFR Design, local Infrastructure Design and Code Generation, with each required approval. Finish a unit's design and code before moving to the next.
8. After every unit is complete: run Build and Test, record actual results/failures and carry changes back to upstream documents.
9. Approve actual Build and Test results and STOP before Operations.

Validation: quoted labels, balanced subgraphs, node/edge/style references, the per-unit loop and stop-path reachability were checked using a restricted syntax validator before writing. This is source validation, not a visual-render test. Use the text alternative if a viewer cannot render Mermaid.

## 6. Construction outlook — planned, not authorized now

Retain the five per-unit stage types already recommended in the historical plan and Build and Test after all units. Their applicability/depth must be confirmed against the approved revised units before execution. No Construction directories, design artifacts, model setup, runtime data or code are created here.

| Stage type | Future recommendation | Adaptive depth / reason |
| --- | --- | --- |
| Functional Design | EXECUTE for the application unit | Comprehensive: typed schemas, price units, scheduling, ownership, quota, confirmation/invalidation, variants and KPI rules interact |
| NFR Requirements | EXECUTE | Comprehensive: auth/privacy, provider/laptop feasibility, bounded performance, accessibility and reviewed PBT/dependencies |
| NFR Design | EXECUTE | Comprehensive where the selected requirements apply: implement safe data/access/recovery/resource/test boundaries |
| Infrastructure Design | EXECUTE with local scope only | Focused: map app/Ollama, selected durable storage, external provider configuration, secrets, lifecycle and loopback/HTTPS boundaries; no cloud deployment |
| Code Generation | EXECUTE, always per unit | Full plan with explicit files and first approval, then code/tests/summaries and separate review/approval |
| Build and Test | EXECUTE after every unit is complete | Whole-product build/unit/integration/contract/privacy/property/browser checks, measured model behavior and actual team evaluation |
| Operations | SKIP / excluded placeholder | Final assignment stops after approved Build and Test; no Operations work or approval to proceed there |

The final assignment permits skipping Infrastructure Design for local products. Retaining a focused local stage is recommended because it was already selected and durable private stores/provider setup now need a concrete resource mapping. The team can request a different stage/depth plan in WA1; if skipping it, its necessary local-resource/lifecycle decisions must still be covered in applicable approved design. This recommendation does not add a cloud provider, database, paid service or hosting requirement.

At each applicable stage, create every required artifact; “focused” depth does not omit mandated outputs. Construction completion prompts follow the installed two-option format. Code generation needs both plan and generated-code approvals. Before approving code, the team reads and runs it. Actual model/service tests happen at their authorized points; failure must be reported, not replaced by a passing mock claim.

## 7. Coordination and dependency sequence

### Existing packages

No multi-package release sequence is needed. Preserve examples/trip-validation and its README; it is a teaching example, not a tested implementation of current planner rules. There are no shared release versions, CDK stacks or production clients to update. Application code later belongs at repository root; aidlc-docs remains documentation only.

### Planning and later implementation coordination

1. Agree owner/account/trip/source identity, transient-versus-durable lifecycle, quotas/request versions and price/time data contracts in design before assigning dependent responsibilities.
2. Define deterministic validation/arithmetic and provider interfaces against those contracts. Local model/search/rate and new-provider adapters must stay bounded and independently mockable.
3. Define how interview, discovery/verification, variants and confirmed revisions combine those responsibilities without bypassing validation or exceeding allowances.
4. Place UI/voice/map/nearby/weather, sharing/calendar and history/recap behavior against the approved service contracts and privacy boundaries.
5. Define final-snapshot evaluation projection, counters/denominators, fixture coverage and cleanup; trace every story to its unit/module and tests.
6. In authorized Construction, follow approved unit dependencies. Complete design and code for one unit before the next; use integrated verification after all units. If the one-app baseline remains one unit, these are internal design/implementation dependencies, not extra unit gates.

This is a dependency rationale, not permission to write the code, fixed module IDs or an invented task assignment. Pure pieces may be independently verifiable, but no parallel agent/team workflows are started.

### Verification and recovery checkpoints

- Design gate: confirm data/permission contracts and all affected stories/FR/NFR/DEF coverage; current approval does not certify future designs.
- Code-plan gate: list exact files, tests, dependencies and requirements coverage; review model/provider setup needs before code relying on them.
- Unit code gate: run meaningful deterministic and mocked API/integration tests, partial PBT as applicable and relevant controlled live checks. Investigate real failures through design first; do not hand-edit around the workflow.
- Whole-product gate: build and run cross-unit/end-to-end paths, actual browser/voice/fallback checks and performance/evaluation evidence; report incomplete or failing work honestly.
- Preserve accepted user state and quota under retries/replay/restart, and keep private stores/credentials out of Git. Recovery of changed local storage must be designed/tested without wiping unrelated work or claiming external downloaded copies can be erased.
- Keep one shared workflow and actual team approvals. Context resets and commit/push checkpoints are assignment obligations to arrange explicitly; no new chat, commit or push is executed here.

## 8. Effort, stage counts and deadline

There are **no remaining Inception stages or approval gates**. DA1 approves Application Design; UGR1 approves the Units plan and UA1 approves the generated unit package. Final consistency and the repository-based handoff are complete. Future detailed design, implementation and verification belong to separately authorized Construction.

The later Construction outlook has **five stage types per approved unit**, then one whole-product Build and Test stage. The unit count is confirmed at Units review. Operations is excluded. Reused historical Workspace/Reverse Engineering and already-approved revised Requirements/Stories do not need to be repeated without new evidence of change.

The former 1–2-hour November estimate is historical and does not apply to this expanded revision. A reliable completion-time estimate is not yet available: team review pace, unresolved integrations, model feasibility and later debugging determine it. The final assignment is due December 16, 2026, 11:59 PM, in the course/user date context; the plan makes no on-time completion guarantee. Preserve time for real runs, README verification, video and peer evaluation. If feasibility calls for a scope change, present it to the team rather than silently removing work.

## 9. Inception revision completion criteria and final-project outlook

### Current revision finish line

- [x] RA1 approves revised requirements and input documents, with actual answers and derived behaviors recorded.
- [x] SP1 approves the story method and SA1 approves revised stories/personas; all 41 outcomes/176 scenarios and six NFRs/fifteen deferrals are traceable.
- [x] WA1 explicitly approves this revised execution plan; recorded 2026-12-09T22:47:28Z.
- [x] Revised Application Design plan and all generated design artifacts receive their required approvals.
- [x] Revised Units plan and generated definition/dependency/story-map artifacts receive their required approvals.
- [x] R6 cross-document consistency and actual approval/checkbox records are verified; no obsolete behavior is implementation authority.
- [x] Mark revised Inception complete and STOP before Construction; prepare a clear repository-based handoff for the separately authorized new chat.

### Future final-project obligations — not work executed by this plan

| Obligation | Required evidence / boundary |
| --- | --- |
| Working local LLM product | Approved model configured and tested; central LLM behavior and multiple integrated approved features work end to end on team laptops |
| Shared workflow and per-unit artifacts | Actual questions/answers, approvals, checked plans, construction design folders and code summaries; code at repo root, not aidlc-docs |
| Build and Test | Build/unit/integration/performance instructions as applicable and a summary of actual commands/results/failures; fix through workflow; stop before Operations |
| Test quality | NFR-04 deterministic coverage target of at least 80%, mocked routine checks plus controlled live/model/browser evidence and partial PBT; mocks alone do not establish working services |
| Team evaluation/privacy | Ten revised synthetic inputs, actual ratings/results, final-only and mode-specific KPIs, N/A failures, allowlisted ignored exports and final cleanup |
| Synchronized documentation | Propagate real implementation decisions back through requirements/stories/vision/tech-env and design/unit mapping with reviewed changes |
| Final README | Every member's actual full name/NetID, agents/AI-DLC v1.0.1, problem/LLM rationale, final integration/scope/collaboration, dependencies/model/settings/keys guidance and start/test commands |
| Fresh setup and team use | Each teammate runs the product; a teammate follows the final README on a laptop without prior setup and records/fixes actual gaps |
| Presentation and demo | One video: 5–7 minute presentation then 5–7 minute product demo; real LLM behavior, planned-versus-built account and thoughtful workflow critique |
| Submission and peer review | Team repo/video links viewable without sign-in; actual final commit/push and Canvas submission at the team's direction; each member completes individual peer evaluation |

The repository, presentation and demo each carry 105 rubric points; peer evaluation carries 35. These are assignment weights, not a grade prediction or a guarantee. This plan neither creates the video nor submits anything.

## 10. Extension compliance for this planning revision

Consulted current state: Security Baseline remains disabled by C5=B; Resiliency Baseline remains disabled by Q17=B. Both are skipped. The existing opt-in files are unchanged; no new opt-in or disabled full-rule load is needed. Product privacy/account/source safeguards and reliable bounded failures remain mandatory through NFR-02/06.

Partial PBT remains enabled for PBT-02/03/07/08/09 within pure functions and serialization round-trips; the other rules are advisory. This plan preserves later obligations rather than certifying their implementation.

| Rule | Current-stage result | Rationale / later follow-through |
| --- | --- | --- |
| PBT-01 | N/A | Advisory; functional property identification belongs to later design |
| PBT-02 | N/A | No serialization code/tests; retain round-trip checks |
| PBT-03 | N/A | No pure-function implementation/tests; retain invariant checks |
| PBT-04 | N/A | Advisory; replay/duplicate behavior remains required without new mandatory stateful PBT |
| PBT-05 | N/A | Advisory; no oracle implementation/comparison |
| PBT-06 | N/A | Advisory; no expansion into mandatory live-model/stateful testing |
| PBT-07 | N/A | No generators created; retain domain-aware generators |
| PBT-08 | N/A | No test/CI execution; retain shrinking, reproducible failure seeds and CI |
| PBT-09 | N/A | Framework selection/configuration remains DEF-05 at NFR/code gates |
| PBT-10 | N/A | Advisory; meaningful example scenarios remain complementary |

No applicable extension blocker was identified in this document review. No test pass, security certification or measured integration success is asserted.

## 11. Workflow Planning revision checklist

- [x] WPR1 — Read/validate exact SA1, record its artifact approval and complete current RG8/R4.4 without changing story/persona behavior.
- [x] WPR2 — Load approved context, unchanged example relationships, final assignment and workflow/content/depth/change rules; preserve historical execution plan.
- [x] WPR3 — Assess transformation, component/data/API/NFR impacts, dependencies/coordination, risk and recovery without selecting detailed implementation.
- [x] WPR4 — Recommend remaining stage selection/depth and all required deliverables; retain every DEF and separate current scope from later Construction.
- [x] WPR5 — Prepare diagram and text alternative; validate source syntax/references, loop and stop boundary.
- [x] WPR6 — Validate Markdown/links, traceability, stage/count/checkbox consistency, visible answers and extension applicability; resolve document issues.
- [x] WPR7 — Update execution plan, itemized review, WA1 approval file, master revision plan, state and append-only audit; present this concrete package.
- [x] WPR8 — Receive/validate actual WA1 and record explicit revised execution-plan approval before Application Design revision.

AD-R1–AD-R6 and UG-R1–UG-R6 are complete: actual DA1/UGR1/UA1 approvals, the validated three-artifact unit package, final consistency and handoff are recorded. Master R5/R6 are complete; Construction remains not started.

## 12. History and current approval gate

The November workflow plan was approved at 2026-11-25T01:20:13Z, Application Design at 2026-11-25T02:02:35Z and Units artifacts at 2026-11-25T02:27:53Z. That completed the original milestone. Its entire execution plan and exact historical text were preserved in the SA1 audit entry before revision. Those approvals are not overwritten or reused to approve changed artifacts.

Current approvals: RA1 at 2026-12-09T21:58:03Z; SP1 at 2026-12-09T22:08:28Z; SA1 at 2026-12-09T22:29:55Z. WA1 approved this revised workflow plan at 2026-12-09T22:47:28Z.

[WA1](inception-revision-workflow-approval-questions.md)=A approves this plan and [the workflow change summary](inception-revision-workflow-review.md). The actual answer is preserved unchanged in the question file and audit. Future stage changes still require review of any affected requirements/assignment outcomes.

The [Application Design revision plan](application-design-plan.md) has actual ADR1–ADR7 approval; [DA1](inception-revision-application-design-approval-questions.md)=A approved its generated artifacts at 2026-12-10T18:41:59Z. UGR1 approves [the Units plan](unit-of-work-plan.md); [UA1](inception-revision-units-approval-questions.md)=A approved its generated package at 2026-12-10T19:08:08Z. The [completion review and handoff](inception-revision-completion-review.md) closes revised Inception. Construction stays on hold; no code, setup, runtime tests, new chat, commit or push occurred in this revision.
