# Unit of Work Plan and Team Questions

Status: **Revised Inception complete.** UA1=A recorded 2026-12-10T19:08:08Z; final consistency checkpoint recorded 2026-12-10T19:13:11Z. Construction NOT STARTED. UGR1=A plan approval remains recorded 2026-12-10T18:49:43Z. URP1–URP7/URG1–URG7 complete.

## Current review

The team has resumed and approved the five revised Application Design documents. This plan translates that approved design into an updated work breakdown. It does not reopen the selected providers, product features or shared team ownership. UGR1 is answered and approved below. The [generated package](inception-revision-units-review.md) is separately approved through UA1. See the [completion review](inception-revision-completion-review.md).

The original November plan, UG1/UG2 answers and approvals are preserved verbatim in the historical block at the end. Its nine-module/17-story baseline is historical; those approvals do not approve this revised plan or new unit artifacts.

## 1. Scope and retained decisions

Keep **U01 — Cultural Travel Planner**, one local application unit containing fourteen internal modules C01–C14. The installed [Units rules](../../../.aidlc-rule-details/inception/units-generation.md) define a monolith as one unit with logical modules. Fourteen components therefore do not create fourteen servers, unit workflows or permanent owners.

Basis: [approved Application Design](../application-design/application-design.md), [components](../application-design/components.md), [methods](../application-design/component-methods.md), [service flows](../application-design/services.md), [dependency matrix](../application-design/component-dependency.md), [requirements](../requirements/requirements.md), [stories](../user-stories/stories.md), [personas](../user-stories/personas.md), [execution plan](execution-plan.md), [README](../../../README.md), [vision](../../../vision.md), [technical environment](../../../tech-env.md), the final assignment and the existing-example reverse-engineering records.

The revision must cover all 41 stories, 176 existing acceptance criteria, 29 functional requirements, six NFRs and fifteen DEF items. Retain the approved nine user-journey groups. All personas/roles remain: P01–P03, Team Evaluator R01 and read-only recipient R02.

UG1=A retains shared team ownership, with work allocated in team meetings. Sophia's shared-session operator role does not assign every implementation task to her. No new named owners, separate team workflows or parallel agents are proposed.

The product is new, although the workspace was routed through limited Brownfield analysis because of the standalone trip-validation example. Keep that example separate. The approved single-application src/travel_planner structure continues; planned paths below extend it for the approved added responsibilities. All application code stays outside aidlc-docs. The [code-location reference](../../../.aidlc-rule-details/construction/code-generation.md) is used only for organization; no Construction stage has started.

## 2. Concrete proposed module and code organization

Every path below is future work beneath the repository root. No code, data directory or dependency file is created by this plan. IDs and responsibility boundaries come from DA1; directory refinements are part of UGR1 review.

| Module | Proposed location | Responsibility and boundary carried forward |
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
| Shared support inside U01 | src/travel_planner/contracts.py, config.py, main.py | Neutral typed objects/configuration and startup wiring, without duplicate business rules or reverse imports |
| Verification inside U01 | tests/unit/, tests/api/, tests/integration/, tests/property/, tests/fixtures/ | Later meaningful tests, reusable domain inputs, provider fakes and deliberate integration checks |
| Nonsecret configuration | config/ only if needed | Provider endpoints and nonsecret settings; provider credentials stay out of Git/browser/model context |
| Private runtime storage | Exact location settled under DEF-08 before creation; ratings.jsonl remains the approved anonymous output | SQLite files/journals, secrets and private exports must be excluded from Git before they are created; current .gitignore is preserved during Inception |

The old C03 single-file proposal expands into focused use-case files because DA1 explicitly separates these responsibilities. C05 now names a source-verification companion. C09's anonymous file I/O moves behind the C14 interface already approved in DA1. These are proposed code locations, not changes to the fourteen-component dependency graph. Exact helper files, schemas, libraries, injection mechanisms and manifests remain later design/code-plan decisions.

## 3. Dependencies, shared resources and integration order

U01 has no other application-unit dependencies. The generated unit-level matrix will have one row/column and no self-edge. Its separate fourteen-module matrix must reproduce the approved 25 direct dependency permissions without cycles.

