# Application Design Plan and Team Questions

Status: Revised Application Design plan and generated documents approved through ADR1–ADR7/DA1. Units now approved through UGR1/UA1; revised Inception complete. Construction NOT STARTED.

Current-reading note: Dated issuance/review checkpoints below retain their original states. All revised Inception gates have now passed; see the [completion review and handoff](inception-revision-completion-review.md). Historical pending-gate descriptions are not current instructions.

## Current review — all seven answers received

The team approved the revised requirements/input documents through RA1, stories/personas through SA1, and workflow through WA1. This plan carries those decisions forward. Its new recommendations are proposals; no new answer or provider access is assumed.

All seven **ADR1–ADR7** answers are now received and preserved in their visible text blocks. ADR7 approves this plan using the other six answers; approval of the resulting design documents is separate. See the [received-answer analysis](inception-revision-application-design-answer-review.md). The original **AD1–AD6** answers remain historical and do not need answering again.

This is the plan/question gate required by the installed [Application Design rules](../../../.aidlc-rule-details/inception/application-design.md). After all answers are complete and consistent and the plan is explicitly approved, the assistant may revise the five design documents, show every change, and stop for their review. Units revision has its own later gates. No setup, application code, runtime tests, account creation, purchase, email sending, commit or push is authorized here.

## Basis, scope and retained decisions

Read together: [requirements](../requirements/requirements.md), [stories](../user-stories/stories.md), [personas](../user-stories/personas.md), [approved execution plan](execution-plan.md), [revision answer review](../requirements/inception-revision-answer-review.md), [README](../../../README.md), [vision](../../../vision.md), [technical environment](../../../tech-env.md), the final assignment, existing-example analysis and the five historical design artifacts.

Use Comprehensive depth for the changed cross-cutting architecture, while keeping one local modular application. This stage defines responsibilities, interfaces, services and dependencies. Detailed business algorithms and implementation belong to the assigned Construction design stages.

The approved December requirements supersede conflicting November defaults. In particular, preserve:

- Python 3.12, FastAPI/Pydantic/Jinja/HTML/CSS/JavaScript; planned Qwen3 4B through Ollama's OpenAI-compatible API and the OpenAI Python client, with untested qwen3:8b fallback. Original AD1=A still means Python-guided, bounded orchestration. Original AD2=A still means a waiting/error display with one open operation request; feasibility remains DEF-15.
- One destination, 1–10 days, solo or groups, confirmed preferences and three travel modes. Accounts, verified email, saved profile/history, adaptive English text/conditional voice, itinerary variants, dining/lodging, maps, weather, nearby suggestions, checklists, read-only sharing and calendar export remain the approved scope.
- Per-person whole-trip activity/lodging/food budgets, party totals and expense splits; dated ECB conversions, source/price-unit labels, unknown prices excluded from verified totals and no silent category transfer. Missing budget conversion pauses generation/revision and preserves accepted state.
- Shared discovery allowance min(2 × trip days, 10) attempts with up to five results each, including variants, revisions, retries and translated queries. A separate up-to-ten baseline runs once and is reused. Changing the browser session or restarting the server cannot reset a saved trip's allowance. Known-source verification, geocoding and weather cannot become extra discovery searches.
- Source ownership/evidence checks, local criteria and mode-specific baseline rules, 2–4 distinct activities per day as a target with honest shortfalls, destination-local scheduling and buffers. Preserve booked/completed/locked items and unaffected preferences; ratings and locks have separate meanings.
- Temporary sessions and working evidence expire after two inactive hours, excluding active operations, and clear on restart. Selected durable profile/trip/history/provenance/quota/version data survives as approved. No retained raw audio, full conversation or continuous location history. Private feedback stays outside anonymous evaluation exports.
- Ten synthetic evaluation inputs, New York City/London/Paris in the approved 4/3/3 distribution. Evaluation uses actual team results and the approved anonymous fields/denominators; no invented ratings, successful integrations or performance claims.

No selected feature is removed to simplify the design. Provider or transport choices that affect an approved input are explicitly identified below and will be shown again with the generated package.

## Execution checklist

- [x] ADP1 — Validate actual WA1, record its exact answer and complete WPR8/R5.2.
- [x] ADP2 — Read the approved revised context, historical design, relevant rules and extension configuration; preserve the original plan before editing.
- [x] ADP3 — Assess all five design-question categories and document current primary-source checks for proposed integrations.
- [x] ADP4 — Prepare and validate this concrete plan, seven unanswered questions, retained decisions, deferrals and review boundary; update audit/state/progress records.
- [x] ADP5 — Receive and preserve the seven actual answers verbatim.
- [x] ADP6 — Analyze every answer for missing details, contradictions or ambiguity; collect only necessary clarifications.
- [x] ADP7 — Record explicit approval of the resolved plan. ADR7=A can supply this only after the other answers are complete and consistent.
- [x] ADG1 — Preserve prior artifact versions; resolve the selected high-level choices and map all remaining deferrals to their proper stages.
- [x] ADG2 — Revise application-design/components.md with component responsibilities and interfaces.
- [x] ADG3 — Revise application-design/component-methods.md with method signatures, purposes and typed inputs/outputs; defer detailed algorithms.
- [x] ADG4 — Revise application-design/services.md with service flows and orchestration.
- [x] ADG5 — Revise application-design/component-dependency.md with dependencies, communication patterns, validated diagrams and text alternatives.
- [x] ADG6 — Revise application-design/application-design.md with the consolidated design, revised ten synthetic fixtures, decision provenance and remaining verification.
- [x] ADG7 — Reconcile only documents affected by actual selected choices, including the ADR3 transport wording if applicable, and itemize every change.
- [x] ADG8 — Validate all 29 FRs, six NFRs, 41 stories/176 scenarios and fifteen DEF items, ownership/privacy/quotas, contracts, content and extension applicability.
- [x] ADG9 — Update audit/state/checklists and present every revised artifact plus an itemized review for the separate generated-design approval.
- [x] ADG10 — Receive and record that separate approval before Units revision planning. Keep Construction on hold.

