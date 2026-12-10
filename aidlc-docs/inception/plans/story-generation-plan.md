# Story Generation Plan

Status: Current User Stories revision completed through explicit SA1=A artifact approval at 2026-12-09T22:29:55Z. RP1–RP5/RG1–RG8 complete; Workflow Planning revision follows. Historical approvals/answers preserved.

## Current revision plan — December 9, 2026

Recorded at: 2026-12-09T21:58:03Z. RA1 approves the revised requirements and three input documents and authorizes this planning stage. It does not approve this new story plan or generated stories. The previous plan, answers and completed checklists are retained below as history.

**Read this revision section for current work.** The old single-traveler/five-day/thumbs/session-only examples below are historical; they must not override the newly approved [requirements](../requirements/requirements.md). Scope is fixed by those requirements; this plan changes their presentation as stories, not the product.

### Assessment and retained story choices

[The updated assessment](user-stories-assessment.md#revision-assessment-december-9-2026) requires User Stories because accounts, voice, groups, lodging alternatives, maps/nearby/weather, protected revisions, exports and history affect multiple user journeys and acceptance tests. Use Comprehensive depth: thorough coverage with small, understandable stories, without implementation tasks or sprint planning.

Retain actual S1/SC1 choices: P01 Recent Graduate, P02 Abroad Student and P03 Cultural Explorer, plus R01 Team Evaluator as a separate project role. Do not invent researched biographies or reinstate the removed Fiancees persona. Group planning now belongs to all relevant traveler archetypes, according to the approved requirements.

Retain S2=A user-journey organization and S3=A Given / When / Then acceptance criteria. Keep one observable useful outcome per story, stable IDs, persona references, As a / I want / So that narrative, requirement references and explicit dependencies/deferrals. Shared behavior is written once and cross-referenced. Apply INVEST without inventing estimates or claiming completed tests.

For the new sharing scope, propose documenting a read-only trip recipient as an interaction role, separate from the three traveler personas. This role can inspect the shared view/export but cannot edit or access private account/profile/feedback data; it does not create a new account type. The trip organizer is the editing role a traveler assumes for a trip, not an extra demographic persona. This is a story representation of approved FR-25, not a new permission scheme.

### Eight planning categories reviewed

| Category | Existing decision / proposed treatment | Further input |
| --- | --- | --- |
| Personas | Keep P01–P03/R01; update needs/constraints for approved group/account scope; distinguish organizer/read-only recipient interactions | SP1 reviews this representation; no repeated audience choice |
| Granularity | One useful, testable outcome per story; split independently useful goals and retain related boundary/failure cases | SP1 approves method; no fixed story count |
| Format | Stable US IDs, user-value narrative, persona/requirement links and explicit dependencies | Carry approved method |
| Breakdown | User journey, with evaluation in its own section | Carry S2=A; alternatives below remain available through SP1 |
| Acceptance criteria | Given / When / Then; successful, boundary, unavailable/denied and preservation cases | Carry S3=A |
| User journeys | Account/profile → adaptive interview → discovery/hotel/plan choice → in-trip use/confirmed edits → share/export → feedback/history/deletion; evaluation separate | Derive from approved requirements; no new behavior selected |
| Business context | Class-project cultural personalization, actual team KPIs, scope exceptions and genuine shared approval record | Carry RA1; no release-priority or timeline choices here |
| Technical constraints | Model/provider/operation/data boundaries and all fifteen DEF items remain traceable | Do not choose vendors, algorithms, storage or architecture in stories |

No unresolved product choice is inferred from completed requirement answers. If story generation later exposes a genuine inconsistency, stop the affected step and bring a concrete change back through the workflow.

### Breakdown alternatives

| Approach | Benefit | Trade-off |
| --- | --- | --- |
| User journey — proposed, preserves S2 | Shows how accounts, interview, planning, in-trip use and feedback connect | Shared constraints need cross-references |
| Feature | Easy to inspect voice/map/budget capability coverage | Full end-to-end flow is less visible |
| Persona | Highlights audience motivations | Shared stories can be duplicated unless referenced |
| Domain | Groups related identity, discovery, budget and itinerary rules | Less direct for nontechnical traveler review |
| Epic | Relates broad goals to smaller stories | Epic headings must not replace testable small stories |

The proposed approach is journey-based, not a hybrid. The coverage matrix is traceability, not a second competing grouping. SP1 permits changes without reopening the approved product scope.

### Revision coverage plan

This is coverage planning, not generated stories or final acceptance criteria.

| Journey/outcome | Requirement coverage | Existing story treatment and additions |
| --- | --- | --- |
| Create/verify account, save/edit profile and delete data | FR-16/20, NFR-02 | Add focused account/profile/deletion stories; keep owner access and post-demo cleanup explicit |
| Give trip facts and confirm an adaptive conversation | FR-01/02/21 | Revise US-01/02; add English turn-taking voice and typing-fallback outcome |
| Find and assess sourced recommendations by mode | FR-03/04/05/06/09/28 | Revise US-03/04; split distinct verification/mode outcomes if useful; retain shared quota and baseline |
| Compare lodging/dining, category budgets and party totals | FR-10/11/22 | Revise US-07; add lodging variants/dining outcomes without merging mutually exclusive plan costs |
| Review daily plan, schedule, map and sourced weather | FR-07/08/17/23/29 | Revise US-05/06/14; add map/weather outcomes and unavailable states |
| Update nearby results while the page is open | FR-24/03 | Add cached movement/filtering and deliberate discovery outcomes, permission/manual fallback and no history tracking |
| Rate/favorite, protect items and confirm edits | FR-12/13/14 | Revise US-08/09/10/11; separate ratings from explicit locks, current/future preference scope and genuine new-trip creation |
| Resume saved trips and recover safely | FR-06/15/16 | Revise US-12/13 for authorization, durable state/provenance, retained quota and temporary-session expiry |
| Share/read-only, booking checklist and arithmetic splits | FR-25/10 | Add organizer/recipient outcomes; no friend editing or transactions |
| Export/import calendar file | FR-26 | Add accepted-plan export outcome and lack of automatic sync |
| Learn from feedback and view truthful recap/history | FR-12/27/16 | Add saved-context/favorite/feedback/recap outcomes and deletion boundaries |
| Run evaluation, compute results and clean up | FR-18/19, NFR-02/04 | Revise US-15/16/17 for stars, mode/local fields, final-only metrics, real team outcomes and separate private-data cleanup |
| Cross-cutting quality and later decisions | NFR-01–06, DEF-01–15 | Explicit mapping to applicable stories/constraints; no artificial end-user feature for a developer-only obligation |

Preserve US-01–US-17 identifiers where the underlying useful outcome remains recognizable. Retitle/rewrite superseded behavior explicitly, such as US-09's thumbs-only replacement. Add new IDs from US-18 onward. If a split/merge/retirement is needed, record old-to-new lineage rather than reusing an identifier for an unrelated goal. Do not preserve obsolete rules merely to keep old wording.

### Required artifact and acceptance standard

Revise [stories.md](../user-stories/stories.md) and [personas.md](../user-stories/personas.md) after SP1 approval. Include:

- Grounded archetypes, motivations and constraints; distinguish illustrative examples from user research and from the ten evaluation fixtures.
- Persona/interaction-role mappings and one story for each distinct useful outcome, without forcing a one-to-one FR/story mapping.
- Observable Given / When / Then criteria for the approved limits and state transitions, including denied/unsupported speech/location, missing evidence/weather/prices, quota exhaustion, conflicts, deletion and cross-account/wrong-trip references.
- Full FR-01–29/NFR-01–06/DEF-01–15 traceability, including cross-cutting constraints and later design/verification dependencies.
- Story lineage from the old seventeen stories, an itemized review, INVEST checks, consistent scope exclusions and per-rule extension applicability.
- No selected database/provider, expanded limits, effort estimates, fictional test results, live-user claims or implicit Construction permission.

### SP1 — Approve the proposed User Stories revision approach?

Review the current revision section above. Earlier S1–S3 and SC1 answers remain historical and do not need to be answered again. This single question covers the method for revising stories/personas; the generated artifacts will have their own approval gate.

A) Approve this plan: retain the three traveler personas and Team Evaluator, describe organizer/read-only recipient interactions, keep journey grouping and Given / When / Then criteria, preserve story lineage, and cover all approved revised requirements. Proceed to story/persona generation, then stop for review.

