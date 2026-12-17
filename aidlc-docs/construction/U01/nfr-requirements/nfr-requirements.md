# U01 NFR Requirements

**Status:** Approved at 2026-12-10T20:28:38Z (UTC recording time). [Plan and answers](../../plans/U01-nfr-requirements-plan.md). [Approved requirements](../../../inception/requirements/requirements.md).

| Requirement | Acceptance and evidence |
| --- | --- |
| NFR-01 Local model | Qualify qwen3:4b on the reference M3/8 GB laptop before model-dependent implementation. Exercise synthetic intake, typed query proposals, source-grounded drafting, malformed-response recovery and a ten-day, multiple-variant workload. Use supplied synthetic provider evidence. Record cold/warm latency, peak memory and measurement method, valid/invalid replies, citation correctness and failures. Separate simulated app recovery from live model observations. Repeat the large workload with the integrated app. |
| NFR-02 Privacy and security | Verify real email verification, owner/trip/session checks and deletion/revocation, protection of verification and password material, source authorization, safe fetch/display and export allowlists. Retain approved runtime secret handling and two-idle-hour session expiry. Exclude raw audio, full chats, location history and identifying evaluation crosswalks from durable storage. Test minimal provider/diagnostic disclosure and app loopback. |
| NFR-03 Maintainability and responsiveness | Preserve typed versioned contracts, status outcomes and bounded Python orchestration. Verify visible acknowledgement within one second of submission in a controlled local browser check with delayed provider fixtures, plus updates on meaningful phase transitions and on completion or failure. |
| NFR-04 Test and accessibility evidence | Target at least 80% deterministic preference/itinerary-validation line coverage. Use example, API, integration, property and controlled live checks. Verify native desktop Chrome and Safari at desktop and narrow viewport widths with zoom, keyboard, focus, contrast, labels and text status. Try speech and typed fallback on available supported desktop combinations; record actual OS, browser/version, outcomes and gaps. Desktop emulation is the selected narrow-screen evidence. Every teammate runs the app; one verifies setup from the README on a fresh environment. |
| NFR-05 Partial property-based testing | Use Hypothesis with pytest, domain-aware generators, shrinking, reproducible seeds and CI. Cover eligible pure functions and serialization round-trips alongside example and integration coverage. |
| NFR-06 Admission, availability and recovery | One active planning operation per trip. Return an immediate conflict for a second distinct request with running status, keep the accepted plan visible and allow a deliberate retry after completion. Keep replays idempotent and stale writes blocked. After interruption show accepted content and the last recorded operation type and recovery status from safe metadata. Require re-entry of transient change details; retain spent attempts and reusable evidence. Verify concurrency, timeout, restart, cancellation and late results. |

## Bounds and unresolved work

Keep 120 seconds/model call, 30 seconds/search or rate call, 300 seconds/generation or update, twelve model calls including retries, and the 8,192-output-token and 64 KiB structured-response ceilings. Discovery remains min(2 × confirmed days, 10) and up to five results per attempt with separate baseline. Measure the integrated large case with up to three suitable hotel variants, evidence verification and dated costs. Record actual workload, model calls, output quality and resource usage and which caps held. Review any limit or product change through DEF-15 before dependent code. No hosted uptime or physical-mobile acceptance target has been selected.

DEF-04/08/09 carry session, auth, recovery and speech mechanics to NFR Design. DEF-05 configuration follows framework selection. DEF-06 calls for early real model checks. DEF-02/07, DEF-10/11 and DEF-15 retain verification of provider access, parsers, freshness and finite provider/operation costs and bounds. Use the Functional Design ceilings as workload inputs. Build and Test records actual results, ratings and failures. No measured performance or test results are asserted.

## December 15, 2026 · Optional inference pilot

Preserve existing deadlines, partial property testing and local operation. Gate every hosted call on credit isolation, a verified reservation, minimized content and explicit activation. Measure 60–90 seconds as an aspiration only.

[Amended design](../nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../plans/U01-code-generation-plan.md#step-8-amendment)

## Step 8.8 · Option C design direction · 15 December 2026

Measure latency and cost across all turns and tool calls. Report omitted interests, unsupported claims, rejected matches, false pins and fallback use separately. Design targets include no unsupported confirmed facts, no unauthorized writes, no unaccounted charges and a bounded 90-second generation attempt. Test privacy, cancellation, prior-state recovery and compatibility with the existing local planner. Targets remain unverified.

[Proposed planning architecture and acceptance checks](../nfr-design/option-c-planning.md) · Implementation pending explicit approval.

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../nfr-design/8091-planning-refactor.md) · Implementation pending.

For the amended GPT-led path only, D04 replaces discovery limits with min(6 + 2 × inclusive days, 18) shared attempts and ten results per attempt. Preserve baseline, privacy, deadlines, single-flight access, receipts, cancellation and all NFR-01–06 evidence obligations. No automatic adoption of experimental turn or response limits.


## 8090 scope decision · 16 December 2026

FR-15 and US-12.AC2 for 8090. Replace the historical twelve-call aggregate with the existing coordinated bounds of at most 40 nomination calls per generation, separately bounded review and repair, and 40 authenticated Basic search attempts shared per trip including baseline and revisions. These limits count different operations. No unbounded retries or new headroom for expenditure. Keep the 300-second operation bound, 120-second model and 30-second search/rate maxima and tighter applicable deadlines. Measure wall time and first binding limit. Approximately 35 seconds is an objective. Preserve the shared USD 30 ceiling, promotional window, free search capacity, durable holds, settlement and privacy protections. Verify actual enforcement before acceptance.

## U01 submission scope · 16 December 2026

Apply the [approved four deferrals](../../plans/U01-scope-review.md) to the frozen prototype. The implementation is unchanged. Preserve draft acceptance and ownership, source checks and disclosure of unresolved locations. Measure gaps in visit coverage and compound edits. For NFR-02, server-side guest expiry and revocation are deferred only for local synthetic use on a trusted laptop. Privacy and cleanup remain required. No testing, performance or spending limits changed.