AD-R1 and AD-R2 in the execution plan and master R5.3 are complete. Actual plan approval is recorded at 2026-12-09T23:32:55Z; DA1 generated-design approval is recorded at 2026-12-10T18:41:59Z. AD-R6/R5.4 are complete.

## All five design categories assessed

| Required category | Current treatment proposed for review | Decision point |
| --- | --- | --- |
| Component identification | Keep one app; decide how to separate expanded identity/profile/trip/history/export/geography responsibilities | ADR1 |
| Component methods | Typed commands and display results; backend-owned IDs, request/version checks, explicit unavailable/conflict outcomes | Shared contract proposal below; ADR7 |
| Service layer | Retain Python-guided orchestration; distinguish interview, discovery/verification, variants/revision, saved-data and export operations | ADR1 and ADR7 |
| Dependencies | Internal typed calls; provider/storage adapters; pure rules independent of network and persistence | ADR2–ADR5 and ADR7 |
| Design patterns | Modular app, adapters, repositories, deterministic validators, atomic accepted-state changes and sanitized exports | ADR1, ADR2, ADR6 and ADR7 |

All categories apply. Existing model/orchestration/progress and local deployment choices are retained, not re-opened.

## ADR1 — How should the expanded app be organized?

Both options deliver all approved features in one local app, with Python controlling model/search actions. A component here means an internal part of the app, not another server.

A) Give the new account/profile, saved-trip/history, export and location/weather responsibilities clear internal boundaries. Keep a small coordinator that calls them and keep reusable validation rules separate. This makes the added features easier to test and trace. (Recommended)

B) Keep the original nine broad components and expand their responsibilities to include the new features. There are fewer top-level parts, but larger components and more internal coordination to document.

X) Other (describe the desired organization without assigning unconfirmed work to teammates).

~~~~text
[Answer]: A, we want the added features to be easier to trace.
~~~~

## ADR2 — Where should saved accounts, profiles and trips be stored locally?

Both options keep private saved data on the demo computer, separate it from temporary sessions, support deletion, and keep it out of Git. Neither introduces cloud storage or a new product feature.

A) SQLite: a local database file with no separate database server. Use a storage layer so the rest of the app does not depend directly on the file format. This is a reasonable starting point for one local class app; simultaneous writes still need coordination. (Recommended)

B) PostgreSQL running locally: a separate database service with additional installation, configuration and cleanup work.

X) Other (name the local storage approach and why it is needed).

~~~~text
[Answer]:A, we don't want the rest of the app to depend directly on the file format.
~~~~

These setup differences are documented by [SQLite](https://www.sqlite.org/whentouse.html) and [PostgreSQL](https://www.postgresql.org/docs/current/tutorial-arch.html). The recommendation is a design judgment for this project's local scope, not a measured performance result. Exact schemas, transactions and authentication storage controls will be designed before code.

## ADR3 — How should real email verification codes be delivered?

Both options require a sender the team is allowed to use. A code printed on the developer's screen does not satisfy the approved real-email verification requirement. Provider access and actual delivery will be tested during authorized Construction.

A) Use a team-permitted email service through authenticated SMTP with TLS encryption. After A, name the intended service and say whether access is verified or only planned; do not enter passwords or keys. This is the recommended route **if the team has a permitted sender**. It also approves a narrow wording change: permit encrypted SMTP for verification mail while keeping external HTTP APIs on HTTPS; never fall back to unencrypted mail transport.

B) Use Resend's HTTPS email API with a sending domain the team controls and can verify. After B, say whether the domain and service access are available or only planned; do not enter keys. This retains the existing HTTPS-only external API wording but requires domain setup.

X) Other (name another supported real-email route, or state that no sender is available yet so the unresolved dependency can be addressed explicitly).

~~~~text
[Answer]: A, we want the provider to be Gmail. The access is "planned" as we haven't configured the account yet. 
~~~~

Python supports [SMTP over TLS](https://docs.python.org/3.12/library/smtplib.html); this does not establish permission to use a particular mail account. Resend requires a [verified domain for normal sending](https://resend.com/docs/dashboard/domains/introduction); its [test domain sends only to the account owner's address](https://resend.com/docs/knowledge-base/403-error-resend-dev-domain), which is insufficient for general account verification.

If A is chosen, the generated review must show the corresponding narrow NFR-02/technical-environment transport edit. Sender permission, secrets handling, verification expiry/attempt limits, resend controls and anti-abuse behavior remain explicit NFR/Construction checks under DEF-08. Choosing a route does not create an account, buy a domain or send any email.

## ADR4 — Which map and location-lookup route should we design for?

Both options show sourced locations, label uncertainty and keep a readable list if maps or coordinates are unavailable. Location lookup is for an already-known public place/address, not for discovering extra activities or tracking the traveler.

A) Leaflet maps with OpenStreetMap public tiles and narrowly scoped public Nominatim location lookup. Recommended for a modest class demo **only if the team deliberately accepts the policies below**. Keep the provider configurable, cache results and coordinate team runs to respect the whole-app limit.

B) A Mapbox map with Mapbox geocoding. Requires a token and review of account access, usage charges and storage permission. Its geocoding results must be used with a Mapbox map. Saving returned coordinates requires the permanent-storage route, currently requiring a credit card on file or an enterprise contract; temporary results may not be cached. No account, billing or purchase action is authorized by this answer.

X) Other (name a map/geocoding route and any known access constraints).

~~~~text
[Answer]: A, this makes the most sense for our demo given we build the limits into the app.
~~~~