Preserve the narrow interfaces: C07 may call only C02/C06 pure functions; C09 may reach only C14's anonymous evaluation-file interface; C10 uses the account repository; C11 uses profile/history repositories; C12 uses only the public geocode cache. Source/owner authorization is checked at actual reads/mutations. Shared contracts/configuration never import implementations, and repositories/adapters never orchestrate the application.

Ollama, Tavily, ECB, planned Gmail, map/geocoding/weather services and browser speech are integration boundaries, not extra application units. SQLite and the anonymous JSONL adapter are storage boundaries inside U01. No internal HTTP service, queue, second database server or separately released common library is introduced.

Keep temporary C08 sessions distinct from durable C14 owner/trip/evidence/quota state. Reopening a saved trip cannot restore authority from browser values or reset its discovery allowance. Account deletion, versioned commits, consumed permits, source provenance and anonymous evaluation boundaries remain cross-module obligations.

Proposed later integration sequence, within the single U01 Construction loop:

1. Settle shared contracts and required Functional/NFR decisions; establish pure preference, money, validation and anonymous-projection rules.
2. Establish repository/session boundaries, ownership/deletion/recovery behavior and adapter fakes. Finish the relevant authentication/storage design before introducing private runtime files.
3. Connect identity and profile flows, then bounded model/discovery/rate adapters to the focused trip services and the basic confirmed intake-to-accepted-plan UI.
4. Connect protected revisions, variants/dining, bookings and history to the same authorized/versioned state. Add map/weather/nearby and export views through their approved boundaries.
5. Connect final-snapshot evaluation and verify the complete user journeys, including failure/deletion/cleanup cases. Carry out deliberate live/model/browser checks only during authorized Construction.

Relevant checks accompany each part. These are coordination dependencies, not independent units, a dated sprint promise, a code-generation plan or permission to implement. The single unit still passes the approved Functional Design, NFR Requirements, NFR Design, focused local Infrastructure Design and Code Generation gates, followed by whole-product Build and Test.

## 4. Story allocation and coverage plan

Assign every story exactly once to U01, maintaining the existing nine journey groups. Each generated row will identify a primary responsible module, contributing modules, existing requirement IDs, all numbered acceptance criteria and later verification. A primary module is a technical responsibility, not a teammate assignment. Avoid inventing stories for shared support modules; record their real contribution.

| Approved journey | Stories assigned to U01 |
| --- | --- |
| 1. Create an account and reusable profile | US-18, US-19, US-20 |
| 2. Describe and confirm the trip | US-01, US-02, US-21 |
| 3. Discover and assess recommendations | US-22, US-03, US-23, US-04 |
| 4. Compare costs, alternatives and daily plans | US-07, US-41, US-24, US-25, US-05, US-06 |
| 5. Use the plan during the trip | US-14, US-26, US-27, US-28, US-29 |
| 6. Give ratings, confirm changes and recover | US-08, US-30, US-09, US-10, US-11, US-35, US-12, US-13 |
| 7. Track arrangements and share or export | US-31, US-32, US-33, US-34 |
| 8. Keep useful history and control retention | US-36, US-37, US-38, US-39, US-40 |
| 9. Evaluate the product as a team | US-15, US-16, US-17 |

The story text remains authoritative. Do not rewrite, drop or mark any acceptance criterion as passed. Use DA1's component/service traceability to derive the primary/contributor map and validate that every required capability, including supporting repositories/model/adapters, has a home.

All six NFRs stay with U01: local runtime/model; account/evidence/privacy; maintainability; meaningful verification; partial PBT; and finite bounds/measured performance. Assign later verification locations without claiming real tests, provider access or achieved KPIs.

Preserve all fifteen DEF dispositions from DA1. In particular, the ten updated synthetic inputs are now approved at design level; actual team ratings/results are still future work. Keep the specified later gates for price-unit arithmetic, schemas/concurrency, authentication/deletion, voice/provider bounds, scoring/evidence freshness, export/recap behavior, anonymous evaluation accounting, framework selection and workload feasibility. Unit allocation does not resolve those tasks by itself.

