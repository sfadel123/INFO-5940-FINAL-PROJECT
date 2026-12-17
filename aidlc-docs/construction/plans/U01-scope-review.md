# U01 scope review · 16 December 2026

Approved by the team on 16 December 2026. The [requirements](../../inception/requirements/requirements.md), [stories](../../inception/user-stories/stories.md) and [NFRs](../U01/nfr-requirements/nfr-requirements.md) incorporate the four exceptions below. All other obligations remain in force.

## Submitted implementation

Review the frozen U01 code at public b31f3ce. The coordinated 8090 path uses GPT-5.4 mini, authenticated Tavily and Python scheduling, with guest storage, revisions, exports and maps. Preserve 8040 and 8091.

## Approved changes for the deadline

| Existing obligation | Approved disposition for this submission | Evidence retained |
|---|---|---|
| FR-07, FR-22, US-05 and US-25 | Defer further alias matching and automatic repair of missing experiences and meals. Keep distinctness and coverage as measured quality targets. | Rome repeated one attraction, omitted a class and left three meals open. |
| FR-13, US-09–11 | Defer reliable completion of every compound live change. Keep draft review, explicit acceptance and protection of saved trips required. | Offline swaps and rejected saves passed. A live substitution failed. |
| FR-23, US-26 | Defer further work on unmatched places. Keep source checks, unresolved status and readable text required. | London had 11 of 12 distinct locations resolved. Correctness of every pin remains unverified. |
| FR-16, US-13 and US-40 | Defer implementing and verifying server-side guest expiry and revocation for this local prototype only. Restrict demonstrations to synthetic trips on a trusted laptop. Keep owner checks and privacy obligations. | The digest lookup has no time check. A browser cookie can outlive the intended use. Temporary data cleanup is separately unverified. |

The team deferred work to meet the submission deadline. The underlying defects remain. Preserve previous failures and the 90.27-second Rome observation against the 35-second objective. Cost accuracy, provider safeguards, the USD 30 cap and all other obligations remain unchanged. No additional paid runs.

## Evidence still needed

The team reports reviewing code and watching one member run the application. The build was unspecified. NFR-04 still calls for individual runs, native device checks and fresh setup. Verify the README on a new laptop before submission. Record any missing checks as such. The product evaluation needs actual anonymous ten-case results. Individual Canvas peer evaluations are separate.

The prior [verification](../U01/code/implementation-verification.md) and [criteria](../U01/code/criterion-review.md) remain applicable. The public and working snapshots each passed 519 local tests with 84.02% combined preferences and validation coverage. The [push](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49932112282) and [PR](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49932124373) jobs passed on b31f3ce. Hosted totals were not independently read. Partial PBT-02 and PBT-03 coverage still needs review. PBT-07, 08 and 09 have constrained generators, seeded shrinking and Hypothesis evidence.

## Question 1

Should the four proposed deferrals apply to the frozen U01 submission?

A) Approve these four scope changes only. Preserve the evidence and outstanding obligations.

B) Request changes. Identify which proposed deferrals to revise or reject.

C) Other (describe).

[Answer]: A — Approved all four scope changes on 16 December 2026.

This decision is separate from generated-code acceptance and does not authorize Build and Test.