**Read before choosing A: [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/).** The team must make an informed developer choice and accept responsibility for compliance. Public use is limited to modest user-triggered requests, at most one request per second across the whole app, with identifying headers, attribution and caching. No autocomplete, systematic area/POI sweeps, periodic/background lookup, details scraping or confidential/personal inputs. Send only public destination/venue address information; not account data, home addresses or live traveler coordinates. Access can be withdrawn; the provider must be switchable. Detailed request/cache bounds are DEF-10 work before integration.

[OSM's tile policy](https://operations.osmfoundation.org/policies/tiles/) additionally requires visible attribution, appropriate browser headers and caching, and prohibits bulk downloading/prefetch; service is best-effort. [Leaflet documentation](https://leafletjs.com/examples/quick-start/) explains the map-library integration; no library version is selected here. Option B's access/storage/map restrictions come from [Mapbox's geocoding documentation](https://docs.mapbox.com/api/search/geocoding/). Geocoding coverage and coordinate quality remain untested for both choices.

## ADR5 — Which weather source should we design for?

Both options show sourced, dated weather only when the provider actually covers the trip dates. Outside coverage or on failure, the app says weather is unavailable and preserves the itinerary; it does not invent a forecast or change bookings.

A) Open-Meteo for the class app's noncommercial weather use, with attribution and provider/request limits. (Recommended)

B) OpenWeather with a team-provided account/key and a reviewed API plan. Check coverage, access and any charges before integration; no free quota or student entitlement is assumed.

X) Other (name the source and any known access requirements).

~~~~text
[Answer]: A, since it's a noncommercial use.
~~~~

See [Open-Meteo's forecast documentation](https://open-meteo.com/en/docs) and [noncommercial-use terms](https://open-meteo.com/en/terms), and [OpenWeather's API catalogue](https://openweathermap.org/api). The recommendation reflects this project's educational scope. It does not guarantee future-date coverage or service availability. DEF-10 retains exact cache/freshness/request bounds and actual integration checks.

## ADR6 — What should friends receive when an organizer shares a trip?

The approved scope is read-only sharing or export. Recipients cannot edit the trip or account; the app does not send messages or create public hosting. Both options remove profile, account, feedback and other private data from the exported view. The organizer chooses how to send the resulting file.

A) Download a static, read-only HTML trip file with no active scripts. It contains the selected itinerary, useful source links and cost/uncertainty labels, and opens in a browser. (Recommended)

B) Provide a print-friendly read-only view for the organizer to save as a PDF through a supported browser's print dialog. Verify the chosen demo browser can produce the intended PDF; no server PDF tool is selected automatically.

X) Other (describe the read-only format and access expectations).

~~~~text
[Answer]: A, we want the dile to appear in a browser. 
~~~~

Copies that have already been downloaded, sent or printed cannot be revoked by deleting data inside this local app. Both options must explain that limit. Neither creates a live public share link.

