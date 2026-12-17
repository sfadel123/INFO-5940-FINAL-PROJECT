# U01 · Step 8.14 evidence for team review

16 December 2026 · Public application affef8f · Private checkpoint 26e5fbd

**Recommendation.** Keep the coordinated 8090 application for the demo and retain the Qwen default and experimental 8091 path. Review the open criteria below before accepting the code. There is no proposed scope waiver or provider change.

## What the team can demonstrate

Open the existing 8090 workspace, choose My trips, reopen the saved London plan, select Map, compare Day 2 and All days. This demonstrates persistence and map rendering. Describe it as reopening a saved trip. A new live generation or successful live revision is a separate claim. Avoid showing personal details, account data, private logs or credentials. Reopening requires the original guest session.

## Measured evidence

| Evidence | Observed result | Interpretation |
|---|---|---|
| [Original seven](step-8-13-live.md) and [remaining controlled sessions](step-8-13-v2-live.md) | GPT-led 0/12 versus required 11/12. Earlier coordinated GPT 9/12. Five v2 browser conversations yielded no complete browser itinerary. | Different versions and in-process controls. These results are not current 8090 acceptance or a Qwen comparison. |
| [Earlier comparison](interactive-comparison.md) | Rome Qwen 12 entries in 212.11 s, coordinated GPT 15 in 27.12 s, GPT-led two with different trip conditions. | Individual observations. No general speed guarantee. |
| Current coordinated Rome observation | 90.27 s, 13 authenticated search attempts, 12 selection calls, six stops, one restaurant, three open meals. One requested class missing. Two packages visit the same attraction. | Missed the 35 s objective. No first binding operational limit reported. Quality and identity checks remain incomplete. |
| Module 60 London | Previous UI reported 0/13 entries. Regular 8090 rendered 11/12 distinct locations after grouping a duplicate. Day 2 displayed five pins. One restaurant remained unresolved. | Changed denominator. The saved itinerary still has 13 entries. Pin presence does not establish accuracy for every venue. |
| Expenditure | Historical evaluation estimate USD 0.704172 total, including USD 0.53295810 for the subsequent 17 plus supplemental case. | Historical study only. Current per-trip expenditure was not established. Preserve the USD 30 total ceiling, available promotional coverage, authenticated search quota, persistent reservations and no automatic retry of unknown charges. |
| Safety and recovery | Offline tests cover ownership, stale versions, protected drafts, settlement and invalid location evidence. A prior uncertain charge was conservatively accounted. | Keep the accepted trip on failed changes. No current claim of successful live assisted research, full session recovery or clean installation. |

## Reconciled plan

- Step 1 now checked against the tracked scaffold, private-path ignore checks and installed versions in [implementation verification](implementation-verification.md). This is a present-day verification. Historical checkpoints remain unchanged.
- Step 2 has [qualification evidence](environment-verification.md), including failures and a successful 23.95 s ten-day harness rerun. Verify qualification scope against the final provider configuration before closing it.
- Step 3 has deterministic coverage evidence. Review remaining property obligations and per-module results. Step 4 uses repositories/sqlite.py and evaluation/service.py. The originally named sessions.py and repositories/evaluation_file.py are absent. Verify expiry, revocation and cleanup equivalence before closure.
- Step 5 was previously checked. Steps 6–7 have provider, geographic, export and evaluation evidence. Live quality failures, final evaluation and outstanding device checks prevent blanket sign-off. Earlier calendar import evidence is historical.
- Step 8 has no tracked .github/workflows/ci.yml. The named tests/api/test_trip_actions.py is absent. Cross-check actual draft and trip tests before treating them as equivalent. Verify credential-free CI with seeded Hypothesis and coverage, supported Chrome and Safari layouts, keyboard, zoom, microphone fallback and task completion. Partial property rules PBT-02/03/07/08/09 remain applicable.
- Step 9 summaries are updated for review. Confirm team review of code, final acceptance evidence and remaining gaps. A fresh-machine walkthrough and actual Build and Test results remain future work. No historical gate commits or context resets have been invented.

## Acceptance evidence index

