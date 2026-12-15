# U01 Step 8 · Offline inference verification

December 15, 2026 · Steps 8.1–8.6 · [Approved plan](../../plans/U01-code-generation-plan.md#step-8-amendment) · [Limits and trial design](../nfr-design/hosted-inference.md)

**Decision. Keep Qwen as the default and hold Step 8.7.** No model service was contacted during verification. No search was refreshed, no credit was spent and no production store was used. The checkout used by port 8040 was clean at fbc0d4002f7cdb6598bedfdda98ca3c376ad4653 on frontend/trotters-mvp. The public checkout and its local tracking reference both pointed to a75fd1c10e38619fbb257bc249c316e1d2e9a71a. GitHub DNS resolution failed. No claim of fresh remote synchronization.

## What changed

- **8.1** Test isolation runs before collection, removes hosted settings and blocks non-loopback socket connections. SDK 2.54.0 was present and verified on Python 3.12.16. Configuration defaults to local. Web startup rejects hosted settings even if both switches and a key are present.
- **8.2** C14 uses a separate owner-only SQLite database, an external file receipt, an exclusive file lock and immediate transactions. The trip migration and database are unchanged. One pre-funded comparison is eligible. Prior spend counts against development. Other phases are locked. A hold blocks additional work. Duplicate run/city/step or attempt IDs fail. A returned usage receipt settles once independently of output validity. Contradictions freeze admission. Missing usage, cancellation and crashes preserve exposure. A known unsent attempt can release its hold. Owner deletion of a trip has no path to the ledger.
- **8.3** C04 serializes a closed text schema before hashing. Optional outputs distinguish unchanged, explicit additions and explicit retractions. The SDK uses the pinned gpt-5.4-mini-2026-03-17 Responses request with standard service, no storage, tools, background execution, truncation, redirects or retries. Only an in-memory transport with a dummy credential is accepted. No environment switch can enable network dispatch. Rejected, incomplete or malformed results preserve usable usage. Unknown billing remains held.
- **8.4** C03 checks the prepared digest against the operator replay step, serializes operations, reserves first and enforces monotonic deadlines. Interview, selection, day review and semantic edits share the entry point. No hosted retry or silent fallback. Samples stay local. Existing C06 arithmetic, C07 evidence validation, scheduling, confirmation and saved-version handling remain in use. No changes to HTML, JavaScript, CSS, HTTP routes, authenticated Tavily, deployment or CI secrets.
- **8.5** The harness uses a temporary trip repository and ledger. Both SDK transports supply synthetic empty decisions, matched strict schemas, 1,200 output tokens or 400 for review, frozen time, synthetic preferences and identical ordered evidence. It uses the existing batching, validation and scheduling code. The original local output limit stays unchanged outside replay. No link or geocoding refresh. Missing exchange rates remain missing.

## Evidence and limits

The private evaluation database was read once to extract baseline and discovery records only. Contact patterns, URL queries and fragments were stripped. Only hashes and synthetic criteria enter Git. The local snapshots are ignored and read-only. They require a separate privacy review before any transmission. No additional Busan discovery payload was found in the retained evaluation data.

| Case | Baseline / discovery | Calls per side | SDK receipts | Draft / save / reopen on both sides | Simulated USD |
|---|---:|---:|---:|---|---:|
| Tromsø | 10 / 30 | 13 | 13 | Yes | 0.00156 |
| Mendoza | 10 / 10 | 8 | 8 | Yes | 0.00096 |
| Busan | 10 / 0 | 0 | 0 | Baseline only | 0 |

Hashes matched across both complete pairs. All 21 fake Responses receipts settled, totaling 2,100 simulated input and 210 output tokens, USD 0.00252 simulated and zero outstanding. **Actual expenditure was USD 0.** Empty model responses exercise deterministic recovery. They establish neither model accuracy nor speed. Both completed fixtures matched three of four party-size assertions. Negation, group-range and protected-edit checks passed. Spelling, compound correction, question preservation and the exact confirmation phrase failed the diagnostic. Fixed-input generation runs independently of dialogue. Source-title matches and address counts are proxies. Grounded identity, price units, map support, hard constraints, instruction resistance and blinded coherence still require case-level review. No real latency, cold/warm comparison, grant balance or model access was measured.

## Offline verification

Run from the active checkout with the project dependencies installed. Set PYTHONPATH to include src and the repository root. The local verification used the ignored .runtime/preview-deps environment.

```sh
python3.12 -m pytest -q --hypothesis-seed=5940 --cov=travel_planner --cov-report=term-missing
python3.12 -m pytest -q tests/property --hypothesis-seed=5940 --hypothesis-show-statistics
python3.12 scripts/compare_inference.py
```

299 passed, one existing Starlette TestClient deprecation warning. Package statement coverage was 84%, with 100% for budget logic, 98% for the ledger, 94% for admission, 93% for Responses and 92% for schema conversion. Five property tests passed separately. The two same-named budget modules require tests/property/__init__.py for standard pytest collection. Examples include concurrent processes, replacement, expiry, late settlement, insufficient credit, all 51 maximum reservations, missing usage, HTTP 429, timeouts, refusal, invalid JSON structure, prompt mismatch and duplicate replay.

Local startup, hosted startup denial and rollback were checked in process. The home and session endpoints returned HTTP 200 on both local starts. A new loopback socket bind was denied by the sandbox. The existing preview was left running. The real ledger was never initialized. Credential files, the ledger and private evidence were confirmed ignored.

| Enforced property rule | Result |
|---|---|
| PBT-02 | Compliant. Explicit removal arrays round-trip through JSON. |
| PBT-03 | Compliant. Bounded integer costs and cached discounts preserve invariants. |
| PBT-07 | Compliant. Token boundaries, Unicode and empty lists are generated. |
| PBT-08 | Compliant. Seed 5940 and automatic shrinking enabled. No failing property to shrink. |
| PBT-09 | Compliant. Existing Hypothesis installation and pytest runner. |

Security and Resiliency extensions remain disabled. Other PBT rules are advisory under partial enforcement. No story, unit or stage is approved by this evidence.

## Conditions before Step 8.7

1. Obtain separate live authorization. Verify dedicated project and organization, model access, current standard rates, isolated existing credits, expiration, prior usage, competing commitments and disabled recharge. Confirm that exhausted credits cannot draw on paid balances. Stop on uncertainty.
2. Review the sanitized fixtures and exact per-run payload approvals. Obtain a single shared authenticated Busan discovery snapshot under the existing allowance before a full pair. Never fill missing evidence from model guesses.
3. Keep live transport locked until an independently verified input bound including server framing and schema fits 16,000 tokens. The current 14,000-byte offline guard alone cannot establish it. A separately reviewed transport change is necessary. Preapprove any differing review payloads and stop on drift. No arbitrary traveler input.
4. Initialize the dedicated external ledger once, reconcile prior spend and retain its receipt across rollbacks. The local receipt detects missing or changed files, but cannot protect against deletion or restoration of the entire ledger directory by its owner. Verify continuity against independent billing records. Never initialize a replacement to clear a hold. Reconcile uncertain attempts before resuming.
5. At the design rates, uncached input, cached input and output cost 750, 75 and 4,500 nano-USD per token. A maximum ordinary call reserves USD 0.0174 and review USD 0.0138. Seventeen full-size attempts per city reserve at most USD 0.2958. All 51 fit USD 0.8874. Enforce USD 0.30 per city, USD 1 pilot, USD 8 development, locked USD 4 demonstrations, USD 12 operating ceiling and USD 15 absolute project maximum. Stop on any breach or unexplained usage.
6. Restore local flags and restart without the key to roll back. Preserve all reservations. Additional optimization, production data, default changes, formal acceptance and Build and Test remain outside this checkpoint.