Separately, this plan proposes **.ics calendar-file download** using the [iCalendar standard](https://www.rfc-editor.org/info/rfc5545/) for the already-approved import workflow. ADR7 reviews this default. It does not add OAuth or calendar synchronization. Source labels, destination time zones, updated-file/import-duplicate behavior and target calendar-client checks remain DEF-13 detailed work. [Browser printing](https://developer.mozilla.org/en-US/docs/Web/API/Window/print) opens a print dialog; Save as PDF support and layout must be checked on the actual demo setup.

## Shared design proposal reviewed through ADR7

These are proposed high-level contracts and work to perform after approval, not generated artifacts or additional team decisions.

### Responsibilities and interfaces

- Identify boundaries for browser/API and conditional speech, accounts/verification, durable profiles/history, adaptive preferences, trip coordination, model calls, discovery/evidence verification, rates/arithmetic, deterministic validation, location/weather, storage and exports/evaluation. ADR1 determines their grouping; exact names, signatures and unit assignments are not selected yet.
- Keep internal calls typed and in-process. Provider adapters isolate network access; repositories isolate storage. Deterministic rules and serialization must be testable without live services. No arbitrary model-generated code, URLs or actions execute.
- Distinguish authenticated commands from sanitized display/export results. Carry opaque session/trip/source IDs, request IDs and expected versions where needed. The backend checks the authenticated owner and trip/source relationship; knowing an ID never establishes access.
- Accept model/browser proposals only against canonical saved and temporary state. Apply successful changes atomically after validation; stale edits, duplicate requests, failures and unavailable providers have explicit outcomes. Persist quota/version/provenance changes as needed so retries/reloads/restarts cannot bypass limits or count one action twice.
- Define state boundaries for working evidence, saved selected evidence, chosen itinerary, unselected variants, profile/history, ratings/locks/bookings and anonymous evaluation projections. Retained source evidence is historical provenance, not proof that a venue remains available.
- Separate units and certainty in price, duration, coordinates, opening hours and exchange-rate types. Use immutable validation context for accepted preferences, source ownership, baseline, rate snapshot and protected activities.
- Retain one open generation/update request from original AD2; return safe progress/error results without inventing a background queue. Exact authentication library, credential transport, schemas and transaction mechanics remain explicit Functional/NFR Design work.

### Service flows and provider boundaries

- Describe registration/email verification/sign-in and profile edits; adaptive text/conditional voice interview and confirmed summary; bounded discovery and consequential-claim verification; hotel/itinerary variants and selection; protected revision previews and acceptance; saved-trip recovery/deletion; maps/nearby/weather; sharing/calendar/history/recaps; and anonymous team evaluation.
- Keep all approved seven-factor relevance/evidence considerations and explainable results. Define component inputs/outputs now; scoring weights, missing-evidence rules and numeric verification-fetch/link-check limits belong to DEF-11 before code.
- Keep translated/local-language evidence grounded in original sources, with the English interface and approved essential-claim checks. Do not treat accessible URLs as factual verification.
- Use an explicit user action for any new nearby search and charge the shared discovery allowance. Page-open location permission may filter/reorder cached candidates under the approved rules; it does not enable background tracking or a new search allowance.
- Protect booked/completed/locked items and show confirmed changes. Exact changed-preference invalidation, conflict handling, party/room/night/category arithmetic and revision counting remain detailed DEF-03/04/12/14 work.

### Ten revised synthetic evaluation inputs

After approval, revise the ten fixture inputs while preserving NYC/London/Paris 4/3/3 and the approved traveler personas. Cover solo/group trips, the 1–10-day range, three modes, booked/unknown lodging, category budgets/currencies, adaptive conversation, conditional voice/text fallback, weather unavailable/outside coverage and protected revisions.

The generated design must show the concrete fixture values and expected constraints for review. Do not invent actual recommendations, ratings, successful outcomes or completed runs. Boundary/failure checks supplement the ten profiles; they do not replace real evaluation rounds. Fixture inputs/private account context must not leak into the anonymous ratings record.

### Remaining detailed work and honest verification limits

| Deferral | What this design stage should settle | What remains later |
| --- | --- | --- |
| DEF-01 | Concrete revised ten input fixtures and coverage | Actual evaluation rounds and measured outcomes |
| DEF-02 | Preserve ECB adapter contract and approved source | Actual download/parser/failure checks during Construction |
| DEF-03 | Price/category/party-unit and rate-snapshot interface boundaries | Detailed arithmetic, snapshot changes and deterministic tests |
| DEF-04 | Components, ownership, temporary/durable state and command/version contracts | Exact schemas, normalization, invalidation and transaction algorithms |
| DEF-05 | Isolate pure rules/serialization for approved partial PBT | Framework/version selection and configured meaningful properties |
| DEF-06 | Keep planned model/fallback and bounded adapter | Actual laptop quality, memory and latency/fallback checks |
| DEF-07 | Document selected provider dependencies and known access limits | Account/quota/cost/license/version verification before integration |
| DEF-08 | Storage/email route, identity boundaries, saved-data deletion and sharing model | Authentication library, verification/expiry/resend controls and actual delivery/cleanup checks |
| DEF-09 | Conditional English speech boundaries, consent notice and text fallback | Exact browser/device support, microphone lifecycle and actual checks |
| DEF-10 | Map/geocoding/weather route and explicit unavailable outcomes | Coordinate/freshness/cache/request/radius rules and actual access |
| DEF-11 | Discovery versus verification/scoring responsibilities and evidence contracts | Weights, missing evidence and numeric fetch/link-check bounds |
| DEF-12 | Variant/selection/protected-revision interfaces | Detailed room/night/party pricing, booking conflicts and totals |
| DEF-13 | Sharing/calendar format and export/history responsibilities | Calendar timezone/duplicate behavior, recap windows and tested clients |
| DEF-14 | Anonymous projection and event-accounting boundary | Exact minimal schema, counting rules and deterministic KPI checks |
| DEF-15 | Preserve old bounds and flag feasibility across expanded scope | Reassess in NFR Design; review any change before dependent code and measure later |

The existing model/search/rate/operation limits remain in force pending a reviewed change: model call 120 seconds; search/rate call 30 seconds; generation/update 300 seconds; at most twelve model calls including retries per operation. Provider-specific limits must be defined before dependent code. This plan does not claim the expanded workload fits these bounds.

## ADR7 — Approve this Application Design revision plan?

A) Approve this plan, its shared contract/fixture approach and .ics default, using our actual ADR1–ADR6 choices. Once all answers are complete and any ambiguity is resolved, revise the five design artifacts and show every affected-document change for a separate approval. Keep Construction on hold.

B) Request changes before approving this plan. State which proposal, default, planned artifact, fixture coverage or deferred decision should change.