Use the [approved 8090 scope](../../../inception/requirements/requirements.md#8090-scope-decision--16-december-2026), [story amendments](../../../inception/user-stories/stories.md) and [original mapping](../../../inception/application-design/unit-of-work-story-map.md) together. The index covers the original 176 criterion IDs across 41 stories. Each range identifies evidence to examine. It is not a claim that individual criteria passed.

| Story criteria | FR | Review under tests/ | Status or next check |
|---|---|---|---|
| US-01.AC1–AC5 | 01–02, 14 | api/test_advisor.py, integration/test_8090_wire.py | Partial. Check party corrections and transitions across trips. |
| US-02.AC1–AC5 | 01–02, 14 | api/test_advisor.py, integration/test_8090_wire.py | Partial. Check party corrections and transitions across trips. |
| US-03.AC1–AC4 | 03–06, 09, 28 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Check alias collisions, evidence and dated offerings. |
| US-04.AC1–AC5 | 03–06, 09, 28 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Check alias collisions, evidence and dated offerings. |
| US-05.AC1–AC4 | 07–08, 22 | integration/test_coordinated_mvp.py | Observed duplicate, missing request and meal gaps. |
| US-06.AC1–AC6 | 07–08, 22 | integration/test_coordinated_mvp.py | Observed duplicate, missing request and meal gaps. |
| US-07.AC1–AC5 | 10–11 | unit/test_costs.py, unit/test_group_budget_properties.py | Partial. Reconcile applicable offers and exclusions with displayed totals. |
| US-08.AC1–AC3 | 12, 27 | integration/test_exports_evaluation.py, integration/test_planning.py | Verify ratings, locks and favorites. Extended analysis deferred. |
| US-09.AC1–AC5 | 13–14 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Offline revisions exercised. Verify live additions and changes before and after save. |
| US-10.AC1–AC3 | 13–14 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Offline revisions exercised. Verify live additions and changes before and after save. |
| US-11.AC1–AC4 | 13–14 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Offline revisions exercised. Verify live additions and changes before and after save. |
| US-12.AC1–AC5 | 15–16, 20 | integration/test_identity.py, unit/test_workspace_recovery.py | Saved reopening observed. Verify expiry, owner isolation and deletion. Post-demo cleanup remains pending. |
| US-13.AC1–AC5 | 15–16, 20 | integration/test_identity.py, unit/test_workspace_recovery.py | Saved reopening observed. Verify expiry, owner isolation and deletion. Post-demo cleanup remains pending. |
| US-14.AC1–AC4 | 17, 21 | api/test_browser_contracts.py, api/test_voice.py | Native browser, accessibility and voice evidence incomplete. |
| US-15.AC1–AC4 | 18–19 | integration/test_exports_evaluation.py | Ten-case team evaluation and real ratings outstanding. Keep failures in denominators. |
| US-16.AC1–AC6 | 18–19 | integration/test_exports_evaluation.py | Ten-case team evaluation and real ratings outstanding. Keep failures in denominators. |
| US-17.AC1–AC3 | 15–16, 20 | integration/test_identity.py, unit/test_workspace_recovery.py | Saved reopening observed. Verify expiry, owner isolation and deletion. Post-demo cleanup remains pending. |
| US-18.AC1–AC4 | 20 | integration/test_identity.py | Guest access sufficient. Signup prerequisites deferred. Enabled accounts still require safeguards. |
| US-19.AC1–AC4 | 20 | integration/test_identity.py | Guest access sufficient. Signup prerequisites deferred. Enabled accounts still require safeguards. |
| US-20.AC1–AC4 | 20 | integration/test_identity.py | Guest access sufficient. Signup prerequisites deferred. Enabled accounts still require safeguards. |
| US-21.AC1–AC5 | 17, 21 | api/test_browser_contracts.py, api/test_voice.py | Native browser, accessibility and voice evidence incomplete. |
| US-22.AC1–AC6 | 03–06, 09, 28 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Check alias collisions, evidence and dated offerings. |
| US-23.AC1–AC6 | 03–06, 09, 28 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Check alias collisions, evidence and dated offerings. |
| US-24.AC1–AC4 | 22 | integration/test_preview_workflow.py | Verify supplied and requested lodging and one selected anchor. |
| US-25.AC1–AC4 | 07–08, 22 | integration/test_coordinated_mvp.py | Observed duplicate, missing request and meal gaps. |
| US-26.AC1–AC4 | 23 | integration/test_geography.py | Partial live map coverage. Verify disclosure, cancellation, retries and incorrect-match prevention. |
| US-27.AC1–AC4 | 24, 29 | integration/test_geography.py | Deferred. Legacy behavior is not an acceptance pass. |
| US-28.AC1–AC5 | 24, 29 | integration/test_geography.py | Deferred. Legacy behavior is not an acceptance pass. |
| US-29.AC1–AC4 | 24, 29 | integration/test_geography.py | Deferred. Legacy behavior is not an acceptance pass. |
| US-30.AC1–AC4 | 12, 27 | integration/test_exports_evaluation.py, integration/test_planning.py | Verify ratings, locks and favorites. Extended analysis deferred. |
| US-31.AC1–AC3 | 25–26 | integration/test_exports_evaluation.py | Verify protected bookings, simple splits, read-only sharing and current calendar imports. |
| US-32.AC1–AC4 | 25–26 | integration/test_exports_evaluation.py | Verify protected bookings, simple splits, read-only sharing and current calendar imports. |
| US-33.AC1–AC3 | 25–26 | integration/test_exports_evaluation.py | Verify protected bookings, simple splits, read-only sharing and current calendar imports. |
| US-34.AC1–AC4 | 25–26 | integration/test_exports_evaluation.py | Verify protected bookings, simple splits, read-only sharing and current calendar imports. |
| US-35.AC1–AC4 | 01–02, 14 | api/test_advisor.py, integration/test_8090_wire.py | Partial. Check party corrections and transitions across trips. |
| US-36.AC1–AC3 | 12, 27 | integration/test_exports_evaluation.py, integration/test_planning.py | Verify ratings, locks and favorites. Extended analysis deferred. |
| US-37.AC1–AC4 | 12, 27 | integration/test_exports_evaluation.py, integration/test_planning.py | Verify ratings, locks and favorites. Extended analysis deferred. |
| US-38.AC1–AC4 | 27 | integration/test_exports_evaluation.py | Verify history reuse with confirmation. Recaps deferred. |
| US-39.AC1–AC3 | 27 | integration/test_exports_evaluation.py | Verify history reuse with confirmation. Recaps deferred. |
| US-40.AC1–AC4 | 15–16, 20 | integration/test_identity.py, unit/test_workspace_recovery.py | Saved reopening observed. Verify expiry, owner isolation and deletion. Post-demo cleanup remains pending. |
| US-41.AC1–AC6 | 10–11 | unit/test_costs.py, unit/test_group_budget_properties.py | Partial. Reconcile applicable offers and exclusions with displayed totals. |


## Option A update · 16 December 2026

[Team decision](../../plans/U01-review-decision.md) recorded. The earlier missing workflow and trip action test now exist locally. [Verification](implementation-verification.md) reports 516 passing offline tests and limited browser evidence. GitHub execution, teammate setup, real fixture outcomes and native browser checks remain open. Keep the Rome findings visible. Generated-code acceptance is pending.


## Step 9 review update · 16 December 2026

The [criterion review](criterion-review.md) supersedes grouped mappings for individual review. The earlier missing CI and trip-action files are present and the [runs passed](implementation-verification.md). Keep Steps 2–4 and 6–9 open. Earlier Qwen qualification is provider-specific. Guest expiry, complete property coverage, live quality, real ratings and full device checks are unresolved. The earlier implementation/design ordering and missing historical gate evidence cannot be corrected retrospectively.

The course requires team code review and execution before approval. Record actual runs and a disposition for retained gaps before requesting acceptance. The fresh laptop README walkthrough is due before submission. Project checks include all teammates running the app, native browser evidence and the ten-case evaluation. The private Google Form cannot establish those outcomes without anonymized counts. Each student separately completes the course peer evaluation on Canvas.

After code approval, commit, push and reset context at the gate. Execute whole-product Build and Test, record failures and obtain results approval, then stop. Submit the public development branch link and one signed-out accessible video on Canvas. Present the product, planned versus delivered scope and AI-DLC critique for 5–7 minutes, then demonstrate the running product and explain the model's role for 5–7 minutes. Label saved or scripted demonstrations accurately. No cloud deployment, merge, CI action upgrade or provider redesign is required for this review.

## Team clarification · 16 December 2026

One member operated the app with the team present. The team reports reviewing the code. See the [approved scope](../../plans/U01-scope-review.md). The exact version and flows used in the shared run were unspecified.

## Formal review · 16 December 2026

The [U01 decision](../../plans/U01-code-approval.md) approved generated code. See the [formal results](../../build-and-test/build-and-test-summary.md) for measured outcomes, outstanding evidence and the separate pending decision. Earlier observations retain their original scope.
