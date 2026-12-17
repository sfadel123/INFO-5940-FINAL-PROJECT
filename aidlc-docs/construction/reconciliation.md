# Construction evidence review · December 15, 2026

This historical review predates [generated-code approval](plans/U01-code-approval.md) and [formal Build and Test](build-and-test/build-and-test-summary.md). The original observations follow.

**The recorded decisions support the work through U01 Code Generation Step 8.** The team has not accepted the generated code or completed whole-product Build and Test. This review records evidence only. Publication and merge remain separate decisions.

## Reconciliation results

| Check | Result | Evidence |
|---|---|---|
| Original private snapshot | All 513 timestamped records preserved, including 254 already public and 14 earlier backfills | 490 unchanged and 23 with targeted privacy substitutions. The public Inception prefix is byte-identical. |
| Uploaded snapshot | 482 of 482 retained in order | 461 exact and 21 with privacy edits. All 460 records from the older local audit are also present. These are overlapping versions. |
| Prior proposal | All 520 preserved | The private snapshot plus six labeled supplements and the first documentation review request. |
| Final audit | 522 timestamped record headers plus appendices | Two further documentation requests account for the increase. The appendices include 23 historical user turns, two first recovered by search, 19 more from initial browser work and two more in this pass. Each is counted once. |
| Numbered answers | 42 of 42 choices and accompanying explanations verified | 13 FD, 6 NR, 7 ND and 16 PRE. FD13 is the plan signoff. The unfinished PRE13 reply was followed by a full answer. |
| Formal stage decisions | Five of five reached so far verified | Functional Design, NFR Requirements, NFR Design, Infrastructure Design and the U01 Code Generation plan. The first two use next-stage wording in context. |
| Known outstanding decisions | Generated-code acceptance and formal Build and Test approval | Neither was granted by an implementation instruction or a direction to recover documentation. |

Read the [decision and answer index](README.md) for plan links and line numbers. In the [audit](../audit.md), search for “Original chat review · Additional evidence” and “Final reconciliation of the original Construction conversation”. The latter supplies times that the earlier review could not establish. The three later documentation exchanges are separate from the original chat.

## What the evidence supports

| Audit records | Work, rationale and decision | Supporting record |
|---|---|---|
| 255–287 | Handoff, party and room limits, retained requests, user resolution of conflicts, duplicate control and early workload testing. The team asked for explanations before choosing. | [Functional plan](plans/U01-functional-design-plan.md) and [NFR plan](plans/U01-nfr-requirements-plan.md) |
| 288–317 | One model-backed operation, budget priority, live updates and interruption handling reflected the available laptop and free-access constraint. PRE answers informed infrastructure planning. | [NFR Design](plans/U01-nfr-design-plan.md), [Infrastructure Design](plans/U01-infrastructure-design-plan.md), [approved plan](plans/U01-code-generation-plan.md) |
| 318–350 | Python setup, sample save, bounded Qwen via Ollama, failed previews, startup delays, browser script delivery and Tavily source testing. Early opt-in keyless work has different provenance from the later authenticated runs. | [Model selection](U01/code/qwen-selection-review.md), [preview](U01/code/preview-workflow.md), [search configuration](U01/code/tavily-configuration.md) |
| 351–408 | Named venues, hours, admission and currency evidence, budget revisions, calendar, maps, weather, conversational intake and Paris partial extraction. Unverified costs remain distinct from confirmed prices. | [Implementation and verification](U01/code/implementation-verification.md), [business logic](U01/code/business-logic-summary.md) |
| 409–451 and earlier backfills | Local transcription, the Rome review loop, typed confirmation, inline summaries and quality corrections. User feedback motivated more contextual interpretation while deterministic rules retained validation. | [Rome findings](U01/code/rome-audit.md), [contextual planning](U01/code/contextual-planning.md) |
| 452–469 | Sparse checked venue links and incomplete coordinates motivated the isolated Geoapify pilot. The trial did not authorize a production provider change. Frontend work remained within the approved architecture. | [Pilot decision](U01/code/ADR4-pilot.md), [frontend handoff](U01/code/frontend-handoff.md) |
| 470–483 | Rome interpretation, targeted evidence association, Split restaurant checks, Increments 3–4 and London feedback. The final attachment acknowledgment does not establish a response to every London issue. | [Interpretation](U01/code/interpretation-review.md), [Split](U01/code/split-evidence.md), [workspace](U01/code/workspace-review.md) |
| 484–513, continuation | Recovery, London corrections, Step 4 identity and Increment 5 authorization, Tromsø, authenticated search and quality work. Gmail activation, acceptance and publication were separate. | [Increment 5](U01/code/increment-5-review.md), [Tromsø](U01/code/tromso-repeat.md), [quality verification](U01/code/quality-verification.md) |