X) Other (describe the team's intended next step).

~~~~text
[Answer]: A, plan looks good to us.
~~~~

A plan approval is not approval of unseen generated artifacts, unverified provider access or future purchases. The assistant must return for any unresolved decision rather than invent it.

## Extension compliance at this planning gate

Security Baseline remains disabled by C5=B; Resiliency Baseline remains disabled by Q17=B. Both are skipped and recorded in the audit; their full rules are not newly loaded. Product-specific privacy/account/source protections and bounded failures still apply through NFR-02/06.

| Partial-PBT rule | Current result and reason |
| --- | --- |
| PBT-01 | N/A — advisory in partial mode; detailed properties are later |
| PBT-02 | N/A — no serialization implementation/tests; round-trip obligation retained |
| PBT-03 | N/A — no pure-function implementation/tests; invariant obligation retained |
| PBT-04 | N/A — advisory; no stateful/idempotency implementation |
| PBT-05 | N/A — advisory; no oracle implementation |
| PBT-06 | N/A — advisory; no mandatory stateful-PBT expansion |
| PBT-07 | N/A — domain-aware generators are later test work |
| PBT-08 | N/A — shrinking, seeds and CI execution are later test work |
| PBT-09 | N/A — framework selection/configuration remains DEF-05 |
| PBT-10 | N/A — advisory; meaningful example checks remain complementary |

No applicable document-stage extension blocker is identified. This is not a security certification or passing-test claim.

## Evidence, changes and review boundary

Primary documentation linked beside ADR2–ADR6 was consulted on December 9, 2026. These are documentation/access-constraint checks only. No provider accounts, credentials, runtime delivery, maps, forecast, calendar import or performance were tested. Recheck applicable terms and availability before integration.

The plan-preparation interaction recorded WA1 and preserved all six original AD answers below with visible formatting. Their literal text and historical approvals remain unchanged. The full received December plan and previous generated artifacts are archived in audit.md before the approved revision. The current answer-review record distinguishes actual choices from future verification.

All seven new answers are complete and consistent. ADR7 authorizes five-artifact revision and affected-document reconciliation. Stop at the resulting generated-design approval gate before Units revision; Construction remains excluded.

---


## Generated December Design Ready for Review

- Recorded at: 2026-12-10T00:04:15Z
- ADG1–ADG9 complete: five artifacts revised, affected README/vision/tech-env/requirements/story boundary notes reconciled, content/coverage/preservation checks completed and review/DA1 issued.
- Actual ADR1–ADR7 and historical AD1–AD6 answers remain literal and unchanged. The generated package is not yet approved; ADG10/AD-R6/R5.4 remain pending.
- Review inception-revision-application-design-review.md and answer DA1 in inception-revision-application-design-approval-questions.md. Approval would authorize Units revision planning only; Construction remains on hold.

# Historical November plan and approvals

Everything below this heading is the preserved November record. Its approvals apply to that version only. Conflicting one-traveler/five-day/thumbs-only/session-only defaults are superseded by the approved December requirements above. Do not re-answer AD1–AD6 or treat their historical completion boxes as approval of the current revision.

Status: Plan approved by the team with AD1–AD6=A, recorded 2026-11-25T01:32:46Z. All five generated design artifacts separately approved with "approve & continue", recorded 2026-11-25T02:02:35Z; Application Design is complete.

The question/proposal wording below is retained as originally issued; all six actual answers are now recorded and approved. Original instructions: discuss all six questions together and fill each blank `[Answer]:` with a letter. For Other or requested changes, include the concrete change after the letter. Recommendations are not preselected answers. AD6 lets the team approve this concrete plan using its AD1–AD5 answers; approval of the generated design will remain a separate gate.

## Scope and basis

Use Standard depth for one local modular Python application. Read context: [requirements](../requirements/requirements.md), [stories](../user-stories/stories.md), [personas](../user-stories/personas.md), [execution plan](execution-plan.md), prior question answers, the existing-example reverse-engineering records, README.md, vision.md, tech-env.md, and the attached milestone. The actual technical input is tech-env.md; no file is renamed.

Keep the approved model/stack, one-traveler and one-city scope, 1–5 days, search allowances, separate cached baseline, scheduling, locality evidence, targeted revisions, feedback privacy and team-only evaluation. New choices below concern the open design tasks. A provider change in AD4 would explicitly revise the earlier WSJ decision and must be reconciled in affected inputs, requirements and stories after the team chooses it.

This stage defines responsibilities, interfaces, orchestration and dependencies. Detailed algorithms, implementation, dependency installation, runtime tests and model benchmarks belong to Construction. Stop after Units Generation approval.

## Execution checklist

- [x] P1. Record Workflow Planning approval and update its plan checkbox and state.
- [x] P2. Read approved context, installed design/common rules and extension configuration.
- [x] P3. Investigate the deferred rate-access question and document evidence/limitations.
- [x] P4. Evaluate all five question categories and prepare this concrete plan with blank answers.
- [x] P5. Receive and preserve all six actual team answers verbatim in audit.md.
- [x] P6. Analyze answers for contradictions or missing details; obtain targeted clarifications when necessary.
- [x] P7. Record explicit approval of the resolved plan before generating the design artifacts; AD6=A can supply this approval if all other answers are complete and consistent.
- [x] G1. Resolve DEF-01 through DEF-04 at the appropriate high-level design depth; retain genuinely later verification tasks without claiming they passed.
- [x] G2. Generate application-design/components.md with responsibilities and interfaces.
- [x] G3. Generate application-design/component-methods.md with signatures, purpose, and input/output types; defer detailed algorithms.
- [x] G4. Generate application-design/services.md with orchestration responsibilities and interactions.
- [x] G5. Generate application-design/component-dependency.md with a dependency matrix, communication patterns, and validated data-flow diagrams plus text alternatives.
- [x] G6. Generate application-design/application-design.md consolidating the design, evaluation fixtures, decision provenance, and unresolved Construction checks.
- [x] G7. Reconcile only affected prior documents when the team's actual answers change a prior decision; show every such change.
- [x] G8. Validate all FR/NFR and US-01–US-17 coverage, contracts, privacy, extension applicability, Markdown/diagrams and preservation of unrelated files.
- [x] G9. Update audit/state/checklists and present every generated or changed artifact for explicit Application Design approval.
- [x] G10. Record that separate approval before starting Units Generation. Construction remains excluded.

## Design scope and question coverage

| Required category | Proposed treatment | Team review |
| --- | --- | --- |
| Component identification | Separate UI/API, preferences, orchestration, integrations, validation, session state and evaluation within one application | AD1 and AD6 |
| Component methods | Typed requests/results, explicit error/status fields, commands instead of trusting browser copies | AD2, AD5 and AD6 |
| Service layer design | One coordinator controls intake, generation, revision and new-trip confirmation | AD1 and AD6 |
| Component dependencies | Internal function calls; adapters isolate Ollama, Tavily and the approved rate source; no network between internal modules | AD1, AD2, AD4 and AD6 |
| Design patterns | Modular application, provider adapters, deterministic validators, server-owned ephemeral state | AD1 and AD6 |

All five categories apply. Existing stack and deployment decisions are retained rather than reopened.

## Question AD1 — Who controls the generation steps?

Both choices keep the planned Qwen3 model, bounded tool use, Python validation and the single local application. Which coordination approach should the design use?

A) A Python-guided flow: the model interprets interests, proposes searches and candidates, and drafts an itinerary at defined steps. Python decides which step runs next and enforces every limit. This makes failures and revisions easier to trace. (Recommended)

B) A bounded agent loop: the model chooses the next allowed search or draft action repeatedly, while Python checks each action and stops at the same hard limits. This is more flexible but adds loop/state handling to test.

X) Other (describe the coordination approach after the answer tag).

