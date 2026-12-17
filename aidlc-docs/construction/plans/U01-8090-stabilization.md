# 8090 MVP stabilization plan

16 December 2026 · Construction / U01 / Code Generation · **Approved for local P1 and P2 · see dated authority below**

Use the existing Python-coordinated GPT-5.4 mini path. Keep the intake flow, confirmation, source ownership, authenticated Tavily, Python scheduler, advisory ranking, local-time checks, protected visits, edit acceptance, storage and frontend. Preserve the other implementations. This decision selects a development foundation only. No change to deployment defaults, historical results, financial enforcement, formal acceptance or outstanding course requirements.

## Priority 1 · Make the first draft useful

1. **Identify venues before scheduling.** In `application/establishments.py`, `venue_record.py` and `day_plan.py`, use the source listing and corroborating name, address, branch and provider evidence. Collapse title fragments, headings and booking variants of one establishment. Keep distinct branches and separate listings in multi-venue articles. In `coordinator.py`, reuse eligible alternatives first, then spend remaining discovery capacity on uncovered slots. **Pass** when the repeated-listing fixture yields one establishment, headings produce no stops, distinct branches survive and feasible alternatives fill open meals. Preserve requested repeats. Explain real gaps. FR-03–07, 22, 28.

2. **Carry requests through selection.** In `application/advisor.py`, `planning.py`, `research.py`, `coordinator.py` and `day_plan.py`, reconcile the existing extraction fields once. Keep activities, food preferences, dining affordability and explicit exclusions distinct. Prioritize feasible requested experiences before optional fillers. **Pass** when a requested class appears once in confirmation and on the schedule given a suitable evidenced option. A closed, unavailable or unaffordable option produces a clear reason or alternative. Test a different kind of workshop, corrected preferences and a legitimate joint meal/activity. FR-02–08, 13, 22.

3. **Strengthen the existing final review.** In `application/day_review.py` and `coordinator.py`, include the original requested experiences, unmet items, normalized identities and concise evidence. Prioritize contradictions and gaps over timing refinements. Use existing selection and rescheduling for a bounded repair, then recheck feasibility and coverage. **Pass** when planted duplicates and missing experiences are repaired where feasible, fixed visits survive, and unresolved issues or skipped review are disclosed. No second agent or unbounded retries. FR-07–10, 13, 15, 28.

## Priority 2 · Make evidence and costs usable

4. **Resolve the whole map after consent.** In `static/app.js`, `web/routes.py`, `geography/preview.py` and `locations.py`, continue existing batches sequentially for the same authorized trip version. Cache and deduplicate queries, use supported aliases and addresses, stop on cancellation, version change or provider limits. Keep results independent of day filters. **Pass** when one consent action processes all 15 eligible stops without further clicks under normal conditions. Show progress, explicit unresolved or interrupted states and verified pins only. No requests before consent. No fabricated coordinates or travel times. Follow [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/) including application-wide maximum one request/second, identification, attribution, caching, public places only and no periodic scans. Keep this work off the generation path. FR-23, 29, NFR-02, 06.

5. **Price the applicable offer.** In `application/research.py`, `estimates.py`, `currency/offers.py`, `costs.py` and `ecb.py`, associate the evidence with the correct venue, ticket, date, eligibility and party basis. Keep existing decimal arithmetic, categories and pinned ECB snapshot. **Pass** when missing or ambiguous prices remain unknown, zero requires applicable free evidence, conditional discounts stay conditional and partial totals remain labeled. Verify group vs per-person pricing, conversion failure and rounding. FR-09–11.

6. **Personalize from available evidence.** In `application/stop_info.py`, `experience.py`, `timing.py` and the existing selection request, use GPT to connect a supported feature to a stated preference. Prefer sourced durations, otherwise label pace- and activity-specific estimates. **Pass** when each sufficiently documented stop explains its fit, a short visit and a substantial workshop receive defensible times, and sparse evidence results in honest uncertainty. No per-stop inference loop. FR-06–08, 28.

7. **Simplify display.** In `static/app.js` and, only if necessary, `app.css`, remove estimated spend from day headings. Consolidate repeated technical notices in Details while keeping important uncertainties and actionable warnings visible. **Pass** when desktop and mobile preserve stop prices, Budget totals, sources, keyboard navigation and clear map states. FR-07, 10, 17.

## Verification and handoff

- After approval, use isolated evidence and the real guest frontend. Exercise a prior failure and unseen inputs, including sparse data, distinct branches, consent refusal, partial pricing, edit, save and reopen. Check shared paths for regressions. Preserve the two-to-four daily activity target excluding meals, local hours, buffers, mandatory budgets and honest shortfalls.
- Baseline observation: 27.12 seconds, 15 slots, five meal labels from one restaurant's sources, one missing requested experience. One map batch left 11 pending. These are diagnostic observations only. Measure distinct suitable stops, fulfilled requests and resolved, attempted and pending locations separately.
- Advisory speed objective for comparable three-day runs is about 35 seconds to first usable itinerary, excluding asynchronous map completion. Record elapsed time, calls and spend. Investigate slower results against quality gains without changing existing deadlines or acceptance criteria. No live benchmark until authorized. Keep the USD 30 project ceiling, promotional coverage, shared ledger and existing call limits.
- This plan stays within U01. Later 8091 work, formal Build and Test, publication and acceptance remain separate. The initial proposal preceded the approval below.

