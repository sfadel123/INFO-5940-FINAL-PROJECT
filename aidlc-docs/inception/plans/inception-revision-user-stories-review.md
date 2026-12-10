# Revised User Stories — Review Package

Status: SA1=A approved at 2026-12-09T22:29:55Z. Revised stories/personas and this review package are approved; Workflow Planning revision follows with its own gate.

## What is ready for review

The revision contains **41 stories with 176 Given / When / Then scenarios**, organized into nine traveler/evaluator journey sections. It retains all three traveler personas, the Team Evaluator role and all seventeen original story IDs with documented lineage. Twenty-four additional IDs isolate new or split outcomes; this is a documentation breakdown, not a sprint estimate or a decision to build 41 separate modules.

The team answered SP1 exactly:

~~~~text
[Answer]:A, we approve this plan because we want to retain our three personas while applying the new changes we made.
~~~~

SP1 is clear and consistent with the approved plan; no new clarification was needed. At that time it approved generation, not the unseen result; SA1 now separately approves the generated package. The prior 17-story/59-scenario document and personas are preserved verbatim with hashes in the SP1 receipt entry of audit.md. Earlier S1–S3/SC1 answers and historical approvals remain unchanged.

## Main changes to existing stories

| Original story | Current treatment | Change for review |
| --- | --- | --- |
| US-01 | US-01 | Retained outcome; one-to-ten inclusive days, solo/groups, three per-person categories and richer trip inputs replace the former five-day/solo/activity-only rules. |
| US-02 | US-02; voice US-21, profile/history US-20/38 | Expanded to adaptive multi-fact conversation, correctable inferences and conflict handling; retain the three optional-turn limit. |
| US-03 | US-03; search/baseline US-22; verification/ranking US-23 | Retain local discovery; separate shared accounting/evidence assessment and apply mode-specific locality instead of a universal one-overlap cap. |
| US-04 | US-04; saved ownership US-13 | Extend grounding to dining/hotels, authenticated owner/trip/session and durable citations with freshness limits. |
| US-05 | US-05; lodging/dining US-24/25 | Retain daily cards/count/shortfalls and distinguish alternative plans and non-activity stops. |
| US-06 | US-06; claim checks US-23 | Retain hours/durations/buffers and add arrival/departure, bookings, pace/free time and lodging separation. |
| US-07 | US-07; currency US-41 | Split category/party-cost understanding from dated ECB comparisons; replace activity-only totals and preserve uncertainty/freshness/rounding rules. |
| US-08 | US-08; locks US-30; favorites/feedback US-36/37 | Retain rating goal; stars replace thumbs/presets, with separate explicit protection, favorites and private post-trip free text. |
| US-09 | US-09; protection US-30 | Same controlled-change goal, now explicit tweaks/swaps with preview and confirmation rather than thumbs-down-only replacement. |
| US-10 | US-10 | Retain accepted item and explain failure/quota; broaden-preference suggestions use the confirmed-change flow. |
| US-11 | US-11; genuinely new trip US-35 | Split change scope from new-trip creation; future-only/current choices replace forced discard, and saved history is preserved. |
| US-12 | US-12; specific fallback stories | Retain bounded retries/progress/preservation and expand provider fallbacks; no extra numeric limits invented. |
| US-13 | US-13; account access US-19 | Retain authoritative evidence goal, adding durable saved records/quotas with reauthorization; restart no longer means erasing selected saved trips. |
| US-14 | US-14; voice US-21 | Retain English keyboard/Chrome/Safari support and add responsive layouts and complete text fallback. |
| US-15 | US-15 | Retain team-only ten-input evaluation; stars plus approved minimal mode/local/index fields replace old rating schema, with private feedback excluded. |
| US-16 | US-16 | Retain final-only/latest-rating/denominator rules; four/five stars define approval, locality is mode-specific and hotel alternatives are not extra itineraries. |
| US-17 | US-17; owner deletion US-40 | Retain post-demo ratings deletion and include approved demo app-data wipe; distinguish earlier user-controlled account deletion. |

## New and split outcomes

These 24 new IDs express approved requirements or split broad earlier stories; none is an added unapproved product feature.