B) Request changes to the story plan before generation. Describe the desired persona/role representation, grouping, granularity, acceptance format or coverage change.

X) Other (describe the team's preferred next action; product-scope changes must return to requirements review).

~~~~text
[Answer]:A, we approve this plan because we want to retain our three personas while applying the new changes we made.
~~~~

### Revision checklist — Planning

- [x] RP1 — Receive/validate RA1, record its exact answer and package approval, and resume the paused workflow within the authorized scope.
- [x] RP2 — Read applicable rules, approved revised requirements/inputs, original story/persona/plan answers and reverse-engineering context.
- [x] RP3 — Reassess User Stories value, review all eight planning categories, preserve settled S1/SC1/S2/S3 choices and map the affected stories.
- [x] RP4 — Prepare/validate this current plan and blank SP1, update assessment and audit/state, and present the next gate.
- [x] RP5 — Receive/validate SP1, resolve any actual ambiguity or requested change, and record explicit plan approval before generation.

### Revision checklist — Generation after plan approval

- [x] RG1 — Read the approved revision plan and requirements; capture exact pre-revision stories/personas and preserve original approvals/answers.
- [x] RG2 — Revise personas.md using the approved archetypes and interaction-role treatment; keep final story mappings for RG5.
- [x] RG3 — Revise/generate stories.md in the approved grouping with stable IDs/lineage, useful narratives and requirement references.
- [x] RG4 — Complete observable Given / When / Then criteria for success, boundaries, failure/uncertainty and protected/unchanged state.
- [x] RG5 — Complete persona/role/story mappings and FR/NFR/DEF coverage; resolve gaps or explicitly return genuine scope issues to the team.
- [x] RG6 — Review INVEST, duplicates/contradictions, old-policy remnants, exclusions, Markdown/links and extension applicability; repair findings.
- [x] RG7 — Mark completed steps, update audit/state and itemized review, and present revised stories/personas and records for artifact approval.
- [x] RG8 — Receive/record explicit generated-artifact approval; only then complete revised User Stories and move to Workflow Planning revision.

### Generated-artifact review checkpoint — 2026-12-09T22:19:30Z

See [itemized changes and validation](inception-revision-user-stories-review.md), [stories](../user-stories/stories.md) and [personas](../user-stories/personas.md). All FR-01–29/NFR-01–06/DEF-01–15 are mapped; original story lineage and exact answer text are preserved. No generated-artifact approval has been received.

### Gate and extension boundary

SP1=A approved at 2026-12-09T22:08:28Z authorized generation. RG1–RG7 are complete: 41 revised stories/176 scenarios and the three retained personas plus project/recipient roles are ready for review. Original files are preserved verbatim in audit.md. [SA1](inception-revision-user-stories-approval-questions.md)=A approved the generated package at 2026-12-09T22:29:55Z; RG8 is complete and Workflow Planning revision may proceed to its own approval gate. Construction is not authorized.

Security/Resiliency remain disabled and skipped. Partial PBT is unchanged; PBT-01–10 implementation checks are N/A at this story-document stage, with individual rationale in the generated stories and review. NFR-05/DEF-05 remain for later applicable work. No implementation, runtime tests, setup, commit, push or Construction.

## Historical November story plan and approvals

The remainder is preserved historical content. Its three original answer lines, resolved SC1 and completed G1–G8 are not the current revision gate. Use the revision checklist above for current work.

Requirements Analysis was approved with `Approved `, recorded 2026-11-24T21:03:33Z. That approval starts this planning stage; it does not approve the choices proposed below.

## How to respond

Discuss S1–S3 together and put a letter after each `[Answer]:` tag. Choose X and describe your preference if the listed options do not fit. Leave the rest of the plan intact. Tell the assistant when all three are answered; numbered answers in chat can also be transcribed verbatim. The assistant will record the actual answers, check for ambiguity, and present the resolved plan for approval before generating stories and personas.

The original options below remain as issued; the actual answers are preserved. S2=A and S3=A are selected. S1 is a custom persona list refined by SC1 to three travelers: Recent Graduate, Abroad Student, and Cultural Explorer; Team Evaluator remains separate. The approved product requirements remain fixed unless an explicit scope change is reviewed. No evaluation-city names, currency-rate access method, or other deferred design decision is requested here.

## Question S1: How many distinct traveler personas?

The vision already names four audiences. A persona is a short description of a user's goals, frustrations, and needs; it is not an account type. Which representation would be most useful for your team?

A) Keep four distinct traveler personas: Recent Graduate, Hobby Explorer, Pop-Up Enthusiast, and Abroad Student. Also document the Team Evaluator as a separate project role for the existing evaluation requirements. This preserves every audience from the vision. (Recommended)

