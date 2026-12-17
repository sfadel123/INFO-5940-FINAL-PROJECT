# Trotters · Formal Build and Test

**16 December 2026, New York · U01 · Results approved · Construction closed**

The installed package and offline suites passed. Live performance, complete accessibility and team evaluation remain unverified. This is the final course stage. Operations is excluded.

## What was built

The team [approved U01](../plans/U01-code-approval.md) under [four scope amendments](../plans/U01-scope-review.md). The public approval commit [537c8d4](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/commit/537c8d4e3865fcf886e0839125e14cf1ffb2cd5b) contains the same application and tests as fa14ac1. The working snapshot was c3e697a. Separate Git archives kept the runtime database, credentials and planner processes out of the build. No application source changes or new paid provider requests.

| Check | Observed result |
|---|---|
| Environment | macOS 14.6 arm64, Python 3.12.16, pip 26.2.2, setuptools 79.0.1, wheel 0.48.0 |
| Dependency installation | Local online attempt failed to resolve FastAPI. A fresh virtual environment using cached packages passed pip check before and after wheel installation. The cache included reconstructed Babel and a corrected sortedcontainers wheel. This does not establish a fresh-laptop walkthrough. |
| Compilation and packaging | compileall passed for src and scripts. The public wheel built in 0.786 seconds excluding installation. All non-bytecode package files were present. |
| Artifact | cultural_travel_planner-0.1.0-py3-none-any.whl, 5,124,594 bytes. Rebuild with the [instructions](build-instructions.md). Build output stays outside Git. |
| Installed smoke | SQLite initialized. Home page, CSS, JavaScript, guest session and saved list returned 200. Invalid Host returned 400. Four installed-package checks passed. |
| Hosted verification | GitHub Actions [push](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49938476869) and [PR #1](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49938486475) passed for 537c8d4 on Ubuntu with Python 3.12. CI runs dependency checks and the seeded coverage suite. The wheel and timing results below are local. |

## Automated results

Each local suite ran from its own snapshot in UTC using seed 5940. Counts below come from JUnit reports. The public and working fixtures differ in three previously sanitized test files. Do not sum the two runs.

| Test directory | Public passed | Working passed | Failures, errors or skips |
|---|---:|---:|---:|
| Unit | 186 | 186 | 0 |
| API | 126 | 126 | 0 |
| Integration | 181 | 181 | 0 |
| Property | 29 | 29 | 0 |
| **Total** | **522** | **522** | **0** |
| Elapsed | 38.28 s | 38.90 s | |

**NFR-04 coverage passed.** Both suites covered 165 of 194 lines (85.05%, target 80%) in preferences and itinerary validation. The combined integration and API rerun passed 307 tests in 14.91 seconds. The standalone unit run covered 156 of 194 lines (80.41%). Full-suite module coverage was 72% for preferences, 68% for evidence, 100% for plan and 91% for schedule. This is a combined subset target, not application-wide coverage. See [unit and full-suite commands](unit-test-instructions.md) and [integration instructions](integration-test-instructions.md).

Each full run reported one Starlette TestClient warning about deprecated HTTPX support. Local pip disabled its unwritable cache and tar reported a locale warning. Archive extraction and package checks succeeded. The [previous CI failure](../U01/code/implementation-verification.md#utc-date-boundary--16-december-2026-new-york-time) was reproduced and corrected in the exchange-rate fixture before approval. No raw XML, host identifiers or private logs are published.

### Focused reruns

These overlap the 522 cases. They add evidence without increasing the total.

| Check | Outcome | What the result establishes |
|---|---|---|
| [Contracts](contract-test-instructions.md) | 23 passed | Browser controls, typed payloads, removal semantics and invalid inputs |
| [Security and privacy](security-test-instructions.md) | 27 passed | Owner and stale-write checks, export filtering, unsafe configuration handling. Five sensitive path patterns ignored. No vulnerability scan or real email delivery claim. |
| [Guest journey](e2e-test-instructions.md) | 2 passed | Mocked intake, planning, geography, draft, save and reopen with and without repair. No browser rendering or live provider claim. |
| [Performance and recovery](performance-test-instructions.md) | 7 passed | Reservation contention, simulated deadline, quota, interruption and disconnect handling |

## Performance and limitations

One warmed in-process client made 100 sequential reads of an empty saved-trip list in 0.096 seconds with zero failures. Median 0.947 ms, p95 1.096 ms, maximum 1.203 ms, approximately 1,041 reads/s. This measures a lightweight local endpoint only. The delayed preview check confirmed acknowledgement, phase and completion ordering. The one-second visible browser objective remains unmeasured. No large-scale load target was set for this single-laptop prototype.

The [earlier live Rome run](../U01/code/gate-review.md) took 90.27 seconds against an approximately 35-second objective. It repeated an attraction, missed a class and left meals open. A live edit also failed. London resolved 11 of 12 distinct locations, without verifying all pin accuracy. Guest expiry and revocation are deferred. Use only synthetic trips on a trusted laptop. Prices, live source quality and temporary data cleanup still require review. No new live model workload, external source audit or spending verification was performed.

## Remaining evidence and decision

- NFR-01 and NFR-03 retain the reference-device workload and measured browser acknowledgement gap. Earlier harness data does not establish current live performance.
- NFR-02 and NFR-06 have focused offline evidence. Full lifecycle, live recovery and post-demo cleanup remain open.
- After approval on 16 December, the team confirmed that a teammate followed the README on a fresh laptop and all six ran the application on their own laptops. The team supplied no device details, logs or individual test results. This supplements the earlier shared run and leaves the recorded installation results unchanged.
- NFR-04 still needs native Chrome and Safari layouts, zoom, contrast, keyboard tasks, voice and fallback. Earlier in-app start-page checks covered 1280 and 391 CSS pixels.
- NFR-05 uses partial property testing. PBT-08 complied at this stage through seeded pytest and CI with Hypothesis shrinking. PBT-02, 03, 07 and 09 have [generation evidence](../U01/code/implementation-verification.md) for the reviewed scope. Other PBT rules are advisory. Security and resiliency extensions were disabled. Project protections still apply.
- Keep the [176-criterion review](../U01/code/criterion-review.md) open where evidence is missing. No anonymous ten-case KPI totals were supplied. Do not count synthetic outputs as team ratings.

The team [approved the results and stopped](../plans/build-and-test-results.md) on 16 December 2026. Both the [push](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49939355403) and [PR checks](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49939366728) passed on the reviewed results commit 705ed7f. The approval preserves the limitations above. Operations was not started.