| New story | Outcome | Approved requirements |
| --- | --- | --- |
| US-18 | Create and verify an account | FR-20 |
| US-19 | Sign in to my own saved data | FR-20, FR-16 |
| US-20 | Save a reusable profile | FR-20, FR-02 |
| US-21 | Use an English spoken interview with text fallback | FR-21, FR-02, FR-17 |
| US-22 | Get discovery within a clear shared allowance | FR-03, FR-04, FR-28, FR-15 |
| US-23 | Understand evidence-based fit and freshness | FR-28, FR-09, FR-05, FR-06 |
| US-24 | Choose a lodging-based itinerary | FR-22, FR-03, FR-04, FR-10 |
| US-25 | Review suitable dining suggestions | FR-22, FR-10, FR-07, FR-08, FR-06 |
| US-26 | Inspect the trip on a map | FR-23, FR-22 |
| US-27 | See sourced weather in my preferred temperature unit | FR-29, FR-13 |
| US-28 | Explore nearby cached recommendations | FR-24, FR-03 |
| US-29 | Deliberately discover additional nearby options | FR-24, FR-03, FR-13 |
| US-30 | Protect accepted activities from changes | FR-13, FR-12, FR-08, FR-25 |
| US-31 | Track my own bookings using external links | FR-25, FR-13, FR-10 |
| US-32 | Share an intentionally read-only trip | FR-25, FR-10 |
| US-33 | Read a shared plan without editing access | FR-25 |
| US-34 | Download a calendar file for my accepted plan | FR-26 |
| US-35 | Start a genuinely new trip while keeping history | FR-14, FR-16, FR-03, FR-04, FR-01, FR-02 |
| US-36 | Save favorites for later planning | FR-12, FR-27, FR-16 |
| US-37 | Give private post-trip feedback | FR-12, FR-27, FR-16 |
| US-38 | Revisit history and use it as correctable context | FR-27, FR-16, FR-02 |
| US-39 | View truthful monthly and yearly recaps | FR-27 |
| US-40 | Delete my account and retained data | FR-20, FR-16, FR-27 |
| US-41 | Understand dated currency comparisons | FR-11, FR-10, FR-13 |

## Persona and role changes

| Persona / role | Retained identity and revised treatment |
| --- | --- |
| P01 Recent Graduate | Retained cultural/budget motivation; now category/party costs, hotel alternatives and confirmed changes |
| P02 Abroad Student | Retained local-exploration/event motivation; now reusable profile/history and cached nearby suggestions |
| P03 Cultural Explorer | Retained hobby/local/pop-up motivation; now selectable attraction mode, evidence-based fit, favorites and private feedback |
| R01 Team Evaluator | Retained project role; stars, mode-specific metrics, minimal revised export fields and demo-data cleanup |
| R02 Read-only Trip Recipient | Added interaction role as approved in SP1; read shared content only, no new demographic persona/account tier or editing authority |
| Organizer | Traveler's editing responsibility; not a new persona. Solo/group planning is available to all three |

No biography, demographic restriction, researched user claim or fourth traveler persona is invented. Scenario illustrations are not new evaluation fixtures. All three travelers map to US-01–14, US-18–32 and US-34–41; R02 maps to US-33 and R01 to US-15–17. Emphasis does not restrict access to otherwise shared traveler capabilities.

## Instructor-feedback coverage

The adaptive conversation is explicit in US-02: extract several facts at once, skip known information, distinguish strict/flexible and lasting/trip-specific wishes, surface correctable inferences, resolve conflicts, limit optional clarification and confirm the summary. US-20/21/38 describe reusable profile/history context and conditional English speech with a complete typed fallback. This is specified behavior, not evidence that the LLM already performs it.

The discovery strategy is explicit in US-22/23/03/04: relevant neighborhood/local-language queries, permitted non-social sources, shared allowances and a separate cached baseline, claim/date verification, evidenced locality, seven-factor heuristic explanations, uncertainty and authoritative source ownership. Essential unsupported claims are rejected and sparse results stay honest.

## Coverage and review checks