B) Consolidate into two traveler personas: Budget-Conscious Cultural Explorer (recent-graduate and abroad-student motivations) and Interest-Led Experience Seeker (hobby and pop-up motivations). Also document the same Team Evaluator role. This is shorter; retain each original audience's distinct needs within the combined profiles.

X) Other (describe the persona grouping and treatment of team evaluation after [Answer]:)

~~~~text
[Answer]:  Keep four distinct traveler personas: Recent Graduate, Abroad Student, cultural explorer, Fiancees . Also document the Team Evaluator as a separate project role for the existing evaluation requirements. This preserves every audience from the vision. (Recommended)
~~~~

Neither option adds accounts, an administrator interface, or live-user analytics. Personas will be illustrative archetypes based on the approved vision, not claims of user interviews or demographic research. Do not invent biographical facts or choose the ten evaluation fixtures at this stage.

## Question S2: How should the stories be organized?

A story describes one useful outcome for a user. The same approved requirements will be covered with every option; the choice changes how the document is organized.

A) User journey: group by the steps a traveler takes, from confirming preferences to reviewing and revising an itinerary; put team evaluation in a separate final section. This makes the overall flow easy to review. (Recommended)

B) Feature: group by capabilities such as preference intake, local discovery, schedule/budget presentation, feedback, and evaluation. This makes feature coverage easy to scan.

