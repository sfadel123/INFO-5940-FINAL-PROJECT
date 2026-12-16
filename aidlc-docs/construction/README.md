# Construction record · U01

**16 December 2026 · Read first.** [Current state](../aidlc-state.md) · [Documentation supplement](reconciliation.md#16-december-2026--publication-supplement) · [Three interactive configurations](U01/code/interactive-comparison.md) · [Pending 8090 plan](plans/U01-8090-stabilization.md). U01 remains in Code Generation. Historical gate references below are unchanged.

| Review question | Where to look |
|---|---|
| Which model and research design were authorized? | [Hosted inference](plans/U01-hosted-inference-questions.md), [Option C](plans/U01-option-c-questions.md), [study protocol](plans/U01-step-8-13.md) |
| What failed and what succeeded? | [Step 8.7](U01/code/step-8-7-comparison.md), [original observations](U01/code/step-8-13-live.md), [v2 results](U01/code/step-8-13-v2-live.md) |
| Which refactor work was approved? | [Design decisions and separate implementation authorization](plans/U01-8091-review.md), [amendment](U01/nfr-design/8091-planning-refactor.md), [verification record](U01/code/implementation-verification.md) |
| What changed after the intake failures? | [Transport and accounting](U01/code/8091-transport.md), [decision and outstanding requirements](U01/code/interactive-comparison.md) |
| What is authorized now? | Search [audit](../audit.md) for dec16-reconciliation-approved. Publication only. |


**Current stage**  Code Generation, Step 8 of 9. The plan has approval. Generated code and whole-product Build and Test await separate review. Operations is out of scope.

Use the [state](../aidlc-state.md) for current status and the [audit](../audit.md) for original messages. If GitHub truncates the large audit, use Raw or download it and search for the timestamps or event names below. Line numbers refer to this snapshot. Times retain their original recording zones.

See the [final evidence report](reconciliation.md) for the 23 recovered turns, answer checks and remaining course risks. The provenance paragraph describes the earlier 520-record snapshot.

## Decisions and transitions

| Gate | UTC recording time | Audit line | Recorded decision |
|---|---|---:|---|
| Separate start after the handoff | 2026-12-10 19:33:35 | 30399 | Team requested Construction under the revised baseline |
| Functional Design | 2026-12-10 20:10:48 | 31256 | Continue to Next Stage |
| NFR Requirements | 2026-12-10 20:28:38 | 31676 | Next stage |
| NFR Design | 2026-12-12 01:01:53 | 32855 | Approve and continue to Infrastructure Design |
| Local Infrastructure Design | 2026-12-12 01:04:33 | 32905 | Approve and proceed to Code Generation |
| [Code Generation plan](plans/U01-code-generation-plan.md) | 2026-12-12 01:08:13 | 32935 | Approve the U01 plan only |

FD13 was the earlier Functional Design **plan** decision. The five subsequent review decisions above are distinct. Infrastructure used PRE answers in advance. The historical [verification record](U01/code/implementation-verification.md) cross-checks the approvals.

## Questions and team answers

The plan links contain the full prompts, choices and explanations. The table indexes the actual answer text in the audit, including punctuation variants and the final PRE13 answer after clarification. Blank templates originally issued remain in the transcript.

| Question | Team answer | Audit line |
|---|---|---:|
| [FD01](plans/U01-functional-design-plan.md) | A- this is our MVP so we want to start with a smaller sample | 30726 |
| [FD02](plans/U01-functional-design-plan.md) | A- we want the planner to prompt the user so they can fill in missing information | 30785 |
| [FD03](plans/U01-functional-design-plan.md) | A- we want to retain prior requests and information by combining the previous conversation | 30811 |
| [FD04](plans/U01-functional-design-plan.md) | A- if spending exceeds or meets the new cap, it should let the user know as well | 30837 |
| [FD05](plans/U01-functional-design-plan.md) | A- our priority is to tailor the itinerary to fit the user's interests | 30896 |
| [FD06](plans/U01-functional-design-plan.md) | B- we want mode specific options | 30922 |
| [FD07](plans/U01-functional-design-plan.md) | A- we want the better-documented activities to have a better edge | 30983 |
| [FD08](plans/U01-functional-design-plan.md) | A- this is our MVP and we're comfortable keeping it on a smaller scale for now | 31009 |
| [FD09](plans/U01-functional-design-plan.md) | B- we want them to see an option where it might potentially work, and if they don't like it they can correct a commitment or explicitly resolve the conflitct | 31035 |
| [FD10](plans/U01-functional-design-plan.md) | A- we want to reduce duplicates | 31094 |
| [FD11](plans/U01-functional-design-plan.md) | B- mark it at the start date | 31120 |
| [FD12](plans/U01-functional-design-plan.md) | A- we want the change to be counted when it's requested | 31181 |
| [FD13](plans/U01-functional-design-plan.md) | A- we approve this plan | 31209 |
| [NR01](plans/U01-nfr-requirements-plan.md) | B- we want earlier evidence to see whether or not it can handle a large workload | 31443 |
| [NR02](plans/U01-nfr-requirements-plan.md) | A- we want an initial aknowledgement | 31469 |
| [NR03](plans/U01-nfr-requirements-plan.md) | A- we want the traveler to be able to see the current plan | 31523 |
| [NR04](plans/U01-nfr-requirements-plan.md) | B- we want the user to know what was interrupted | 31582 |
| [NR05](plans/U01-nfr-requirements-plan.md) | A- we want the voice to be checked on the supported desktop and be behavior to work on both mobile and desktop | 31608 |
| [NR06](plans/U01-nfr-requirements-plan.md) | A- this options works best for our MVP | 31634 |
| [ND01](plans/U01-nfr-design-plan.md) | A- we want to have one model backed planning operation for our MVP | 32164 |
| [ND02](plans/U01-nfr-design-plan.md) | B- We want baseline & budget checks to be prioritized | 32190 |
| [ND03](plans/U01-nfr-design-plan.md) | A- we want the server to send updates as they're happening | 32247 |
| [ND04](plans/U01-nfr-design-plan.md) | A- we want it to stop scheduling work if the browser connection drops but preserve what it had prior | 32273 |
| [ND05](plans/U01-nfr-design-plan.md) | B- we want a stay signed in choice | 32299 |
| [ND06](plans/U01-nfr-design-plan.md) | A- we think 10 minutes is adequate time | 32325 |
| [ND07](plans/U01-nfr-design-plan.md) | B- there's more information given | 32351 |
| [PRE01](plans/U01-nfr-design-plan.md) | A- this laptop is available | 32401 |
| [PRE02](plans/U01-nfr-design-plan.md) | B- no higher memory laptop is available | 32402 |
| [PRE03](plans/U01-nfr-design-plan.md) | A- both ca be made available next session | 32403 |
| [PRE04](plans/U01-nfr-design-plan.md) | A- we want an end-to-end tip flow first | 32404 |
| [PRE05](plans/U01-nfr-design-plan.md) | B- Start with the reference Mac | 32405 |
| [PRE06](plans/U01-nfr-design-plan.md) | A- No conflict is known | 32406 |
| [PRE07](plans/U01-nfr-design-plan.md) | A- we want to keep it inside the project folder | 32493 |
| [PRE08](plans/U01-nfr-design-plan.md) | B- we want a person to verify both profiles | 32494 |
| [PRE09](plans/U01-nfr-design-plan.md) | A- we want to run it on one computer. our gmail setup lead can run the test during our next session (chance this happens today) and check delivery in our test inbox. The owner will be Sophia | 32580 |
| [PRE10](plans/U01-nfr-design-plan.md) | A- we're only using ones with free access | 32582 |
| [PRE11](plans/U01-nfr-design-plan.md) | C- we will be using one laptop the entire time. we are collaborating regardless | 32584 |
| [PRE12](plans/U01-nfr-design-plan.md) | A- we want a shared record without another file | 32640 |
| [PRE13](plans/U01-nfr-design-plan.md) | A- We have GithubActions | 32720 |
| [PRE14](plans/U01-nfr-design-plan.md) | A- we have one reviewer coordinating the checks with the full team | 32721 |
| [PRE15](plans/U01-nfr-design-plan.md) | A: we want to keep the project moving on our deadline | 32803 |
| [PRE16](plans/U01-nfr-design-plan.md) | A: we have no known tooling restrictions | 32804 |

## Evidence and limits

- **Process.** The handoff starts at line 30330. A later recovery continuation is recorded under recovery-chat-resume-check-01. The first five gate decisions were consolidated in local checkpoint 923a803 after Inception 14b5103. Individual commits, pushes and resets cannot be credited retrospectively. Application snapshots on the public branch carry different commit IDs. Local IDs in the audit identify historical evidence and may not resolve on GitHub.
- **Design changes.** Read the [plan](plans/U01-code-generation-plan.md) section on changes requiring review. Conversational intake, qualitative budgets, optional lodging and interests, local transcription, and actual implementation paths need final reconciliation. The isolated [provider pilot](U01/code/ADR4-pilot.md) did not authorize production adoption.
- **Implementation.** The [frontend handoff](U01/code/frontend-handoff.md), [interpretation review](U01/code/interpretation-review.md), [workspace review](U01/code/workspace-review.md) and [Increment 5 review](U01/code/increment-5-review.md) document the successive scopes. See rome-step4-scope and rome-approve-five for the identity and frontend decisions. A limited account test is distinct from actual email delivery.
- **Tests.** Read the [Tavily review](U01/code/tavily-configuration.md) together with the later [four-city verification](U01/code/quality-verification.md). Later authenticated searches succeeded. A no-result Busan run, missing exchange data in the live Tromsø run and incomplete pins remain material. Do not treat evidence replay as a fresh browser pass.
- **Provenance.** The original public audit has 254 timestamped records. The recovered snapshot has 513 including the earlier 14 labeled backfills. Six new labeled supplements recover two visible messages and four question contexts. The seventh new entry records this review. No timestamps were backdated. Counts include assistant records and follow-ups, not just team messages. Original attachments and all private snapshots remain outside this package.
- **Redaction.** In the added material, private machine paths, attachment and conversation identifiers, temporary paths and prototype share links are marked. Local evidence links point to the repository copy. Names tied to approved team responsibilities remain. The existing Inception audit prefix is unchanged.

## Original Construction files

The following files were recovered or already present. Interim reports reflect their own dates. The formal Build and Test summary is outstanding.

### U01/code

- [ADR4-pilot.md](U01/code/ADR4-pilot.md)
- [amsterdam-quality.md](U01/code/amsterdam-quality.md)
- [api-summary.md](U01/code/api-summary.md)
- [business-logic-summary.md](U01/code/business-logic-summary.md)
- [contextual-planning.md](U01/code/contextual-planning.md)
- [environment-verification.md](U01/code/environment-verification.md)
- [frontend-handoff.md](U01/code/frontend-handoff.md)
- [frontend-summary.md](U01/code/frontend-summary.md)
- [geoapify-pilot.md](U01/code/geoapify-pilot.md)
- [implementation-verification.md](U01/code/implementation-verification.md)
- [increment-5-review.md](U01/code/increment-5-review.md)
- [interpretation-review.md](U01/code/interpretation-review.md)
- [interpretation-transcripts.json](U01/code/interpretation-transcripts.json)
- [london-review.md](U01/code/london-review.md)
- [preview-workflow.md](U01/code/preview-workflow.md)
- [quality-verification.md](U01/code/quality-verification.md)
- [qwen-selection-review.md](U01/code/qwen-selection-review.md)
- [repository-summary.md](U01/code/repository-summary.md)
- [rome-audit.md](U01/code/rome-audit.md)
- [rome-chat-review.md](U01/code/rome-chat-review.md)
- [rome-chat-trace.json](U01/code/rome-chat-trace.json)
- [rome-evidence.md](U01/code/rome-evidence.md)
- [rome-timing.txt](U01/code/rome-timing.txt)
- [rome-trace.json](U01/code/rome-trace.json)
- [split-evidence.md](U01/code/split-evidence.md)
- [split-research.md](U01/code/split-research.md)
- [structured-venue-decision.md](U01/code/structured-venue-decision.md)
- [tavily-configuration.md](U01/code/tavily-configuration.md)
- [team-evaluation-run-sheet.md](U01/code/team-evaluation-run-sheet.md)
- [tromso-repeat.md](U01/code/tromso-repeat.md)
- [tromso-review.md](U01/code/tromso-review.md)
- [trotters-chat.md](U01/code/trotters-chat.md)
- [venue-coverage.md](U01/code/venue-coverage.md)
- [workspace-review.md](U01/code/workspace-review.md)

### U01/functional-design

- [business-logic-model.md](U01/functional-design/business-logic-model.md)
- [business-rules.md](U01/functional-design/business-rules.md)
- [domain-entities.md](U01/functional-design/domain-entities.md)
- [frontend-components.md](U01/functional-design/frontend-components.md)

### U01/infrastructure-design

- [deployment-architecture.md](U01/infrastructure-design/deployment-architecture.md)
- [infrastructure-design.md](U01/infrastructure-design/infrastructure-design.md)

### U01/nfr-design

- [logical-components.md](U01/nfr-design/logical-components.md)
- [nfr-design-patterns.md](U01/nfr-design/nfr-design-patterns.md)

### U01/nfr-requirements

- [nfr-requirements.md](U01/nfr-requirements/nfr-requirements.md)
- [tech-stack-decisions.md](U01/nfr-requirements/tech-stack-decisions.md)

### plans

- [U01-code-generation-plan.md](plans/U01-code-generation-plan.md)
- [U01-functional-design-plan.md](plans/U01-functional-design-plan.md)
- [U01-infrastructure-design-plan.md](plans/U01-infrastructure-design-plan.md)
- [U01-nfr-design-plan.md](plans/U01-nfr-design-plan.md)
- [U01-nfr-requirements-plan.md](plans/U01-nfr-requirements-plan.md)
