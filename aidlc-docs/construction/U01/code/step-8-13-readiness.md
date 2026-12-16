# Step 8.13 · Offline implementation evidence

**December 15, 2026 · U01 Code Generation.** The team approved Question 1 in the [evaluation protocol](../../plans/U01-step-8-13.md). The implementation exercises the revised planner and the previous GPT integration with synthetic provider traffic. Live evaluation remains blocked. The ordinary application still uses Qwen.

## What changed

| Checkpoint | Where to review | Evidence |
|---|---|---|
| R1 · Spending controls | application/evaluation_budget.py, adapters/evaluation.py, tests/unit/test_evaluation_budget.py | The test ledger binds a session to one city, arm and condition. Every attempt reserves against a digest, a counted input and an output allowance, or one search credit. Expiry, duplicate IDs, mismatched receipts, concurrent holds and tampering fail closed. A missing receipt keeps the hold. A conflicting second settlement freezes further admission. |
| R2 · Research and planning | contracts.py, application/discovery.py, application/inference.py, application/planning.py, tests/integration/test_discovery.py | The response can request searches, read additional spans, propose unseen names with supporting passages and reason, compare options, request costs and geography, validate and revise. Python issues IDs only after checking referenced evidence and rejects conflicting fields. An unseen name beyond the initial excerpt survived. An adjacent listing's price and a conflicting branch did not. |
| R3 · Integration | main.py, coordinator.py, application/advisor.py, application/working.py, web/routes.py, tests/api/test_readiness.py | A scripted interview, itinerary, pre-save Spanish rescheduling request, save, reopen and geographic response worked through the existing API. Both fixed evidence and simulated fresh retrieval reached the same traveler-facing data contracts. A separate test exercises the previous planner against a fixed packet. |

Paths in the table are relative to src/travel_planner for application files and the repository root for tests. The harness requires TRAVEL_PROFILE=evaluation, TRAVEL_OFFLINE_AGENT=1, local provider settings, an explicitly injected mock transport, a synthetic budget and a disposable trip database. Supplying a preselected venue catalog to the new trial is rejected. Existing seeded tests remain separate. Returning to create_demo requires no data migration.

## Observations and limits

- A fictional two-person trip retained NOK 2,350 per person and USD 470 for the party at a synthetic 10 NOK/USD. A separate ARS 1.234,50 example retained ARS 2,469 for two when conversion was unavailable. The missing conversion stayed outside the USD subtotal. Starting amounts, price ranges, free entry and restricted tickets have separate cases. Seasonal and eligibility-specific offers remain visible without assuming a valid discount.
- A synthetic street match reached the map response after an edit and reopening. The tests inspect API fields. They do not establish actual map rendering, geocoder accuracy, browser usability, microphone behavior, signed-in accounts or external service availability.
- The trial accepts 24,000 counted input tokens per request and 128 KiB serialized requests. It retains up to 1,600 characters initially and supports 4,000-character sections by offset. The agent has up to 16 planning responses, 8 dialogue responses, 32 tools, 3 repairs and a 180-second generation deadline. The session also enforces 240,000 input and 24,000 output tokens cumulatively. No automatic retry is enabled.
- All 24 accounting slots and 100 simulated Basic Search permits were exercised in a ledger test. These records are synthetic. No real provider calls, balances, reservations or pilot counters changed. The proposed USD 4.80 limit stays inside evaluation. USD 0.30 per agent session and USD 0.10 per legacy session are ceilings. The prior USD 1.332 forecast remains unmeasured.
- Source verification depends on exact passages and parseable amounts. Name overlap cannot prove that two businesses are identical. The generated fit explanation still needs human review. The time window, transfer buffer, daily capacity and hard-budget protections remain. A missing rate, unsupported price form or unresolved identity must remain visible. No quality advantage has been demonstrated.

## Verification record

Run with Python 3.12 in an isolated checkout using the existing dependencies.

```sh
python3.12 -m pytest -q --hypothesis-seed=5940 --cov=travel_planner
```

| Checkout | Passed | Application statement coverage | Suite duration |
|---|---:|---:|---:|
| Working | 346 | 85% | 21.67 s |
| Public branch | 346 | 85% | 20.52 s |

The suite added 21 cases to the 325-test checkpoint. Both runs emitted one Starlette TestClient deprecation warning. Evaluation accounting reached 100% statement coverage, discovery 89% and the evaluation adapter 87%. Coverage measures executed statements. The comparison still needs independent traveler scoring.

Partial property checks passed for PBT-02 nomination serialization, PBT-03 localized amounts and ownership invariants, PBT-07 multilingual and malformed inputs, PBT-08 shrinking and seed replay and PBT-09 Hypothesis with pytest. PBT-01, 04, 05, 06 and 10 are advisory. Security and Resiliency extensions remain disabled under C5 and Q17. The offline tests still enforce network isolation.

## Remaining gate

Before a separate live decision, verify current promotional balances, expiry, project-wide prior spending, outstanding holds, authenticated free search allowance, reviewed case inputs and source packet hashes. The mock adapter has no production credential path. A separately reviewed operator connection must bind real token counts, timestamps, provider receipts and cancellation to the approved ledger before any dispatch. Do not replace the offline guard or reuse the former pilot approval. Preserve the rollback path, original provider and PR #1. The [live question](../../plans/U01-step-8-13.md#question-2--future-live-gate-withheld-until-ready) remains deferred.