C) Persona: group stories by their primary persona, with shared stories written once and referenced by the other personas. This emphasizes each audience's needs.

D) Domain: group by business areas such as trip preferences, activity evidence, itinerary feasibility, and evaluation. This highlights rules that belong together.

E) Epic: use broad user goals as headings, each containing small stories with acceptance criteria. This emphasizes the hierarchy from goals to detailed outcomes; epics themselves are not treated as testable stories.

X) Other (describe the grouping; for a hybrid, state the primary grouping and where the secondary grouping applies after [Answer]:)

~~~~text
[Answer]:  A
~~~~

## Question S3: How should acceptance criteria be written?

Acceptance criteria state what must be true for a story to be satisfied. Both options cover the successful path, relevant boundaries, and failure cases, using the same approved rules.

A) Given / When / Then scenarios: describe the starting situation, the action, and the expected result. For example: Given a six-day trip, when the traveler requests generation, then the app asks for dates within the five-day limit. (Recommended)

B) A numbered checklist of observable outcomes, grouped into successful, boundary, and failure cases where relevant. For example: Reject a six-day trip and request dates within the five-day limit.

X) Other (describe the acceptance-criteria format after [Answer]:)

~~~~text
[Answer]: A
~~~~

## Recorded choices and approval scope — 2026-11-25T00:50:51Z (historical)

- S1 is a custom text answer, not a literal selection of option A: Recent Graduate, Abroad Student, cultural explorer, Fiancees, and the Team Evaluator role. Preserve the actual text above; do not rewrite it as an A/X response.
- S2=A selects user-journey organization, with team evaluation in its own section.
- S3=A selects Given / When / Then criteria.
- The team said exactly “Ok, user stories approval is done”. Record this approval for the current story-planning work; it is not approval of stories/personas that have not been generated.
- SC1 in [story-planning-clarification-questions.md](story-planning-clarification-questions.md) distinguishes an engaged individual within the approved MVP from a request for couple planning. Do not infer a traveler-count or budget change.
- The Cultural Explorer label fits the approved local-cultural-discovery purpose. Existing hobby/event capabilities remain required, even though their former persona labels are not in the new list. Reconcile affected persona wording in the vision/requirements after SC1 is resolved, preserving original answers in the audit.
- Approval already received for the current approach is retained. A clarification within existing scope will satisfy the question gate; material scope changes require review of the changed requirements/plan. Generated artifacts will have their own approval gate.

## Resolved choices — 2026-11-25T00:56:16Z