## 16 December 2026 · 8090 stabilization approval

Audit dec16-p1-p2-approved supersedes earlier pending labels. 8090 is the primary MVP foundation. Locally implement P1 with shared identity, request coverage and one coordinated review and rescheduling pass. Verify before P2 consent batches, pricing evidence, fit, timing and display. About 35 seconds is an objective only. Preserve existing financial enforcement, privacy, mandatory constraints and deployment defaults. No live testing, Git publication or subsequent stage authorized.

- [x] P1 local implementation and offline checks. See audit Local P1 verification. Live outcomes remain unknown.


## 16 December 2026 · 8090 local stabilization verification

- [x] P1 steps 1–3 implemented and checked before P2. Identity, request coverage and existing review with bounded repair. FR-02–10, 13, 15, 22, 28.
- [x] P2 steps 4–7 implemented and checked offline. Consent queue, offer scope, recommendations, durations and display. FR-06–11, 17, 23, 28, 29 and NFR-02, 06.
- [ ] User-led verification pending authorization. Measure comparable generation time, costs, actual venue and meal diversity, requested experience coverage, map precision and pricing. Exercise changes, save and reopen. Check mobile and keyboard interaction. No formal acceptance.

See [verification evidence](../U01/code/implementation-verification.md).

## 16 December 2026 · Follow-up to unsuccessful 8090 verification

The prior live hold was lifted for one user-led verification only. Audit dec16-8090-p1-p2-live and dec16-8090-post-stabilization-rome record that attempt. Seven stops included five meals and two activities, with two map matches. The class was covered but one day had only meals. This supersedes the pending test status without changing the historical evidence.

Audit dec16-8090-four authorizes the following coordinated-path corrections in U01 Code Generation.

- [x] C1. Use confirmed interests for discovery and reserve existing searches for activity gaps (FR-02–08).
- [x] C2. Schedule GPT nominations only. Preserve scoped evidence, constraint checks and deliberate substitutions (FR-06–10, 13).
- [x] C3. Check location conflicts and bind public sites and meeting points before map lookup, preserving consent (FR-23, 29).
- [x] C4. Review daily coverage, preferences and variety. Let GPT direct bounded supplemental searches and recheck feasibility. Test the failure and independent examples offline (FR-07–10, 13, 15, 28).

Keep current financial controls and all later gates. No live retest, commits or publication authorized.

Local implementation and offline verification complete under dec16-8090-four and dec16-8090-four-general. See [offline evidence](../U01/code/implementation-verification.md). All destinations use the same coordinated path. New trips retain their shortlist for edits. No change to formal gates.

## 16 December 2026 · 8090 simplification after Prague

Audit dec16-8090-limits authorizes the presented recommendations. Reuse the coordinator, existing providers and financial policies. Preserve historical Qwen, agent and evaluation results.

- [x] S1. Balance discovery, meals, timing, personalization and review across trips within FR-03, 07, 08 and 28.
- [x] S2. Resolve public addresses and meeting points after consent with bounded attempts, provenance and honest precision (FR-23, 29).
- [x] S3. Display provisional admission estimates separately from confirmed costs and protect hard limits (FR-09–11).
- [x] S4. Improve questions and alternatives in existing chat and retain version and owner safeguards (FR-13, 15).
- [x] S5. Verify offline, record limits, checkpoint and check publication authorization. No formal stage change.

Completed locally on 16 December 2026. See the S1–S5 verification record. Publication permission applies to the reviewed public development branch only. No live run, merge or formal gate transition.

## 16 December 2026 · Interactive research availability

Under dec16-8090-s5-renew, replace the historical interactive lifetime search allocation with verified free Basic capacity at launch. Keep FR-03 and FR-04, shared accounting, strict authentication and the project ceiling. Check recovery from optional interruptions using current-trip evidence and test exhaustion, renewal and financial isolation offline. Preserve the original evaluation protocol.

16 December 2026 · Interactive research renewal verified locally. 467 offline tests passed with one test-client deprecation warning. Tested renewal through 100 attempts, stale snapshot rejection, exhausted and zero balances, 401/429/503 handling, strict initial failure and recovery at final review with a visible notice. Frontend syntax checked. No new live verification, publication or stage change.

## 16 December 2026 · Intake hold follow-up

Under dec16-8090-hold-approved, reuse snapshot recovery and shared transport diagnostics. Verify stage reporting, redaction and retained holds offline. Check the operator's ledger and listener before user-led testing. No broader planner or policy change.

### 16 December 2026 · Flexible research and user-led conversation

1. Reuse the existing counter, selection batches and one review to prioritize requested experiences, meal gaps, price evidence and public addresses. Avoid repeating queries. Verify total and interruption handling offline.
2. Check the corrected launcher, ledger, authenticated configuration and visible chat before the traveler enters a request. No automatic submissions or further evaluation.

### 16 December 2026 · Follow-up approved under dec16-8090-quality

- [x] P1. Display consistent stop numbers, resolve multi-stop requests in context, reuse research for replacements, check identity, meal coverage and final repairs. Verify proposals, protection and generation offline.
- [x] P2. Offer optional lookup consent before generation, reconcile supported prices and expose incomplete coverage. Verify offline and stop before live testing.

Checked for implementation and offline verification only. See [verification results and limitations](../U01/code/implementation-verification.md). Live evaluation, generated-code acceptance and Build and Test remain open.