## Method and limits

The original “Summarize design planning” conversation was reviewed through its signed-in interface and timestamped conversation excerpts. A complete ordered export was unavailable. The three local chat exports predated Construction. No account-wide export was requested. The browser retained recent messages beside much older ones. After excluding the repeated end section, blank text and consecutive duplicate windows, 132 of 166 transitions between sampled user-text windows had a shared message. The remaining 34 transitions are unproven joins, not a count of missing messages. Matching short messages can recur. This is a continuity check only.

All 42 original choices were read directly. A normalized comparison of the complete answer lines against the audit, plan answers and index used lowercase ASCII letters and digits, ignoring spacing and punctuation. Rolling checksums matched for every line. Original spelling remains intact. The five gate replies were checked against their surrounding decisions. For the 23 recovered turns, the browser supplied user text and targeted search supplied times. Most replies are labeled summaries. Two extended answers are transcribed. No send time was inferred from a later log entry.

No known numbered answer, reached approval or substantive decision remains missing from this comparison. Remaining uncertainty concerns the exact wording and timing of every response, screenshots, attachment contents, possible other unlogged exchanges and some earlier backfill times. This evidence supports the course requirement to show team participation and approvals through the current stage. It cannot certify a verbatim transcript, a final grade or overall process compliance.

## Material course risks

- The five decisions were consolidated later in local checkpoint 923a803. Separate gate commits and pushes were missed. Individual context resets remain unverified. Documentation recovery cannot retroactively satisfy those requirements.
- Finish current verification, reconcile the final requirements, stories and design with implementation, complete Step 9 traceability and obtain generated-code approval. Then conduct formal Build and Test and obtain its approval. The recorded 270-test regression run is interim evidence.
- Confirm final README scope and collaboration, fresh installation, remaining live checks and submission access. No new application tests were run for this documentation review.

## 16 December 2026 · Publication supplement

This supplement preserves the earlier recovery report and its limits. The baseline for this update is the later public checkpoint 839471f. The earlier 522 headers describe the recovery checkpoint only. Private be3b68c preserves 58 modified and eight newly tracked files before reconciliation. Private 1edac1a records the updated plan, workflow and evidence. Private hashes are provenance references, not public dependencies.

The published [audit](../audit.md) preserves its earlier bytes. The additional 27 uniquely identified events include delayed entries, developer requests, implementation approvals, failures, financial authorization, comparative testing and this publication decision. The earlier read-only review was recorded on receipt of write authorization. The event identifiers and order match the local audit. This check does not certify every historical conversation or reset. No reconstructed timing or new stage approval is claimed.

The public copy withholds three private traveler prompts and a pasted itinerary, retaining the decisions, reported failures, erratum and [comparison](U01/code/interactive-comparison.md). The test_advisor.py, test_streaming.py and test_preview_workflow.py copies use the previously sanitized review fixtures. The 134 application and script files match the private checkout byte for byte. Credentials, runtime stores, raw provider records and private ledgers are excluded. Aggregate cost history is retained for accountability.

An isolated export of the staged application and public tests passed 448 offline checks using Python 3.12 and seed 5940 with one existing TestClient deprecation warning. It used prepared dependencies. This does not constitute a clean-laptop install, live evaluation or Build and Test. The subsequent guide and audit updates cover publication only.

Separate early gate commits and pushes remain missed. Historical context resets remain unverified. Keep the PR unmerged and the default unchanged. Team review, approved implementation, coverage and traceability, outstanding gates, real build results, final documentation alignment, fresh setup, accessible repository and video links, and individual peer evaluations remain outstanding or unverified.
