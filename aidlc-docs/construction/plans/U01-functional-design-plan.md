# U01 Functional Design Plan

Status **Functional Design artifacts approved** at 2026-12-10T20:10:48Z (UTC recording time). See the [reviewed draft package](../U01/functional-design/business-logic-model.md).

## Approved scope

The December UA1 approval completed revised Units Generation on December 10, 2026. U01 is one local Cultural Travel Planner application with fourteen internal modules, C01–C14. It retains 41 stories, 176 acceptance criteria, 29 functional requirements, six NFRs and the fifteen mapped deferrals. The [December handoff](../../inception/plans/inception-revision-completion-review.md), [approved execution plan](../../inception/plans/execution-plan.md) and [unit traceability map](../../inception/application-design/unit-of-work-story-map.md) govern this stage.

Design the end-to-end traveler and evaluator flows. These include verified accounts and saved profiles, a typed or conditional voice interview, grounded single-destination trips of one to ten days, shared discovery and a separate baseline, attraction modes, category budgets and lodging/dining options, feasible schedules, confirmed revisions, maps/nearby/weather, static HTML and calendar exports, private history and anonymous evaluation. Retain the approved stack, providers, module dependencies, privacy boundaries, caps and test targets.

## Work checklist

- [x] FD-P1 — Confirm the December approvals, workspace state, unit boundary and Functional Design stage selection.
- [x] FD-P2 — Load the approved inputs, assignment and applicable rules. Identify functional questions and stage-specific deferrals.
- [x] FD-P3 — Publish this plan and blank question snapshot, record the current stop in state and append the interaction to the audit.
- [x] FD-P4 — Receive all team answers, resolve contradictions and record explicit approval to execute this plan.
- [x] FD-G1 — Write the domain model, including typed fields and bounds, source/claim identity, owner/trip/session scope, request/version identity, transient/durable lifecycles, normalized quotes, snapshots, protected items and evaluation records.
- [x] FD-G2 — Write the business logic model for interview/confirmation, baseline and shared discovery, verification/ranking, costs, schedules and variants, accepted revisions and failure/recovery, nearby/weather, exports, feedback/history and evaluation.
- [x] FD-G3 — Write the business rules, validation order, boundary examples and failure outcomes. Cover functional portions of DEF-03/04/10/11/12/13/14, including changed-input invalidation, replay versus a new intent, bounded verification and final-once metrics.
- [x] FD-G4 — Write the frontend component, state and interaction specification. Include confirmation and stale-version recovery, text/voice fallback, form errors, accessible status, protected items, variants, map/weather/nearby, exports and API/command bindings.
- [x] FD-G5 — Reconcile the four artifacts with requirements, stories, unit allocations and approved module edges. Surface proposed upstream changes for team review. Document candidate pure-function invariants and round-trip boundaries. Validate Markdown, cross-links and extension applicability.
- [x] FD-G6 — Publish `business-logic-model.md`, `business-rules.md`, `domain-entities.md` and `frontend-components.md` under `aidlc-docs/construction/U01/functional-design/`. Present the Functional Design completion gate and update the audit/state.
- [x] FD-G7 — Record the team's explicit generated-design approval and complete the Functional Design stage before moving to NFR Requirements.

## Deferrals and extension scope

| Deferrals | Work at this or later gates |
| --- | --- |
| DEF-03, DEF-04, DEF-12 | Functional money, inputs, state transitions, invalidation, quotas and scheduling; carry storage/concurrency enforcement into NFR Design. |
| DEF-10, DEF-11 | Functional geography, availability, ranking and claim-verification rules; verify access and size/time/cache/rate budgets at their assigned gates. |
| DEF-13, DEF-14 | Functional sharing/calendar and recap behavior plus anonymous evaluation schema and revision events. Verify actual clients and outcomes during implementation/testing. |
| DEF-01, DEF-02, DEF-06, DEF-07 | Keep real evaluation, ECB parser/access, Qwen suitability and provider/dependency checks open. Plan authorized model setup and representative smoke tests before model-dependent code relies on it. |
| DEF-05, DEF-08, DEF-09, DEF-15 | Retain PBT selection, auth/storage/email controls, browser speech lifecycle and overall operational bounds at their assigned NFR, code and verification gates. |

Security and Resiliency Baselines are disabled. Partial PBT remains enabled. PBT-01 is advisory and candidate properties will be documented in design. PBT-02/03 are N/A at intake (no implementation). PBT-07/08 are N/A at intake (no generators, runs or CI). PBT-09 is N/A at intake (DEF-05 later). PBT-04/05/06/10 are advisory and N/A at intake (no test artifacts). Product privacy/security and bounded-failure requirements continue to apply.

## Team questions

The fenced answer lines are plain text in the preview. Reply in chat with each question ID, option letter and a short reason, such as `FD01: A — [your reason]`. For Other, include a concrete rule. You can send answers in batches. When the team is ready, include its explicit FD13 plan decision. The agent will preserve the exact replies in the audit and enter them in this plan. FD13 is the plan gate. If an answer would change an approved requirement or story, the team will review that impact before it is adopted. FD04 option B could change the discovery allowance described by FR-03 and US-22. The agent will review the answers for ambiguity or upstream impact before drafting design.

### FD01 — Party and room limits (FR-01/10, DEF-04/12)

Which initial input maxima should the design use alongside the existing date, text, money and request guardrails?

A) Maximum 12 travelers and 6 rooms.

B) Maximum 20 travelers and 10 rooms.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD01: A- this is our MVP so we want to start with a smaller sample
~~~~