## 5. Assessment of all six question categories

| Category | Applicability and evidence | Treatment in this revision |
| --- | --- | --- |
| Story grouping | Applicable: approved stories already use nine journeys; all 41 belong to the same product | Carry that grouping into U01 and review the concrete allocation method through UGR1; no repeat choice of journey organization |
| Dependencies | Applicable: DA1 fixes the fourteen-component graph, scoped repositories and external boundaries | Preserve those permissions in the module matrix. Separate inter-unit transport is N/A with one application unit; UGR1 reviews the translation |
| Team alignment | Applicable: historical UG1=A and the approved execution plan retain shared ownership and meeting-based work allocation | Retain that actual decision; no named-owner question is needed unless the team requests a change through UGR1 |
| Technical considerations | Applicable: local app, shared runtime and selected provider/storage routes already approved | Retain one deployment and one Construction loop; no evidence supports independent deployment/scaling boundaries |
| Business domain | Applicable: the expanded profile, trip, discovery, history/export and evaluation capabilities have DA1 responsibility boundaries | Preserve C01–C14 as internal modules of one travel product; UGR1 reviews this mapping without reopening product scope |
| Code organization | Required multi-unit question is N/A: this remains one application unit | Section 2 provides the concrete extension of the approved single-unit layout for review; all application code remains outside aidlc-docs and examples stay separate |

No unresolved decomposition decision was found that requires re-asking a settled question. UGR1=A explicitly approves the new folder refinements, coverage method and checklist. If UGR1 requests a change affecting boundaries or dependencies, resolve it before generation; return substantive product/design changes to the affected review gate.

## 6. Execution checklist

- [x] URP1 — Read the actual DA1 response, preserve it verbatim, validate explicit approval and complete ADG10/AD-R6/R5.4.
- [x] URP2 — Resume with the approved context, original unit artifacts, final assignment, Units/common rules and existing extension choices; preserve the historical unit plan.
- [x] URP3 — Assess all six categories and prepare the concrete one-unit/fourteen-module proposal, code organization, coverage and coordination approach.
- [x] URP4 — Validate and issue this plan with one blank UGR1, itemized changes and updated audit/state/execution records.
- [x] URP5 — Receive and preserve the team's actual UGR1 answer and any accompanying requested changes.
- [x] URP6 — Analyze completeness/consistency; resolve genuine ambiguity with targeted questions if needed.
- [x] URP7 — Record explicit approval of the resolved revision plan before generation.
- [x] URG1 — Read the approved current plan and relevant context; preserve the prior three unit artifacts before changing them.
- [x] URG2 — Revise unit-of-work.md with U01 responsibilities, C01–C14, approved code organization, shared ownership, quality scope and later-work boundary.
- [x] URG3 — Revise unit-of-work-dependency.md with the one-unit matrix, exact fourteen-module matrix, scoped interfaces, shared resources and integration order.
- [x] URG4 — Revise unit-of-work-story-map.md with all 41 stories assigned once, every acceptance criterion referenced, primary/contributing modules and FR/NFR/DEF coverage.
- [x] URG5 — Validate all boundaries/dependencies, 41 stories/176 criteria, 29 FRs/six NFRs/fifteen DEF items, approved scope, preserved answers/examples and extension applicability.
- [x] URG6 — Validate content/links and any diagrams; update records/checklists and present the three generated artifacts plus an itemized review for separate approval.
- [x] URG7 — Receive and record the actual generated-unit approval; complete the cross-document consistency checkpoint, mark revised Inception complete and STOP before Construction.

URP1–URP7/URG1–URG7, execution UG-R1–UG-R6 and master R5/R6 are complete. UA1 explicitly approved the generated units; final consistency and the repository handoff are recorded. Construction is not authorized or started.

## UGR1 — Approve the revised unit plan?

**Unit of work plan complete. Review the plan in aidlc-docs/inception/plans/unit-of-work-plan.md. Ready to proceed to generation?**