~~~~text
[Answer]: A
~~~~

## Question AD2 — How should the browser show generation progress?

Both choices show waiting/errors, preserve the previous valid itinerary, and prevent duplicate generation from repeated clicks. Neither adds cloud hosting or a queue service.

A) Keep one request open until the result is ready; show a waiting indicator and retry text, then display the validated result. This is the smaller local-demo implementation. (Recommended)

B) Start an in-memory job and have the browser poll its status to show named stages such as searching and validating. This needs an additional job/status contract; jobs disappear on server restart.

X) Other (describe the desired progress interaction after the answer tag).

~~~~text
[Answer]: A
~~~~

## Question AD3 — Evaluation destinations and ten sample profiles

Choose a city set and the concrete fixture proposal below. These are synthetic test inputs, not researched travel recommendations or claims that matching activities are available.

A) New York City, London, and Paris, using the ten fixtures below: four for New York City, three for London, and three for Paris. This exercises three local time zones and USD/GBP/EUR examples. (Recommended)

B) Ithaca, London, and Paris, using the same fixtures with Ithaca replacing City 1. This lets the team evaluate a smaller nearby city as well as the two larger cities.

X) Other (name three cities and any changes to the ten fixtures after the answer tag; otherwise the 4/3/3 distribution and fixture values below apply in the named order).

~~~~text
[Answer]: A
~~~~

### Proposed evaluation fixtures for AD3

For each round, R is the round's starting calendar date in that fixture's destination time zone. Start date is R plus the listed offset; end date is start plus duration minus one. Keep those resolved dates fixed throughout the round. Budgets cover one traveler's whole-trip activity tickets/fees, not project spending. Persona labels describe motivations, not additional stored personal data.

| Fixture | City slot | Persona | Start offset | Days | Budget | Interests |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | City 1 | Recent Graduate | +7 days | 1 | USD 40 | Street art and independent galleries |
| F02 | City 1 | Abroad Student | +14 days | 2 | USD 120 | Pottery and community cultural events |
| F03 | City 1 | Cultural Explorer | +21 days | 3 | EUR 180 | Local history and small live-music venues |
| F04 | City 1 | Cultural Explorer | +28 days | 5 | GBP 250 | Printmaking and small museums |
| F05 | City 2 | Recent Graduate | +7 days | 2 | USD 90 | Architecture and public art |
| F06 | City 2 | Abroad Student | +14 days | 3 | GBP 140 | Theater workshops and local history |
| F07 | City 2 | Cultural Explorer | +21 days | 4 | EUR 220 | Textile arts and independent exhibitions |
| F08 | City 3 | Recent Graduate | +7 days | 1 | EUR 25 | Free galleries and sketching in public gardens |
| F09 | City 3 | Abroad Student | +14 days | 3 | USD 150 | Local music and cultural classes |
| F10 | City 3 | Cultural Explorer | +21 days | 5 | GBP 300 | Pottery and photography exhibitions |

Do not force an activity count or favorable rating. Rate actual results, make actual revision requests when warranted, and use only the final snapshot for activity KPIs. Boundary/failure cases remain separate deterministic tests, not substitutes for these ten team-evaluation profiles. Fixture labels, cities, dates, budgets and interests do not go into ratings.jsonl; no mapping from a persisted random itinerary ID to a profile is added.

## Question AD4 — Exchange-rate source after the access check

Supported automated WSJ access remains unverified. See the [access review](application-design-access-review.md) for the check and its limitations. The earlier D2 answer explicitly sends an infeasible/unverified integration back to the team before implementation. Choose a concrete path; no provider has been changed yet.

A) Change the planned source from WSJ to the European Central Bank's documented daily reference-rate download. Keep estimated USD conversions and source/date labels. This offers a published machine-readable format, with implementation and runtime verification still required. (Recommended)

B) Keep WSJ as the source, but change the MVP to use a small rate table manually prepared and checked by the team, with source URL and rate date. The app converts automatically from that table, but fetching new rates is manual. This requires the team to have access to the actual values; no values are invented here.

C) Keep planned automated WSJ retrieval and supply an official documented access method plus confirmation that the team can use it. Describe access without posting credentials. Design can proceed only after that method is verified; choosing this option alone is not proof of access.

X) Other (describe the rate source/access approach or proposed scope change after the answer tag).

~~~~text
[Answer]: A
~~~~

## Question AD5 — What if the entered budget cannot be converted?

Unknown activity prices already remain flagged and excluded from the verified subtotal. This question concerns the whole trip budget: without its USD value, the app cannot compare the subtotal with the spending limit.

A) Pause generation or revision, explain the missing conversion, and offer retry or a confirmed budget/currency change. Preserve existing inputs and any valid itinerary. A change after generation follows the existing confirmed-new-trip rule. (Recommended)

B) Explain the missing comparison and allow the traveler to explicitly continue with a visibly budget-unverified itinerary. Keep any comparable activity subtotal, but do not claim that it fits the entered budget. Every affected generation/revision requires this acknowledgement.

X) Other (describe the desired behavior after the answer tag).

~~~~text
[Answer]: A
~~~~

## Proposed design defaults for AD6 review

These are concrete proposals, not already-approved requirements. AD6 can accept them or request specific changes without making the team answer a separate question for every technical field. AD1–AD5 choices take precedence where indicated.

### Components and coordination

