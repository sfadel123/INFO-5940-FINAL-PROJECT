# Application Design Revision — Review Package

Status: **Revised Inception complete.** UA1=A recorded 2026-12-10T19:08:08Z; final consistency checkpoint recorded 2026-12-10T19:13:11Z. Construction NOT STARTED. See the [completion review](inception-revision-completion-review.md).

Current-reading note: The body below records the earlier plan/review issuance and its then-current gates, checks and changes. Descriptions of blank answers or pending approvals are historical. Current authority is the completed December package linked in the completion review.

## What changed

The approved final-demo scope is now represented by fourteen logical components and fourteen service flows within one local application. Five new responsibility boundaries cover identity/verification, profile/history, location/weather, exports and durable repositories. This is an application design, not a fourteen-unit implementation or teammate assignment.

The [received-answer review](inception-revision-application-design-answer-review.md) links the exact choices. Gmail is explicitly planned and unconfigured. No provider credentials, model setup, mail delivery, map/weather integration, evaluation result or application-test success is claimed.

## Five required artifacts

| Artifact | Concrete change |
| --- | --- |
| [components.md](../application-design/components.md) | Reconciles C01–C09 and adds C10–C14; separates temporary sessions from durable owner data, quotas/provenance and public caches |
| [component-methods.md](../application-design/component-methods.md) | Typed owner/session/version/permit contracts; focused methods for all components; revised stars/revision/new-trip route meanings and retained error distinctions |
| [services.md](../application-design/services.md) | Fourteen flows from real registration and adaptive voice/text intake through discovery, variants, confirmed changes, exports, history, evaluation and deletion |
| [component-dependency.md](../application-design/component-dependency.md) | Fourteen-by-fourteen dependency matrix, acyclic graph, external transports and data/confirmation flow with text alternatives |
| [application-design.md](../application-design/application-design.md) | Consolidation, actual decision provenance, provider constraints, ten revised fixtures, all FR/NFR/story/criterion coverage, fifteen deferred-work dispositions and extension review |

## Every upstream-document change

| File | Changes carried back | Preserved |
| --- | --- | --- |
| [README](../../../README.md) | Selected storage/email/map/weather routes with access still unverified; HTML/.ics sharing; current DA1 status and review links | Teammate names/NetIDs, motivation, model choice, collaboration plan and honest absence of runnable-app claims |
| [vision](../../../vision.md) | Planned Gmail, SQLite, map/weather routes, styled static HTML/copy limitations and .ics; separates settled routes from later detailed choices | Product scope/personas, interview/discovery behavior, budgets, scheduling, privacy and KPI definitions |
| [technical environment](../../../tech-env.md) | Leaflet entry and selected-service/location table; fourteen-component design reference; SQLite/Gmail state; map/weather/export details; narrow SMTP-over-TLS exception and current gate | Existing language/model/stack/exclusions, other product rules and complete section 8/example code verbatim |
| [requirements](../requirements/requirements.md) | ADR route/format selections in FR-20/23/25/26/29 and NFR-01; narrow NFR-02 mail exception and secure source-fetch interpretation; refined DEF-08/10/13 and status/provenance | All 29 FR/six NFR IDs, requirements scope and all fifteen remaining deferral gates |
| [stories](../user-stories/stories.md) | Provider/format boundary notes for US-18/26/27/13/32/34, corresponding deferral/status notes and NFR-02 transport clarification | All 41 story IDs and all 176 complete Given/When/Then criteria verbatim; personas unchanged |

The transport change was expressly included in ADR3 A: external app-initiated HTTP requests use HTTPS; Gmail verification uses authenticated SMTP over TLS with no plaintext fallback. Public HTTP source links remain allowed references, but app verification requires a verified secure target or an unavailable outcome; no insecure fetch or invented HTTPS equivalence is authorized.

The generated design's website-style HTML capability follows the recorded clarification; it chooses no new palette, artwork or font. Exact style/assets and export/client behavior remain later checks.

## New design detail being presented for approval