A) Approve the revised U01 plan: fourteen modules, the proposed code locations and integration sequence, shared ownership, nine journey groups, complete story/requirement coverage and retained later verification. Generate the three revised unit documents, then stop for their separate approval. Keep Construction on hold.

B) Request changes before generation. Identify the section and the desired adjustment; include actual names/module IDs only if changing the shared-ownership decision.

X) Other (describe the team's intended approach or any unresolved concern).

~~~~text
[Answer]: A, we approve this revised unit plan.
~~~~

Fill the answer inside the block so it remains visible in Markdown previews. This answer approves the concrete plan only after any requested changes are resolved; it does not approve unseen generated unit documents.

## 7. Extension applicability and preservation

Security Baseline and Resiliency Baseline remain disabled and skipped. Project-specific privacy/security, source integrity and bounded-failure requirements still apply. Partial PBT remains limited to pure functions and serialization round-trips; no extension decision is reopened.

| Rule | Current planning result | Rationale and later obligation |
| --- | --- | --- |
| PBT-01 | N/A | Advisory in partial mode; identify detailed testable properties in Functional Design |
| PBT-02 | N/A | No serialization implementation now; retain round-trip or documented lossy-projection checks for contracts, storage transformations and exports |
| PBT-03 | N/A | No pure-function implementation now; preserve invariants for preferences, money, validation and pure anonymous evaluation |
| PBT-04 | N/A | Advisory; replay/idempotence still needs functional/example checks |
| PBT-05 | N/A | Advisory; no oracle implementation is created |
| PBT-06 | N/A | Advisory; no mandatory stateful/live-provider PBT is added |
| PBT-07 | N/A | Domain generators and reusable boundary inputs belong to later tests |
| PBT-08 | N/A | Shrinking, reproducible failures and CI integration remain later obligations |
| PBT-09 | N/A | Framework selection/configuration remains DEF-05 at NFR/code gates |
| PBT-10 | N/A | Advisory; all 176 scenarios retain meaningful complementary example-test coverage |

No applicable planning-stage extension blocker. No implementation, browser/provider test or security certification is claimed.

Current changes are the three revised unit artifacts, their review/UA1 and necessary approval/status records. Their original November versions were preserved in audit.md before revision. Preserve all product behavior, original team answers, examples and rules. No code, test execution, runtime data, setup, provider actions, new chat, commit or push.

After the generated unit package is separately approved, stop before Construction as requested. The final assignment's later Construction/new-chat/Build-and-Test obligations are context for the next authorized phase, not permission to start it now.

## Historical UGR1 approval and generated-review issuance checkpoint

- Plan approval recorded: 2026-12-10T18:49:43Z
- Exact UGR1=A is complete and unambiguous; no requested changes or follow-up needed. The full received plan and prior three artifacts are archived in audit.md.
- Generated review recorded: 2026-12-10T19:00:25Z
- All three artifacts now cover U01/C01–C14, all 41 stories/176 criteria, the exact 25 dependency permissions and all FR/NFR/DEF obligations. Content/coverage/preservation checks complete; no runtime test claim.
- Review [the itemized package](inception-revision-units-review.md) and answer [UA1](inception-revision-units-approval-questions.md). Generated-artifact approval and the final consistency/stop checkpoint remain pending. Construction is on hold.

## UA1 final approval and revised Inception completion

- Actual UA1=A recorded 2026-12-10T19:08:08Z; full received question/answer preserved visibly in audit.md.
- URG7/UG-R6/R5.6/R5.6b/R6 complete after the consistency checks in [the completion review](inception-revision-completion-review.md).
- All current Inception stages are approved. Stop boundary observed: no Construction, runtime test, setup, provider action, new chat, commit or push.

## Historical November plan — preserved verbatim

The following is the complete earlier plan and its actual UG1/UG2 answers/approvals. Its completion claims refer only to the November milestone. Read the current sections above for the December revision gate.

~~~~text
# Unit of Work Plan and Team Questions

Status: Units plan approved through UG1=A and UG2=A, recorded 2026-11-25T02:12:10Z. All three generated artifacts separately approved with "approve and finish inception ", recorded 2026-11-25T02:27:53Z. P1–P7/G1–G7 and Inception are complete; work stopped before Construction.

Please discuss both questions and fill each `[Answer]:` with your actual choice. For B in UG1, include names and module IDs; for requested changes or Other, include the concrete change. No answer is preselected. UG2=A approves this plan only after UG1 is complete and any conflicts are resolved. The generated unit documents will have a separate final review.

## 1. Scope and evidence

Keep one application unit, **U01 — Cultural Travel Planner**, containing the entire local product. The installed [Units rule](../../../.aidlc-rule-details/inception/units-generation.md) defines a monolith as one unit with logical modules. Nine modules do not mean nine deployments, services, Construction loops or teammate assignments.

Use the approved [design](../application-design/application-design.md), [components](../application-design/components.md), [methods](../application-design/component-methods.md), [services](../application-design/services.md), [dependency matrix](../application-design/component-dependency.md), [requirements](../requirements/requirements.md), [stories](../user-stories/stories.md), [personas](../user-stories/personas.md), [execution plan](execution-plan.md), and the existing-example reverse-engineering records. Preserve all 19 FRs, six NFRs, 17 stories and 59 acceptance scenarios. This stage groups that scope; it does not introduce new product features or change the approved providers, limits, budget, privacy or revision rules.

The workspace was routed through limited Brownfield analysis because a standalone teaching example exists. The product itself is new: preserve `examples/trip-validation/` and propose a separate application package. Application code remains outside aidlc-docs. Document organization follows the single-unit structure pattern in [code-generation.md](../../../.aidlc-rule-details/construction/code-generation.md); reading that structure reference does not start Construction.

## 2. Proposed module and code organization

Every path in this section is proposed future code under the repository root, not a file created by this plan. Keep component IDs C01–C09 as module identifiers to avoid a second competing catalog. Shared data definitions and the startup wiring are support code within U01, not new business modules.

| Module | Proposed code location | Responsibility and boundary |
| --- | --- | --- |
| C01 Desktop UI/API | `src/travel_planner/web/`, `src/travel_planner/templates/`, `src/travel_planner/static/` | Local FastAPI/Jinja2 interface, accessible chat/cards and typed commands; calls C03 |
| C02 Preferences | `src/travel_planner/preferences.py` | Pure required-field, date and budget validation; confirmation rules |
| C03 Trip coordinator | `src/travel_planner/coordinator.py` | Python-guided intake/generation/revision/new-trip/evaluation flow; coordinates other modules |
| C04 Model adapter | `src/travel_planner/adapters/model.py` | Planned Ollama/OpenAI-client boundary; bounded proposals only |
| C05 Search/evidence adapter | `src/travel_planner/adapters/search.py` | Tavily baseline/activity calls; evidence batches, no canonical state mutation |
| C06 Currency | `src/travel_planner/currency/` | Separate ECB acquisition and pure arithmetic so C07 cannot fetch rates |
| C07 Itinerary validation | `src/travel_planner/validation/` | Pure source/locality, schedule, budget, distinctness and revision-preservation checks |
| C08 Ephemeral sessions | `src/travel_planner/sessions.py` | Server-owned state, source registry, pinned caches, counters, versions and operation guards |
| C09 Team evaluation | `src/travel_planner/evaluation/` | Separate pure record projection/KPIs from link checks and ratings-file I/O |
| Shared support, within U01 | `src/travel_planner/contracts.py`, `src/travel_planner/config.py`, `src/travel_planner/main.py` | Shared typed objects, runtime configuration and app startup wiring; no duplicate business rules |
| Verification, within U01 | `tests/unit/`, `tests/api/`, `tests/integration/`, `tests/property/`, `tests/fixtures/` | Later tests and synthetic fixtures; PBT framework remains deferred |
| Nonsecret configuration | `config/` if a configuration file is needed | Keep secrets in runtime environment variables; do not add a second dependency manager or provider |

Startup wiring may instantiate modules and supply dependencies, but request handling must still obey the approved calls: C01 to C03; C03 to C02/C04/C05/C06/C07/C08/C09; C07 to C06's pure arithmetic only. Shared contracts/configuration do not import service implementations. No internal network transport or separately released shared library is proposed. Exact helper-file splits and dependency-injection mechanics belong to later design/code planning.

U01 has no other application-unit dependencies: its unit-level matrix will have one row/column with no self-dependency. The separate internal-module matrix will preserve the approved acyclic graph. Ollama, Tavily, ECB and public source-link checks are external integration boundaries, not additional units of work. The anonymous ratings file is the approved local output, not a database service.

## 3. Story grouping and integration proposal

Keep the approved user-journey organization. The generated story map will assign each story exactly once to U01, with a primary coordinating/responsible module and all contributing modules. A primary module is a design responsibility, not a person's assignment. One unit does not mean one indivisible task or one person doing all the work.

| Approved journey | Stories to map to U01 | Main collaboration areas |
| --- | --- | --- |
| Confirm the trip | US-01, US-02 | UI, preference rules, coordinator, model interpretation and sessions |
| Discover and review | US-03, US-04, US-05, US-06, US-07 | Evidence/model adapters, currency, validation, coordinator and UI |
| Give feedback and revise | US-08, US-09, US-10 | UI, sessions, coordinator, evidence reuse and preservation validation |
| Start a different trip | US-11 | Confirmation, UI, coordinator and session reset |
| Recover and use the interface | US-12, US-13, US-14 | Bounded failures, session provenance and accessible UI |
| Evaluate the MVP | US-15, US-16, US-17 | Final-snapshot projection, link checks, metrics and cleanup |

For later implementation coordination, propose this dependency order within the single unit: establish shared contracts and pure rules; add isolated session/provider boundaries with fakes; integrate the coordinator and UI through the approved user journeys; connect final-snapshot evaluation and verify the complete flow. Add relevant checks with each part rather than waiting until the last part. This is a planning dependency order, not a Construction code-generation plan, sprint commitment or authorization to implement.

All six NFRs remain obligations of U01: NFR-01 local runtime/planned model, NFR-02 privacy/trust, NFR-03 maintainability/contracts, NFR-04 example/API/integration verification, NFR-05 partial PBT, and NFR-06 bounds/measured performance. The generated map will show their contributing modules and later verification locations. Keep DEF-01–03 resolved at design level and retain actual evaluation/rate verification later; preserve remaining detailed DEF-04 work and DEF-05–07 verification without inventing successful tests or provider access.

## 4. Assessment of every required question category

| Category | Applicability and evidence | Question or explicit reason for no new decision |
| --- | --- | --- |
| Story grouping | Applicable; S2=A already chooses journeys, all 17 stories belong to the one approved product | UG2 reviews the concrete unit/module mapping proposal; no repeat choice of story organization |
| Dependencies | Applicable; approved component-dependency.md fixes typed internal calls and provider boundaries | UG2 reviews translation into one unit and internal modules; separate inter-unit transport is N/A because there is only one unit |
| Team alignment | Applicable; README specifies equal contributions, frequent meetings and division of work; Sophia operates shared Inception sessions | UG1 decides whether unit records retain shared ownership or record named module owners now; the operator role does not imply technical ownership |
| Technical considerations | Applicable, already settled by NFR-01 and Application Design: one local deployment and shared runtime/resources | UG2 preserves those constraints; no separate deployment/scalability question because no component has an approved independent deployment requirement |
| Business domain | Applicable; personalized trip planning and its team evaluation support are one product, with the approved nine responsibility boundaries | UG2 reviews the boundary; no new bounded-context choice is needed and evaluation does not become a separate product/service |
| Code organization | The mandatory question category is for greenfield multi-unit projects, which this is not | No multi-unit deployment question. Nevertheless, section 2 supplies a concrete new-product code strategy for UG2 review; examples stay separate and unchanged |

## Question UG1 — Team ownership recorded in the unit documents

How should module ownership be recorded for later Construction?

A) Shared team ownership, with specific work divided in team meetings as described in README. Do not assign permanent module owners now. Sophia remains the shared-session operator, not the assumed owner of every module. (Recommended; preserves the current collaboration plan.)