### FD02 — Missing lodging cost inputs (FR-10/22, DEF-03/12)

When a per-room/per-night quote lacks room count, occupancy or stay nights needed for the total, how should the comparison proceed?

A) Ask for the missing value when the user can supply it, and otherwise keep the quote unverified with a provisional alternative if the other rules pass.

B) Keep the quote unverified and let the user optionally enter the missing values from the comparison view.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD02: A- we want the planner to prompt the user so they can fill in missing information
~~~~

### FD03 — Replacing a stale ECB snapshot (FR-10/11/13, DEF-03)

When an operation requires a fresh conversion and the trip snapshot is stale, how should the traveler review it?

A) Use one combined preview showing snapshot changes and all affected estimates. Confirm the new snapshot and operation together.

B) Require a separate snapshot refresh preview and confirmation before retrying the original operation. Show affected estimates in the refresh preview.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD03: A- we want to retain prior requests and information by combining the previous conversation
~~~~

### FD04 — Changed trip duration (FR-03/04/13/14, DEF-04)

How should an eligible date edit with the same destination but a different duration affect discovery?

A) Recompute the cap from the confirmed duration, retain every spent attempt and all eligible cached evidence. If spending already meets or exceeds the new cap, permit zero further searches.

B) Retain the original cap as an additional ceiling. Use the lower of the original and revised duration caps and retain all spent attempts.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD04: A- if spending exceeds or meets the new cap, it should let the user know as well
~~~~

### FD05 — Verification prioritization (FR-06/09/28, DEF-11)

If the separate known-source verification allowance is nearly exhausted, how should remaining checks be allocated?

A) Check essential claims for candidates most likely to fit the current itinerary first, then optional claims. Omit candidates whose essential claims remain unresolved.

B) Prioritize essential checks across days and recommendation types to cover remaining itinerary gaps, then optional claims. Omit candidates whose essential claims remain unresolved.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD05: A- our priority is to tailor the itinerary to fit the user's interests
~~~~

### FD06 — Fit score weights (FR-05/28, DEF-11)

Which weight profile should the design specify for interest, authenticity, budget, geography, source reliability, review quality and uniqueness, in that order?

A) One profile across modes (30, 15, 15, 10, 15, 5, 10). Apply approved mode eligibility and qualitative preferences separately.

B) Mode-specific profiles. Hidden gems (25, 25, 15, 10, 15, 5, 5), Mixed (30, 15, 15, 10, 15, 5, 10), Iconic (30, 5, 15, 10, 20, 10, 10). Apply approved mode eligibility and qualitative preferences separately.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD06: B- we want mode specific options
~~~~

### FD07 — Missing optional score evidence (FR-06/28, DEF-11)

How should the score handle unavailable evidence for an optional factor after essential claims pass?

A) Give the unsupported factor zero contribution and show which evidence is missing.

B) Renormalize across evidenced factors and display the supported weight alongside the score so sparse evidence stays visible.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD07: A- we want the better-documented activities to have a better edge
~~~~

### FD08 — Adjustable nearby radius (FR-23/24, DEF-10)

Which bounded range should the nearby control offer, keeping the approved ten-mile starting radius and cached filtering behavior?

A) 1–25 miles in one-mile steps.

B) 1–50 miles in one-mile steps.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD08: A- this is our MVP and we're comfortable keeping it on a smaller scale for now
~~~~

### FD09 — Existing booking conflicts (FR-08/13/22, DEF-12)

When two traveler-reported commitments conflict, what should the traveler see before acceptance?

A) Show both commitments and the conflict as a draft issue. Hold acceptance until the traveler corrects a commitment or explicitly resolves the conflict.

B) Show both commitments and a partial feasible preview around them. Hold acceptance until the traveler corrects a commitment or explicitly resolves the conflict.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD09: B- we want them to see an option where it might potentially work, and if they don't like it they can correct a commitment or explicitly resolve the conflitct
~~~~

### FD10 — Calendar event identity (FR-26, DEF-13)

How should an .ics download identify an activity retained in a newer accepted version?

A) Keep its event identifier stable within the trip and advance its revision only on material changes. Explain that client behavior varies and prior imports do not synchronize.

B) Use an identifier scoped to the accepted version. Present each download as an independent snapshot and warn that successive imports may duplicate events.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD10: A- we want to reduce duplicates
~~~~

### FD11 — Recap period for spanning trips (FR-27, DEF-13)

Which calendar period should receive a saved completed trip that spans more than one month or year?

A) Use its destination-local end date and count the trip once in that period.

B) Use its destination-local start date and count the trip once in that period.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD11: B- mark it at the start date
~~~~

### FD12 — Revision KPI event boundary (FR-19, DEF-14)

When should a distinct submitted revision intent enter the count? Both choices retain rejected/failed proposals and count an exact replay only once.

A) Count when the authenticated submission targets the current accepted trip, including requests subsequently rejected by business validation.

B) Count once the authenticated submission passes structural input and ownership checks and enters revision processing, including every later rejection, decline or failure.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD12: A- we want the change to be counted when it's requested
~~~~

### FD13 — Functional Design plan approval

After the team completes FD01–FD12, may the agent execute this plan and prepare the four Functional Design artifacts for separate review?

A) Approve the plan subject to validation of the team's answers and resolution of any remaining conflicts.

B) Request changes to the plan. List the affected checklist items or questions.

C) Other. Describe the rule or requested change.

~~~~text
[Answer]: FD13: A- we approve this plan
~~~~

Generated-artifact approval: see the audit; next stage is the [U01 NFR Requirements plan](U01-nfr-requirements-plan.md).