- SC1 says exactly: `  OK, scratch the fiancees as a person and use three `. This removes Fiancees and leaves the other three traveler personas from S1: Recent Graduate, Abroad Student, and Cultural Explorer.
- Team Evaluator remains the separate project role already requested in S1; it is not a fourth traveler persona or an account type.
- S2=A and S3=A remain selected: user-journey organization and Given / When / Then criteria.
- The existing approval statement “Ok, user stories approval is done” is carried forward. This clarification removes the ambiguity within the approved single-traveler scope; no repeated plan approval is needed.
- The vision audience table and requirements audience paragraph are reconciled with the actual decision. All product behavior and seven design deferrals remain unchanged.
- Generate the agreed artifacts now, then pause for approval of the generated stories/personas before Workflow Planning.

## Approved story-writing method

Use Standard depth. Each story will have a stable US identifier, a concise title, the relevant persona IDs, an `As a ... I want ... so that ...` narrative, references to approved FR/NFR IDs, Given / When / Then acceptance criteria, and any known dependency or explicit design deferral.

Keep each story centered on one observable user goal. Split a goal when it contains independently useful outcomes; keep boundary and failure cases with their related goal unless they form a separate user outcome. Do not force a one-to-one mapping between stories and requirements, prescribe a story count, or repeat the same story under several personas.

Apply INVEST:

- Independent: express a separately understandable and verifiable outcome; state unavoidable dependencies instead of hiding them.
- Negotiable: leave implementation choices to design while preserving approved product constraints.
- Valuable: explain the benefit to a traveler or the existing team-evaluation role.
- Estimable: provide enough context and criteria for later estimation; do not invent effort estimates here.
- Small: split broad goals into focused outcomes.
- Testable: use observable results and explicit limits, not claims such as fast, accurate, or intuitive without criteria.

For each persona, document the source audience, goals, current difficulties, relevant constraints, success signals, and mapped story IDs. Use descriptive role names; illustrative motivations must be distinguishable from researched facts. The Team Evaluator represents the six-member team's existing evaluation work, not a new product account or dashboard.

## Comparison of organization approaches

| Approach | Benefit for this project | Trade-off |
| --- | --- | --- |
| User journey | Shows intake, review, feedback, revision, and new-trip flow in order | Shared constraints must be linked across steps |
| Feature | Makes capability coverage easy to scan | End-to-end journeys need cross-references |
| Persona | Highlights distinct motivations already in the vision | Shared behavior must be referenced to avoid duplication |
| Domain | Keeps related rules such as scheduling and evidence together | Less immediately recognizable as a traveler journey |
| Epic | Connects broad goals to small stories | Can become too broad unless each child story has a clear outcome |

A hybrid is possible through S2=X, but needs explicit grouping rules before approval. Organization does not set implementation priority, sprint order, or component boundaries.

## Coverage to preserve in every organization

This table is a coverage guide, not generated stories or a selected grouping.

| User outcome or obligation | Approved sources | Cases that must remain visible |
| --- | --- | --- |
| Confirm a valid trip and interests | FR-01/02 | One traveler/city, one to five inclusive days, no past live start, up to three additional clarification turns, valid-summary confirmation |
| Discover relevant local activities | FR-03/04/05 | Shared activity-search limit, separate cached baseline, at most one overlap, cited local evidence, interest fit |
| Understand source provenance | FR-06/16; NFR-02 | Session-owned sources, cross-session/stale rejection, server restart, no model-invented links |
| Review a feasible daily plan | FR-07/08/09 | Two-to-four target, honest shortfalls, confirmed event dates, local time, positive durations, opening hours, 30-minute buffers, 9 AM–10 PM |
| Understand activity costs | FR-10/11 | Original budget/currency, USD comparison, dated/source-labeled estimates, unknown costs excluded and flagged, conditional WSJ access |
| Mark and replace disliked activities | FR-12/13 | Preset-only feedback, no immediate replacement, thumbs-up locks, preserve unaffected activities/preferences, keep disliked item if no substitute |
| Change preferences deliberately | FR-14 | Confirm new trip before replacing old state; fresh session/baseline and allowance |
| Recover from service failures | FR-04/15; NFR-06 | One bounded retry for model/activity search, no usable baseline stops new generation, preserve last valid state |
| Use the desktop interface | FR-17 | English, Chrome/Safari, chat and day cards, keyboard/focus/contrast/text labels, progress/errors |
| Evaluate and remove anonymous records | FR-18/19 | Ten profiles/three deferred cities, final-only activity KPIs/latest ratings, full revision count, allowlisted records, link checks, N/A denominators, deletion after demo |
| Carry technical quality constraints forward | NFR-01 through NFR-06 | Local planned stack/model, privacy, maintainability, example tests/coverage, partial PBT, measured performance; trace in a cross-cutting section without inventing user-facing features |