B) Record named module owners now. After the answer tag, list the actual teammate name(s) for each C01–C09 module; shared ownership is allowed if explicitly named. Team review and equal contribution still apply.

X) Other (describe the ownership arrangement after the answer tag).

[Answer]: A

## Question UG2 — Approve this concrete unit plan

With the ownership choice in UG1, is this plan ready for generation of the three unit documents?

A) Approve U01, the nine-module mapping, proposed folder layout, dependency/story treatment, verification obligations and checklist below. Generate the three documents, then present them for separate final approval. This does not authorize Construction.

B) Request changes before generation. Describe the specific unit/module, folder, dependency, story-mapping or plan change after the answer tag.

X) Other (describe the requested approach after the answer tag).

[Answer]: A

## 5. Execution checklist

- [x] P1. Record the actual Application Design approval; mark its G10 and stage complete.
- [x] P2. Load the approved requirements/stories/design, existing-example context, Units/common rules and current extension configuration.
- [x] P3. Evaluate all six question categories; prepare the concrete one-unit proposal and context-relevant questions.
- [x] P4. Validate this plan, save it with blank answer tags, preserve a verbatim issued snapshot in audit.md, and present the plan and updated records.
- [x] P5. Receive and append both actual team answers and any accompanying approval/change request with actual recording timestamps.
- [x] P6. Analyze completeness, ambiguities and conflicts; obtain and record targeted follow-ups only if needed.
- [x] P7. Record explicit approval of the resolved plan before generation. UG2=A can provide this approval when the other answer is complete and consistent.
- [x] G1. Read the complete approved plan and relevant context before executing its next uncompleted generation step.
- [x] G2. Generate `aidlc-docs/inception/application-design/unit-of-work.md` with U01 scope, module responsibilities, code organization, actual ownership decision and later-work boundary.
- [x] G3. Generate `aidlc-docs/inception/application-design/unit-of-work-dependency.md` with the one-unit matrix, internal-module matrix, external boundaries and dependency/integration order.
- [x] G4. Generate `aidlc-docs/inception/application-design/unit-of-work-story-map.md` mapping all US-01–US-17 exactly once to U01, primary/contributing modules, FR/NFR coverage and later verification obligations.
- [x] G5. Validate boundaries and acyclic calls; confirm all 17 stories, 19 FRs, six NFRs and seven DEF dispositions are covered, with no invented owner, answer, approval or implementation result.
- [x] G6. Validate Markdown/links and any diagrams with text alternatives; check preservation of examples/answers/product scope; update checkboxes, state and audit; present all three generated documents and records for final approval.
- [x] G7. Receive and record actual Units Generation approval, mark this stage and Inception complete, and STOP before Construction. If changes are requested, revise and present again rather than claim approval.