| Proposed responsibility | Boundary and main contract |
| --- | --- |
| Browser UI and FastAPI routes | Display chat/cards; accept typed commands; map validation failures to 422 and safe operation errors to explicit result/status fields |
| Preferences | Extract and validate destination, dates, original budget/currency and interests; confirm a typed preference summary |
| Trip coordinator | Coordinate confirmation, generation and targeted revision; enforce operation bounds and commit only validated results |
| Model adapter | Bounded Ollama calls through the approved client; return typed proposals; never execute model-directed code or arbitrary requests |
| Search and evidence adapter | Planned Tavily searches; register source records; distinguish baseline calls from quota-counted activity calls |
| Currency adapter and arithmetic | Acquire rates by AD4; validate dated rates; expose typed available/unavailable results and labeled USD conversions |
| Itinerary validation | Deterministic checks of dates, time intervals, budget, source ownership, locality overlap, distinctness and revision preservation |
| Session store | Own confirmed preferences, accepted itinerary, ratings/locks, sources, baseline, rate snapshot, quota counters and version in server memory |
| Evaluation | Check source-link availability and compute agreed final-snapshot KPIs; write only the approved anonymous field allowlist |

These are logical responsibilities, not nine deployed services or invented teammate assignments. Exact methods, schemas and dependencies will be written in the generated design after plan approval. Internal calls pass typed objects. Provider adapters allow routine tests to use fakes; deterministic functions remain independent of network I/O.

### State and interface contracts

- Keep authoritative trip state as well as source provenance in server memory. Browser memory is a display/input copy, not authority for preferences, locks, counters or accepted activities. Do not add localStorage, cookies for persistence, a database, or saved profiles.
- Create a random session ID when starting the local flow; send it on subsequent requests. A separate random itinerary ID is used only for evaluation. Reject unknown, expired or cross-session references. Clear all sessions on restart and the old session on a confirmed new trip; expire inactive sessions after two hours, excluding active operations. A browser reload starts a fresh flow; it does not promise recovery.
- Commands include session ID, request ID and expected state version. Keep one mutation in progress per session. Replayed request IDs return the prior result without charging searches or counting a revision twice; stale versions get a conflict response. Session reset/restart invalidates the old identifiers.
- Retain planned `/api/v1/chat` and `/api/v1/feedback`. Define separate typed contracts for confirming preferences, generating, updating and confirming a new trip. AD2 determines whether generation returns a completed result or a job handle with a status route.
- Proposed shared types: confirmed preferences; source record; baseline entry; rate snapshot; candidate/activity; accepted itinerary; rating command; operation result; anonymous evaluation record. Source references contain IDs and supporting evidence, resolved on the server. Do not accept a browser/model URL as proof of retrieval.
- The model may propose destination/country and an IANA time-zone identifier for the confirmation summary. Python validates that identifier; ambiguous destinations/time zones require correction and confirmation, not an assumed city. No additional geocoding provider is selected. Detailed resolution and time-boundary cases belong to Functional Design.

### Limits and errors

| Proposed contract | Initial design value |
| --- | --- |
| User text | Destination 1–120 characters; interests 1–1,000; each chat message 1–2,000; total API request body at most 64 KiB |
| Money input | Finite nonnegative decimal, at most 1,000,000,000 in the selected currency and up to six fractional digits; reject NaN/infinity/negative values |
| Model requests | At most two attempts per intake message; at most twelve calls including retries per generation/update; no unbounded repair loop |
| Model output | At most 8,192 output tokens per call and a 64 KiB structured-response limit; invalid/truncated output is not committed |
| Timeouts | Model call 120 seconds; search/rate call 30 seconds; entire generation/update 300 seconds; inner attempts use only remaining time |
| Retries | Existing one automatic retry for ordinary model/activity-search failure, only within remaining call/time/search bounds; failed activity-search attempts consume allowance |
| Result size | At most four activities per day and twenty per five-day trip; fewer/zero allowed under the approved evidence and feasibility rules |

These numbers are proposed resource limits, not measured speed or hardware guarantees. Construction must test them on the demo laptop and return material changes to the team. The confirmed 1–5-day trip rule, three optional clarification turns and cumulative search allowance remain unchanged.

### Baseline, evidence and revisions

- Cache the up-to-ten baseline search-result records, retaining evidenced attraction names/URLs from the returned material. There is no separate crawl or fresh baseline during revisions. The provider's search-result rank defines the baseline; do not claim it is an independently verified popularity ranking.
- Python compares normalized names and URLs. Proposed normalization: Unicode normalization/case-folding, trimmed/collapsed whitespace; lowercase URL host, remove fragments and known tracking parameters, preserve meaningful path/query identity. Use only source-evidenced aliases. Shared listing-page URLs alone do not prove two differently named activities are the same attraction; uncertain identity is excluded rather than classified as local by guesswork.
- A local-criterion claim carries its session-owned source ID and supporting excerpt. Validate that the citation exists and the excerpt occurs in retained evidence; model judgments still require team quality evaluation. A working link is not factual verification.
- A successful baseline is reused even when a later step fails. A failed/empty baseline stops that attempt; the user's retry can try again. No automatic baseline-retry loop is introduced. Activity searches and retries share the existing cumulative allowance across the initial itinerary and all revisions.
- For revision, provide the model with only eligible thumbs-down targets plus the fixed context needed to fit replacements. Compare the submitted result with canonical server state and reject edits to locked/neutral activities or preferences. Commit valid replacements together; preserve the previous itinerary on operation failure and keep an unmatched disliked activity visible.

### Currency policy, conditional on AD4/AD5