- All 29 FRs map to stories, all six NFRs retain cross-cutting obligations, and all fifteen DEF items retain their later gate and affected outcomes.
- All 41 stories have a role/value narrative, context dependencies, requirement references and labeled acceptance criteria.
- Criteria cover valid/invalid trips, required-field corrections, denied/unsupported speech/location, unverified facts and prices, dated events, quota exhaustion, baseline failure, category/party/currency arithmetic, protected changes, stale requests, ownership, deletion and empty evaluation denominators.
- INVEST review checks meaningful outcomes, explicit dependencies, implementation flexibility, useful value, later estimability, bounded size and observable acceptance. No effort estimate or implementation priority is invented.
- No policy is silently changed to five days, solo-only, thumbs/presets-only, universal one-overlap, fresh quota on reload or loss of saved trips on restart. References to those old policies are labeled history/lineage.
- Existing story IDs and original answer text are preserved; new approval is required for revised artifacts. Historical design/unit documents remain unchanged and require reconciliation at their gates.
- Markdown structure, story/criterion IDs, role/requirement/deferral mappings, relative links and visible answer blocks are checked before presentation. The final audit entry records actual validation results and protected-file comparisons.
- Source/example code, root approved input documents, requirements, original question files, rules and downstream design/unit artifacts remain unchanged by this story-generation interaction. No application tests or integrations run.

The deletion stories make clear that app-controlled access must be revoked; already downloaded copies cannot be promised remote erasure. Sharing/revocation mechanics remain DEF-08/13. This is an explicit limit of the approved export/deletion behavior, not a chosen new delivery mechanism.

## Decisions still deferred

No database, authentication/email provider, map/geocoding/weather provider, speech support matrix, calendar/sharing format, scoring weight, detailed price normalization, rate parser, fixture contents, PBT framework, changed resource bound or precise revision-event schema is chosen here. The stories identify their dependencies in DEF-01–15. Planned Qwen/Tavily/ECB behavior still needs actual integration/quality checks at its authorized stage.

If design reveals infeasibility, the team must review the affected scope or constraint. Generating these stories does not silently drop features or authorize purchases/provider substitutions.

## Extension applicability

Security Baseline is disabled by C5=B and skipped. Resiliency Baseline is disabled by Q17=B and skipped. Product privacy/failure requirements remain covered.

Partial PBT remains enabled; its implementation checks are N/A at this document stage, individually recorded in [stories.md](../user-stories/stories.md#extension-compliance-at-this-story-stage):

| Rule | Result and reason |
| --- | --- |
| PBT-01 | N/A — advisory; functional property design is later |
| PBT-02 | N/A — no serialization code/tests; round-trip obligation retained |
| PBT-03 | N/A — no pure-function code/tests; invariant obligation retained |
| PBT-04 | N/A — advisory; no new mandatory stateful PBT |
| PBT-05 | N/A — advisory; no oracle implementation |
| PBT-06 | N/A — advisory; no stateful/live-model test expansion |
| PBT-07 | N/A — no generators; domain-aware obligation retained |
| PBT-08 | N/A — no test/CI execution; shrinking/seeds/CI retained |
| PBT-09 | N/A — selection/configuration remains DEF-05 |
| PBT-10 | N/A — advisory; example scenarios retained |

No applicable extension blocker was identified. No successful implementation, test, source verification, email delivery or achieved KPI is asserted.

## Files and records updated

- [stories.md](../user-stories/stories.md): complete current stories, criteria, cross-cutting obligations, coverage, lineage and extension review.
- [personas.md](../user-stories/personas.md): retained archetypes, updated needs/constraints, organizer/recipient treatment and mappings.
- This review and [SA1 approval questions](inception-revision-user-stories-approval-questions.md): itemized changes and one blank artifact-approval question.
- [Story plan](story-generation-plan.md): RP5 and RG1–RG8 complete after actual SA1 approval.
- [Revision plan](inception-revision-plan.md): R4.2–R4.4 complete; Workflow Planning revision is next within R5; R6 remains pending.
- [Audit](../../audit.md): append-only raw chat/answer records, received/pre-change and generated snapshots, actual recording times and validation results.
- [State](../../aidlc-state.md): current story artifact-review gate and next authorized action.

## Artifact approval received

SA1=A explicitly approves this package, recorded at 2026-12-09T22:29:55Z. The complete original answer is preserved in [SA1](inception-revision-user-stories-approval-questions.md) and audit.md. Story criteria, persona behavior and original answer bodies are unchanged by recording approval.

The next stage is Workflow Planning revision, with its own plan approval before Application Design revision. Construction remains on hold pending completed revisions, separate permission and the discussed new-chat handoff. Nothing is committed or pushed.