## 6. Extension compliance and preservation

Security Baseline and Resiliency Baseline are N/A because the team disabled them (C5=B and Q17=B); their full rules are not reloaded/enforced. Project-specific protections remain requirements. Partial PBT remains limited to pure functions and serialization round-trips.

| Rule | Current planning status | Reason and later obligation |
| --- | --- | --- |
| PBT-01 | N/A | Advisory; detailed property identification is later Functional Design |
| PBT-02 | N/A | No serialization implementation/tests now; U01 contracts and pure record projection retain later round-trip checks |
| PBT-03 | N/A | No pure-function implementation/tests now; preferences, currency, validation and pure evaluation retain invariant checks |
| PBT-04 | N/A | Advisory; request idempotency still needs later functional/example checks |
| PBT-05 | N/A | Advisory; no oracle implementation created |
| PBT-06 | N/A | Advisory; do not expand partial mode into mandatory stateful/live-model PBT |
| PBT-07 | N/A | Domain generators are later test work; planned test utilities remain shared within U01 |
| PBT-08 | N/A | Shrinking, failure seeds and CI integration are later Construction obligations |
| PBT-09 | N/A | Framework selection remains DEF-05 for later NFR/design; no dependency is installed |
| PBT-10 | N/A | Advisory; all 59 story scenarios and complementary example-test obligations remain |