- Conversion coverage is USD identity plus currencies with valid dated rates from the approved source; EUR/GBP must be available for the proposed fixtures. The budget currency list reflects that coverage, with USD as default. An unavailable selected budget currency follows AD5; unsupported activity currencies remain unverified and excluded from the verified subtotal. This does not restrict accepted destination cities.
- A rate snapshot must have a source URL, quoted pair/direction and source date. Accept only positive finite rates with a source date no more than seven calendar days old at use; reject future-dated or undated rates. No live rates are chosen in this plan.
- Acquire a snapshot before generation and pin it to the trip for consistent revisions. Recheck freshness on update; if it is stale, explain the problem and require retry/new-trip confirmation as applicable, without silently repricing unaffected activities. A new trip obtains a new snapshot.
- Normalize each usable rate to USD per one unit of the original currency. Invert the opposite quotation explicitly. For an approved EUR-based source, derive the USD cross-rate from its same-date currency/USD quotations. USD-to-USD is identity without an external rate. Reject missing/incompatible pairs rather than guessing.
- Use decimal arithmetic; compare unrounded converted amounts. Display USD values rounded to cents using half-up rounding. Sum unrounded verified amounts before rounding the displayed subtotal and explain possible one-cent display differences. Preserve each original amount/currency and label conversions as estimates with source/date.
- AD4=B means a team-checked local source table instead of automatic fetching; missing/stale table data follows the same policy. AD4=C still needs evidence of a supported accessible method. AD5 controls whether a missing budget comparison stops work or permits explicitly acknowledged uncertainty.

### Evaluation and remaining verification

- Use AD3's fixtures in team rounds; no live-user telemetry or new evaluator account/dashboard. Only deliberate evaluation completion writes a final anonymous record, using the existing six allowed field groups, including the optional preset reasons within ratings.
- Perform bounded HTTP/HTTPS link checks on server-owned source URLs; record load results without persisting source URLs/profile fields in the ratings file. Treat failed/blocked loads as not verified. Restrict redirects/targets away from local/private services; this is part of the project's network-boundary requirement, not a re-enabled extension.
- Under the approved validator, every admitted non-baseline activity has qualifying locality evidence; final local count can therefore be derived as activity count minus baseline-overlap count. Do not infer locality merely from an unchecked count. Persist no new locality/profile field. Calculate empty denominators as N/A and report generation failures separately.
- Preserve the existing example code. Later Functional Design specifies detailed schemas/algorithms; later NFR/design selects the partial-PBT framework (DEF-05). Construction verifies model quality/hardware (DEF-06), provider accounts/quotas and tested dependency versions/licenses (DEF-07). No provider account, paid plan, implementation or test success is assumed here.

## Question AD6 — Approve this concrete design plan or request changes

After answering AD1–AD5, review the component/contract defaults above and the execution checklist. This is approval to generate the design documents, not approval of documents that do not exist yet.

A) Approve this plan with our AD1–AD5 answers and the listed defaults. After validating our answers and any required access evidence, generate the five design artifacts for our separate review. (Recommended if the proposals fit the team's intent)

B) Request changes before generation. List the exact defaults, steps or fixture details to change after the answer tag; leave the design artifacts ungenerated until the revised plan is resolved.

X) Other (describe the requested plan or approval boundary after the answer tag).

~~~~text
[Answer]: A 
~~~~

## Extension applicability at this planning checkpoint

Security Baseline is N/A (disabled by C5=B). Resiliency Baseline is N/A (disabled by Q17=B). Their skips are recorded in audit.md. Approved project-specific privacy, validation and failure requirements still apply. Partial PBT is preserved without expanding its scope.

| Rule | Status now | Reason / later obligation |
| --- | --- | --- |
| PBT-01 | N/A | Advisory in partial mode; detailed property identification belongs to Functional Design |
| PBT-02 | N/A | No serialization implementation/tests generated; round-trip obligation retained |
| PBT-03 | N/A | No pure-function implementation/tests generated; invariant obligation retained |
| PBT-04 | N/A | Advisory in partial mode; no idempotency implementation |
| PBT-05 | N/A | Advisory in partial mode; no oracle implementation |
| PBT-06 | N/A | Advisory in partial mode; no mandatory stateful-PBT expansion |
| PBT-07 | N/A | Domain generators are future test work |
| PBT-08 | N/A | Shrinking, failure seeds and CI execution are future test work |
| PBT-09 | N/A | Framework selection/configuration is explicitly deferred to later NFR/design and Construction |
| PBT-10 | N/A | Advisory in partial mode; meaningful example-test obligations retained |

No applicable extension finding blocks executing this plan. All six answers are complete and consistent, and the plan is approved. Generated design artifacts are complete and separately approved, recorded 2026-11-25T02:02:35Z. This file contains no diagram; generated design diagrams have structural checks and text alternatives.

## Recorded answer analysis

All six answers select A. AD1 selects Python-guided orchestration; AD2 selects one open request with waiting/error UI; AD3 selects New York City/London/Paris and the ten listed fixtures; AD4 explicitly replaces the previous planned WSJ source with ECB daily reference rates; AD5 pauses generation/revision when budget conversion is unavailable; AD6 approves this concrete plan and listed defaults. The user's accompanying message confirms approval of the choices.

No ambiguous or combined answers require follow-up. AD4 is an intentional approved change to C3/D2, not a reason to infer that WSJ now works. The earlier access check established a documented alternative format, not a working integration; parsing/provider integration remains Construction work. Other option text above is retained as historical question context. No generated-artifact approval is inferred.

## Generated artifact review checkpoint

All five required artifacts and the itemized application-design-review.md have been explicitly approved. P1–P7 and G1–G10 are complete. Original question/option/default wording is retained as the issued plan, with actual A answers unchanged. Units planning has started; Construction remains excluded.

## Generated-artifact approval recorded

The team explicitly approved the generated design with "approve & continue", recorded 2026-11-25T02:02:35Z. G10 and Application Design are complete. This authorizes Units planning; it does not approve a future Units plan/artifact or authorize Construction. The preceding issued question text and raw answers remain unchanged.

## DA1 approval and Units handoff

- Recorded at: 2026-12-10T18:41:59Z
- Actual DA1=A separately approves the generated design and disclosed upstream refinements; the original response is preserved in its question file and audit.md.
- ADG10/AD-R6/R5.4 complete. The previously issued review checkpoint remains historical.
- The next gate is UGR1 in [unit-of-work-plan.md](unit-of-work-plan.md); Construction remains on hold.
