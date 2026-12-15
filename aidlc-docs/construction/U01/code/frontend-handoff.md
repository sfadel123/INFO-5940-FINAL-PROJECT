# trotters · MVP frontend handoff

December 14, 2026 · U01 Code Generation Step 8 remains open

**Proceed with the existing browser implementation after receiving the Figma brief.** The [approved plan](../../plans/U01-code-generation-plan.md) covers templates, CSS, JavaScript, routes, browser tests and CI. No new stage approval is needed for presentation and usability inside those boundaries. A different framework or build system outside the approved file plan, new data flows, changed acceptance semantics, or removal of mandatory features requires an explicit revision before dependent implementation. No redesign, provider rollout or Qwen experiment was performed here.

## Control and recovery

- The running launcher resolves preview source to [REDACTED temporary path] HTTP GET / on 8040 returned 200 and the served JavaScript matched the pre-change source byte for byte. No new trip or external search was run. The previous live comparison is dated evidence, not a fresh benchmark.
- Serving main started at 69586d5, 17 commits ahead of its local origin/main reference. The desktop checkout reported 14b5103, with repeated read timeouts. Its full working tree could not be compared reliably. Leave all its files intact. Use the verified Git bundle and the frontend branch for this work. No push or replacement of the desktop checkout.
- Tag **trotters-pre-frontend-419ebf6** on main reconciles the four untracked historical Rome evidence files, the isolated pilot records and the append-only audit. Its src, tests and scripts are identical to 69586d5. Pilot executable and fixture remain on pilot/geoapify-5940 at 0c74766. [Geoapify findings](geoapify-pilot.md) are archived. Structured venue integration is a future enhancement. The [Qwen review](qwen-selection-review.md) stays deferred until frontend verification and separate approval.
- The previous control and pilot bundles verified. The complete pre-frontend bundle includes both histories and the tag. A separate clone passed git fsck and all 184 application tests. Python 3.12.16 used existing local dependencies, seed 5940. Measured coverage for preferences.py plus validation/ was 163/194 lines (84% rounded). Preferences alone was 72% and evidence.py 68%. This sample does not close the entire NFR coverage or property testing review.
- The frontend branch adds only a progress timing disclosure and a served-asset regression test to application and test code. All 185 tests passed with one Starlette TestClient deprecation warning. No backend or model changes. Existing 8040 holds assets in memory until the next planned restart. These checks do not establish rendered browser acceptance, a fresh installation or CI.

To restore from the project root into an unused directory, use the following commands. The bundle contains source history only. Keep the original runtime data and credentials separate. Never point test restores at a live database.

```sh
git clone --branch main .runtime/checkpoints/trotters-pre-frontend-419ebf6.bundle ../trotters-restored
cd ../trotters-restored
git rev-parse HEAD
git fsck --full
```

Expected HEAD is 419ebf6252ea3ab9b444f01c65b63f36e93d44f1. Use the project Python environment and run python -m pytest -q tests --hypothesis-seed=5940 --tb=short. A clean dependency installation and the saved-data recovery procedure still require separate verification. No user database, recordings or API keys were moved into Git.

## User-visible evidence contract

[Recorded Amsterdam control](structured-venue-decision.md) · 16 stops, three days. Retain these behaviors across chat, preview, revisions and saved views. Do not hardcode the sample numbers into the interface.

| Area | Observed limitation | Required presentation and retest |
|---|---|---|
| Geography | Five approximate points, with five new lookups permitted per action | Show mapped count, named unchecked or unresolved stops, permission and readable list when map fails. Avoid claims that all missing stops failed lookup. |
| Websites | Three checked venue pages including one third-party page | Retain link status, distinguish direct pages from research citations and provide a clear unavailable state. Page identity does not prove availability. |
| Hours | Zero date-verified stops | Separate published weekly hours from date-specific checks. Flag exceptions and unknowns. Known closures remain hard constraints. |
| Pricing | Eight supported prices. All six meals were estimates including one main course only | Preserve currencies and basis, per-person and group ranges, excluded count, hard limits and unknowns. Never describe the partial subtotal as a trip total. |
| Routing | Zero of 13 same-day legs had both endpoints or a route | Keep routed, approximate and unknown travel times separate. A map marker cannot establish route feasibility. |
| Latency | 218.85 s generation including 192.005 s selection. A further 17.09 s for geography and weather | Announce wait and progress through the status region. Preserve interruption, recovery and prior plan. Keep the approved bounds. No guaranteed completion time. |

## Approval and acceptance risks

These findings are against the [approved requirements](../../../inception/requirements/requirements.md). No course submission waiver is assumed. Full acceptance cannot be claimed today.

- **Implementation gaps.** The mounted sample routes expose local sessions and history, without the real enrollment, code verification, deletion and settings journey (FR-20). The browser supports editable voice input but lacks spoken assistant replies (FR-21). Nearby uses a one-time position request without automatic movement updates or a manual location fallback (FR-24). The booking checklist needs a user-facing control (FR-25). CI workflow is absent. Complete these items or obtain an explicit scope revision where permitted.
- **Unclosed evidence.** Verify booked lodging anchor and variants, strict diet and accessibility, protected reservations and visit locks, radius ranking, dated hours, per-category limits, conversion, mode and quota enforcement, profile reuse and deletion, feedback and privacy (FR-01–16, FR-20–29). Reconcile qualitative intake against FR-01/10 and the later conversational decisions. Verify save and export ownership, re-opened unsaved revisions, calendar import and read-only sharing. Do not infer passage from a control being visible.
- **Data restrictions.** FR-07/08/10/23 permit honest gaps under specified conditions. No approved universal 95% pin target or guaranteed route optimization. FR-19 separately targets 100% automatically loading final activity sources. Checked establishment pages are a different measure. Collect actual final links and retain all failures. The ten-case [evaluation sheet](team-evaluation-run-sheet.md) has no completed round. Activity approval, revision rate, mode-specific local discovery and source coverage remain unscored.
- **Before demo and closure.** Execute the controlled journey below, native desktop Chrome and Safari at normal and narrow widths including zoom, keyboard, focus, contrast and speech fallback. Finish CI, seeded PBT obligations, integrated large workload, ten approved cases on one build and privacy cleanup evidence. Record each teammate's run and a fresh README setup by a teammate. Review story evidence at Step 9 and obtain generated-code approval before formal Build and Test. These are later gates, not prerequisites for styling.

## First integrated frontend test

Use an isolated account and test data. Start with one multi-fact chat turn, correct a preference, use speech and typed fallback, confirm the inline summary once and observe streamed generation. Inspect evidence and budget before saving. Decline public lookup first, then allow it. Check map, out-of-window forecast and provider failure. Revise one stop and compare unchanged bookings, times, prices and pins. Explicitly save, reopen, revise without saving, discard, then save a second revision and check calendar and HTML against the accepted version. Repeat after an interruption. Log browser, build, duration and failures without credentials or personal content.