No applicable extension blocker. This is a planning applicability assessment, not completed testing. Preserve existing examples, all actual answer text and the root input-document content. Make status-only approval updates in existing workflow records where needed. Append to audit.md; never replace its existing history. No ratings file, new code, runtime tests, dependency installation, commit or push is part of this stage.

## 7. Approval and stop boundary

**Unit of work plan complete. Review the plan in aidlc-docs/inception/plans/unit-of-work-plan.md. Ready to proceed to generation?** Record the answer in UG2, after answering UG1.

The installed Units rules require explicit plan approval before generation. After the generated unit documents receive their separate approval, follow the user's stop instruction: end Inception before Construction. The generic rule template's suggestion to continue to Construction is overridden by that explicit boundary. Do not begin Functional Design, NFR stages, code generation or implementation tests.

## Received answers and plan approval

Recorded 2026-11-25T02:12:10Z: UG1=A retains shared team ownership and work assignment in meetings; UG2=A approves this concrete plan for generation. Both original answer lines remain unchanged, including whitespace. The full received file is preserved in audit.md. No ambiguity or follow-up is necessary. The earlier proposal/question wording is retained as issued context. Only the three planned unit documents will be generated; their final approval and the Inception stop remain separate.

## Generated artifacts and final review checkpoint

At the review recorded 2026-11-25T02:21:55Z, P1–P7 and G1–G6 were complete and G7 awaited actual final approval. That approval has now been received and G7 is complete. UG1/UG2 still contain the exact received A answers; their question/proposal wording is retained as historical context.