- The fourteen-component/method/service organization, acyclic dependency permissions and narrowed repository interfaces.
- Authoritative owner/trip/source/session/version relationships, durable quota reservations and temporary versus saved/public-cache boundaries.
- Explicit preview/selection/confirmation before accepted-state writes, retention under failures/replays and deletion preventing stale restoration.
- Typed price units, uncertainties and evidence contracts; retained UTC rate-freshness basis, original currency rules and applicable historical input/model limits.
- Provider policy requirements and coordinated live Nominatim tests across team laptops; selected services are not proven working.
- Static HTML/.ics export projections and the inability to revoke already distributed copies.
- Ten concrete updated synthetic inputs, with unknown facts left unknown, actual ratings required and controlled failure/history tests kept distinct.

These are generated design proposals under the approved plan, not claims that the team separately answered every interface/schema detail already. DA1 has now explicitly approved these generated details.

## Items deliberately left for their named stages

Functional Design must settle exact schemas/normalization/invalidation/transactions, party-room-night arithmetic, scoring weights/missing evidence, revision-event/finalization rules, calendar/recap algorithms and detailed source/coordinate behavior. NFR stages settle authentication/verification controls, provider and speech bounds, storage protection, versions/licenses and feasibility. All fifteen DEF rows retain explicit remaining work in the consolidation.

The model's suitability, Gmail permission/delivery, other provider access, speech/browser support and the whole 300-second/twelve-call workload are unverified. The existing limits remain unchanged; material changes must return through review before dependent code. No selected feature is silently dropped.

## Validation and preservation

- All 29 FRs, six NFRs and fifteen DEF rows retained; all 41 stories/176 criteria mapped to components/services.
- All 176 complete story acceptance criteria, all thirteen current/historical design answer lines and the original historical plan body preserved exactly.
- Five generated design artifacts contain fourteen components and fourteen service flows; dependency matrix and 25 direct edges agree and are acyclic.
- Two new Mermaid diagrams passed restricted-source node/edge/label/reference checks and have text alternatives; no visual-render claim. Existing execution-diagram topology retained.
- Markdown parsing, internal links, identifiers, blank visible DA1, plan/state/gate consistency and preservation checks passed before writing.
- 80 protected snapshot files unchanged, including personas, examples, rules, .gitignore and unit artifacts; complete tech-env section 8 unchanged.
- No application tests, setup, code generation, provider actions, new chat, commit or push. Provider/model behavior and final KPI results remain unverified.

Security Baseline and Resiliency Baseline remain disabled/skipped. Partial PBT is unchanged. PBT-01–10 are individually N/A at current implementation checks with rationale and retained later obligations in [the consolidation](../application-design/application-design.md). No applicable Application Design extension blocker; this is not an implementation/security certification.

## Records updated when the review was issued

- [Application Design plan](application-design-plan.md): actual answers and plan approval; ADP1–ADP7/ADG1–ADG9 complete, ADG10 pending.
- [Received answers](inception-revision-application-design-answer-review.md): actual choices, planned-access distinction and no unresolved ambiguity.
- [Execution plan](execution-plan.md): AD-R1–AD-R5 complete; AD-R6 pending; current gate synchronized.
- [Master revision plan](inception-revision-plan.md): R5.3 complete; R5.4 pending its approval, with generation completion recorded.
- [Workflow review](inception-revision-workflow-review.md): current status updated, historical WA1 text retained.
- [State](../../aidlc-state.md), [append-only audit](../../audit.md) and [DA1 question](inception-revision-application-design-approval-questions.md): actual inputs/outputs, prior versions, new artifacts/changes and next approval boundary.

## Required next gate

The installed [Application Design rules, steps 11–14](../../../.aidlc-rule-details/inception/application-design.md) require explicit generated-artifact approval before the next stage. The actual DA1=A response is now received and recorded. UGR1 has approved [the revised unit plan](unit-of-work-plan.md); the current gate is [UA1](inception-revision-units-approval-questions.md). The revised Units plan/artifacts require their own gates; stop after their approval before Construction.

No application code, examples, rules, .gitignore or existing unit files were edited. No runtime tests/setup, provider actions, new chat, commit or push.

Approval checkpoint recorded 2026-12-10T18:41:59Z: ADG10/AD-R6/R5.4 complete. The validation/issued-review descriptions above retain their original point-in-time meaning, including the then-blank DA1. See [the Units planning review](inception-revision-units-planning-review.md) for current changes and records.