All seven DEF items in requirements.md remain tracked. Persona illustrations and story scenarios must not be presented as selected evaluation cities/fixtures. Rate access, freshness/rounding/failure details, model feasibility, PBT framework selection, and other deferred choices remain assigned to their approved later stages.

## Required outputs and review

After the plan is approved, create `aidlc-docs/inception/user-stories/personas.md` and `aidlc-docs/inception/user-stories/stories.md`. Include the persona-to-story mapping and a requirement-to-story/constraint coverage matrix in those documents. Technical obligations that have no direct user story still appear in the cross-cutting matrix with an explanation; none is silently dropped.

The stage review will present both artifacts, the completed generation checklist, audit.md, and aidlc-state.md. Generated stories/personas require a separate explicit approval before Workflow Planning. The overall workflow stops after Units Generation approval, before Construction.

## Execution checklist — Part 1: Planning

- [x] Record the actual Requirements Analysis approval and update its stage/plan status.
- [x] Load the stage/common rules, approved requirements and answers, vision, prior reverse-engineering context, and assignment.
- [x] Assess the value of User Stories and document the decision in user-stories-assessment.md.
- [x] Evaluate all eight question categories and carry forward settled product decisions.
- [x] Propose a story-writing method, compare five breakdown approaches, and prepare S1–S3 with blank answers.
- [x] Validate the plan/questions, preserve prior work, update audit/state, and present the plan.
- [x] Receive and record all three answers exactly; complete plan snapshot recorded 2026-11-25T00:50:51Z.
- [x] Analyze all three answers: S2/S3 clear; S1 introduces a persona whose traveler-count implications need clarification.
- [x] Create SC1 in a separate clarification file; preserve every original answer.
- [x] Receive and validate SC1; remove Fiancees, retain three traveler personas plus the Team Evaluator role; recorded 2026-11-25T00:56:16Z.
- [x] Update the method with S2=A and S3=A and record the team’s existing approval statement.
- [x] Finalize persona grouping and reconcile vision/requirements audience wording from S1/SC1; no change to approved product behavior.
- [x] Record the team’s approval statement for the current story-planning work at 2026-11-25T00:50:51Z; SC1 is now resolved within the existing product scope.

## Execution checklist — Part 2: Generation (after plan approval only)

- [x] G1: Read the entire approved plan and relevant requirements; confirm the approval record and next incomplete step.
- [x] G2: Generate personas.md using the selected grouping, grounded goals/constraints, and stable persona IDs; add final story mappings in G5.
- [x] G3: Generate stories.md in the selected organization using the proposed small-outcome method, stable US IDs, persona references, user-value narratives, and FR/NFR references.
- [x] G4: Include acceptance criteria for every story in the selected format; cover successful paths, relevant boundary/failure cases, exact limits, and preserved state.
- [x] G5: Map every persona to relevant stories and every FR/NFR to stories or explicit cross-cutting obligations; retain all DEF dependencies.
- [x] G6: Review INVEST, duplicated/conflicting criteria, scope boundaries, all coverage rows, extension applicability, and Markdown/link validity; resolve findings.
- [x] G7: Update all completed generation checkboxes and state, append the exact stage review prompt to audit.md, and present stories.md/personas.md and records for approval.
- [x] G8: Receive and record explicit approval of generated stories/personas; only then mark the User Stories stage complete and transition to Workflow Planning.

Mark each step complete in the interaction that completes it. No Part 2 step is authorized by a blank answer or by the prior requirements approval alone.

## Extension status and sources

Security and Resiliency extensions are disabled; project-specific security/privacy and failure rules stay in acceptance coverage. Partial PBT remains enabled. Its implementation/test checks are N/A for this planning artifact; NFR-05 and DEF-05 remain requirements for later applicable stages. The [assessment](user-stories-assessment.md) records the per-rule rationale; there is no blocking extension finding at this stage.

Sources: [approved requirements](../requirements/requirements.md), [vision](../../../vision.md), [technical environment](../../../tech-env.md), [User Stories rule](../../../.aidlc-rule-details/inception/user-stories.md), the attached milestone, and the actual [audit](../../audit.md) and [state](../../aidlc-state.md).