| Generated artifact | Review content |
| --- | --- |
| [unit-of-work.md](../application-design/unit-of-work.md) | U01 definition, nine modules, shared ownership, approved code organization and later-work boundary |
| [unit-of-work-dependency.md](../application-design/unit-of-work-dependency.md) | One-unit matrix, approved acyclic nine-module matrix, handoffs, provider/storage boundaries and future integration order |
| [unit-of-work-story-map.md](../application-design/unit-of-work-story-map.md) | All 17 stories assigned once, 59 existing scenarios, primary/contributing modules, 19 FRs/six NFRs and seven DEF dispositions |

Changes this interaction: created only the three unit artifacts; recorded actual answers/plan approval and advanced this checklist; updated [execution plan](execution-plan.md), [startup checkpoint](startup-plan.md), [state](../../aidlc-state.md) and appended [audit](../../audit.md). No root input, existing requirement/story/design, example or actual-answer content was changed. Primary-module assignments are generated design detail within the approved plan, ready for this review, not invented named team assignments.

Validation passed: 41 protected files unchanged; audit's original byte prefix unchanged; full received plan snapshot and raw answers preserved; all planned code locations represented; Markdown tables/fences/local links checked; unique story/requirement/NFR/DEF coverage checked; module matrix identical to the approved design and acyclic. New documents use tables/text and introduce no new diagrams. Existing execution-plan Mermaid receives status-label updates only with structural checks; no graphical render claimed. git diff --check passed. No application tests, live provider calls, source/test/config directories, dependency installation, ratings file, commit or push.

Extension review: Security/Resiliency disabled and skipped. PBT-01–PBT-10 are individually N/A at this documentation stage, with rationale and later obligations in unit-of-work.md; no applicable blocker.

Final decision received: "approve and finish inception ", recorded 2026-11-25T02:27:53Z. This separately approves the generated package and completes G7. UG2's earlier approval covered the plan. Work has stopped before Construction.

## Inception completion recorded

- Actual final user input: "approve and finish inception "
- Actual UTC recording timestamp: 2026-11-25T02:27:53Z.
- All three unit artifacts explicitly approved; P1–P7/G1–G7 are complete.
- All seven Inception stages are complete, with approvals recorded where required.
- [State](../../aidlc-state.md), [execution plan](execution-plan.md), [startup checkpoint](startup-plan.md) and [audit](../../audit.md) record the completed boundary. Artifact content/answers are preserved; only approval/status records change in this interaction.
- Construction and Operations remain unstarted. No implementation, tests, new commit, push or submission performed by this completion.
~~~~

