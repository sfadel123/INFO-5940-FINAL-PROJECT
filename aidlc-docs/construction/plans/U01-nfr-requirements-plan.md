# U01 NFR Requirements Plan

**Status:** NFR Requirements and tech-stack decisions approved at 2026-12-10T20:28:38Z (UTC recording time).

## Scope and inputs

Use the [approved Functional Design](../U01/functional-design/business-logic-model.md), [business rules](../U01/functional-design/business-rules.md), [entities](../U01/functional-design/domain-entities.md), [frontend design](../U01/functional-design/frontend-components.md), [December requirements](../../inception/requirements/requirements.md), [execution plan](../../inception/plans/execution-plan.md) and [technical environment](../../../tech-env.md). Retain one local application and fourteen modules, approved provider routes, owner/trip isolation, the deterministic coverage target, and the existing operation/model/search ceilings. Product safeguards remain in scope; Security and Resiliency Baselines remain disabled. Partial PBT applies only to pure functions and serialization.

This stage specifies quality targets and selects any remaining required stack choices. Follow with NFR Design for session/auth protection, provider budgets, storage/replay/deletion mechanisms and DEF-15 feasibility reconciliation. Schedule controlled Qwen setup and smoke checks early enough to establish structured output, latency and memory evidence before model-dependent code. The planned primary is qwen3:4b on the reference M3 MacBook Air with 8 GB RAM; the qwen3:8b fallback stays conditional on an identified higher-memory machine and actual evidence. A local lookup at intake found no Ollama CLI on PATH and no application at the standard /Applications/Ollama.app path. This does not establish availability on any other laptop or at another installation path.

## Checklist

- [x] NR-P1 — Record the Functional Design design approval and load the current approved inputs.
- [x] NR-P2 — Identify quality criteria and decisions, publish this plan and blank question snapshot, update state and append to audit.
- [x] NR-P3 — Collect team answers and resolve contradictions before preparing artifacts.
- [x] NR-G1 — Define measurable local capacity/performance, recovery, authorization/privacy, test and accessibility acceptance for NFR-01–06. Use proposed FD workload limits as benchmark inputs and flag any conflicts for upstream review.
- [x] NR-G2 — Prepare the stack decisions. Retain approved routes and stack. Review new dependencies for purpose, compatibility, licensing, maintenance and actual access/cost where applicable. Cover PBT-09 and verified version pinning at the appropriate stage.
- [x] NR-G3 — Specify evidence collection for early Qwen setup and qualification, each teammate's setup/run and the fresh-laptop walkthrough. Distinguish mandatory validation from desired experience and ceilings from measured performance.
- [x] NR-G4 — Validate, reconcile requirements/stories and publish `nfr-requirements.md` and `tech-stack-decisions.md` under `aidlc-docs/construction/U01/nfr-requirements/`. Record any proposed upstream impacts and extension applicability.
- [x] NR-G5 — Obtain explicit team approval of the generated artifacts before NFR Design.

## Team questions

Reply in chat with the question ID, option letter and short reason, such as `NR01: A — [your reason]`. The answer lines in the preview are plain text. The agent will preserve and transcribe your exact replies. Questions concern open acceptance criteria and do not renegotiate approved scope or silently revise operation bounds.

### NR01 — Early model qualification workload (NFR-01/06, DEF-06/15)

Which workload should block reliance on the planned model during early qualification? Both choices still require controlled whole-product verification later.

A) Run a small synthetic set covering multi-fact intake, typed query proposals, sourced itinerary drafting and rejection/recovery from malformed output. Benchmark the heaviest approved workload after the first integrated build.

B) Run that small set plus a synthetic ten-day, multiple-variant workload during early qualification. Record model-only results separately from the later integrated run.

C) Other. Specify the early model qualification workload.

~~~~text
[Answer]: NR01: B- we want earlier evidence to see whether or not it can handle a large workload
~~~~

### NR02 — Progress feedback targets (NFR-03/06)

What should the team verify for a bounded operation that takes more than a few seconds, keeping the current hard deadlines and open-request design?

A) Verify that initial acknowledgement appears within one second in a controlled local browser test and that status updates appear at meaningful phase transitions.

B) Verify the same initial acknowledgement and phase updates, plus a visible still-working status at least every fifteen seconds during a long phase.

C) Other. Specify the user-facing progress target.

~~~~text
[Answer]: NR02: A- we want an initial aknowledgement
~~~~

### NR03 — Competing planning requests (NFR-06, DEF-04/15)

When the same authenticated trip already has one generation or revision preview running, what should a second distinct request do? Both choices require replay handling and forbid concurrent accepted writes.

A) Return a conflict immediately with the running status and a retry action after completion.

B) Hold at most one waiting request within its own deadline and revalidate its expected version and eligibility before it starts. Reject further requests with a clear explanation.

C) Other. Specify the bounded admission behavior.

~~~~text
[Answer]: NR03: A- we want the traveler to be able to see the current plan
~~~~

### NR04 — Recovery from interruption (NFR-02/06, DEF-04/08)

After an interruption, accepted data and consumed attempts remain durable and temporary previews expire. How should the product surface recoverable work?

A) Show the recovered accepted version, an interrupted status and an explicit retry from saved confirmed preferences and eligible evidence.

B) Also offer an explicit review of the last durably recorded operation type and recovery status before retry, using safe metadata only and asking the traveler to re-enter any transient change details.

C) Other. Describe the recovery experience within the approved retention boundary.

~~~~text
[Answer]: NR04: B- we want the user to know what was interrupted
~~~~

### NR05 — Responsive and voice verification (NFR-04, DEF-09)

Both options retain desktop Chrome and Safari checks, responsive layouts, keyboard access, and reporting of actual voice/fallback results. Which additional responsive evidence should the team require?

A) Verify narrow viewport and zoom behavior through desktop tools on both required browsers, with voice checked on the supported desktop combinations available to the team.

B) Do the desktop checks and add a narrow-screen browser/device when available under the existing local-only boundary. Treat any required network exposure as a separate scope decision.

C) Other. Specify the additional evidence and available environments.

~~~~text
[Answer]: NR05: A- we want the voice to be checked on the supported desktop and be behavior to work on both mobile and desktop
~~~~

### NR06 — Property-based test framework (NFR-05, DEF-05)

A) Select Hypothesis for the Python/pytest partial-PBT scope, subject to dependency verification and tested version pinning. Keep example-based scenarios, domain generators, reproducible seeds and shrinking in the code/test plan.

B) Other. Name a pytest-compatible approach and explain how it meets the enabled generator, shrinking, replay and CI criteria.

~~~~text
[Answer]: NR06: A- this options works best for our MVP
~~~~

## Intake extension disposition

Security and Resiliency Baselines are skipped as disabled. PBT-09 selection is recorded under NR06. PBT-02/03/07/08 implementation evidence is N/A at intake and remains required later. PBT-01/04/05/06/10 remain advisory. App safeguards, outcome reporting and existing limits continue to apply.

Review [NFR requirements](../U01/nfr-requirements/nfr-requirements.md) and [tech-stack decisions](../U01/nfr-requirements/tech-stack-decisions.md).

Next stage: [U01 NFR Design plan](U01-nfr-design-plan.md).
