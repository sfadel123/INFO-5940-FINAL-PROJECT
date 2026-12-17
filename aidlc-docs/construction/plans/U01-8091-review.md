# U01 · 8091 decision review

[Audit and proposal](../U01/nfr-design/8091-decision-audit.md)

- [x] Verify the listener, checkout, active dispatch and scope.
- [x] Trace intent, research, economics, geography, scheduling, edits, presentation and safeguards.
- [x] Compare operational limits with requirements and document regression cases.
- [x] Receive design direction. The team separated design approval from implementation.

## Historical question 1 · superseded before answer

Do you approve the proposed GPT-led decision and tool contracts for offline implementation and verification on the isolated agent path?

A) Request changes. Keep implementation paused.

B) Approve the proposed architecture and offline sequence only. Retain existing product limits and the unavailable-routing behavior until separate decisions.

C) Other. Specify the requested scope or changes.

[Answer]: Superseded. No combined authorization. See the decision below.

No option above authorizes additional provider spending, external routing integration, expanded product search limits, a new provider, a merge, legacy removal, Step 8.14 or formal stage advancement.

## Design decision · 15 December Eastern

D01 B, D02 B, D03 B, D04 B, D05 A, D06 B, D07 A approved as recommended. [Amendment](../U01/nfr-design/8091-planning-refactor.md). Approval is limited to documentation and detailed planning. The earlier combined question cannot authorize work.

## Implementation decision

Do you approve the 25-step plan as the sequence for U01 and authorize offline implementation and offline verification through the first browser handoff at step 13?

[Review the sequence](U01-code-generation-plan.md#interactive-refactor). Steps 1–13 cover R1–R3 including test authoring, local test execution and an isolated offline browser rehearsal. Preserve 8040, 8090 and the live 8091 process. No remote dispatch, live restart, spending, steps 14–25, Git operations, CI publication, provider change, legacy removal or formal stage advance.

A) Request changes. Keep all execution paused.

B) Approve the sequence and authorize both offline implementation and offline verification for steps 1–13 only. Stop at the browser handoff.

C) Other. Specify separate implementation and testing permissions and the stopping point.

[Answer]: B. Steps 1–13 and offline verification explicitly authorized. Stop at the handoff.
