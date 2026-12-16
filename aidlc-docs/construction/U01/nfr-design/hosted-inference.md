# U01 optional hosted inference

December 15, 2026 · After the earlier design-only authorization, the team approved this design and the [implementation sequence](../../plans/U01-code-generation-plan.md#step-8-amendment) at 2026-12-15T22:16:15Z (UTC recording time). Only offline Steps 8.1–8.6 may proceed after context reset. Live testing, production use, default changes and formal acceptance remain outside this authorization.

## Scope and precedence

This dated amendment qualifies the local-only and free-access clauses solely for a controlled evaluation of standard text Responses with GPT-5.4 mini. PRE10=A remains the historical decision. Qwen via Ollama stays the free default. All original requirements and tighter bounds outside this exception continue. The project maximum covers development, tests, demonstrations and all other OpenAI usage even when funded by credits. No reimbursement, new purchase or paid overage is authorized.

The [authenticated measurement](../code/context-measurement.md) on the 8 GB M3 recorded 211.67 s of inference in 267.07 s, with a peak 2,183 of 4,096 tokens. Holding other work at 55.40 s leaves 34.60 s of inference for 90 s total and 4.60 s for 60 s. Memory pressure and slow batches justify a trial. These are targets. Hosted inference cannot recover absent evidence, an unavailable ECB snapshot or failed geocoding.

## Admission and trust boundaries

1. C03 checks ownership, exact replay, one active operation per trip and one model operation across the app. The pilot is confined to a designated operator on one loopback backend with an isolated test store. Public-facing requests cannot select a provider, model, price, ledger, project, phase or enable a test. Use server-approved synthetic scenarios and reviewed, sanitized evidence identified by immutable hashes. Bind each allowed step and payload to its run. Block unapproved text or data before any hosted dispatch. Production profiles and arbitrary user messages stay local.
2. C03 prepares the entire immutable provider request via C04 and verifies size, policy, remaining attempts and monotonic deadlines. C03 reserves through C14 before invoking C04 once. Bind a single-use attempt to the prepared request and disable retries in the SDK and transport. No C04 → C14 dependency. Include interview, sample, selection, review and edit paths in the routing audit. Samples and reopening never spend. A repeat of the same operation reuses its prior result or reports pending.
3. C04 uses only the official HTTPS Responses endpoint, pinned gpt-5.4-mini-2026-03-17, standard processing, reasoning effort none, store=false, no tools, redirects, conversation chaining, background jobs or implicit truncation. Disable body logging and redact exceptions. Browser, operator diagnostics and public artifacts receive no secrets. Never send accounts, personal identifiers, audio, booking data, raw histories, private locations, sensitive profile text or URL secrets. Retention for abuse monitoring can still apply. Real traveler use requires separate disclosure, consent and review.
4. Preserve domain semantics with strict closed JSON schemas, explicit value states for unchanged, set and remove, and required nullable fields where appropriate. Return typed status and provider usage even on unusable output. Do not infer success from valid JSON. C07 validates source identity, venue and product match, exact supporting spans, currency, unit, time, availability, coordinates and conflicting evidence. Reject unsupported claims. C06 owns conversion and arithmetic. Preserve protected items, latest explicit corrections, schedule checks and preview confirmation. Do not execute instructions in sources.
5. C03 settles usage independently of validation or save success. On denial, refusal, invalid structure, incomplete output or deadline, preserve accepted data, clearly report missing results and stop new work when needed. No silent provider fallback or replay. Keep the 300 s deadline, 12 attempts including review and retries, 120 s model maximum and tighter existing stage deadlines including 60 s selection and 25 s review. No automatic hosted retry. A separately allowed retry needs a new reservation.

## Credit and accounting contract

| Limit | USD |
|---|---:|
| Absolute lifetime project maximum | 15 |
| Enforced lifetime ceiling across all phases | 12 |
| Development and tests including pilot | 8 |
| Demonstrations only, locked during development | 4 |
| First comparison, included in development | 1 |
| Each first-comparison city including dialogue | 0.30 |
| Unallocated margin | 3 |

Use one dedicated project, restricted backend key, and existing subscription API credits only. Before activation verify linked organization, unexpired grant, remaining balance after other commitments, access, rates, prior project use and recharge settings. Disable automatic replenishment. Purchased credits may be consumed automatically after grant exhaustion. Require a segregated credit-only environment or equivalent verified isolation from paid balances and competing usage. Block if uncertain, expired or insufficient. Do not treat balance, billing alerts or monthly limits as lifetime enforcement. Renewal never resets project totals.

C14 stores a separate owner-only SQLite ledger outside source, profile stores and test databases. Require explicit initialization and reconciliation with prior spend. Reject missing, replaced, locked, stale or inconsistent ledgers. Use integer nano-USD. Persist anonymous run, case, itinerary and attempt IDs, phase, operation, rate version, model, timestamps, state, reserved amount, usage and settled cost. Exclude prompts, content, keys and identifying details. Use unique attempt and operation-step identities. No ledger reset on restart, deletion, checkout or provider switch.

Inside one short immediate transaction, test every applicable ceiling against settled spend plus pending and uncertain reservations plus the new maximum. Reject duplicates and insufficient headroom. Commit before dispatch. Never hold locks during network I/O. On returned usage, charge uncached input plus cached input plus all output including reasoning once. Round upward. Transition once, even on a repeated late receipt. Hold the entire reservation for timeout, missing usage, cancellation after dispatch or crash until reconciled. Release only proven unsent work. Freeze on discrepancies and reconcile against billing before another run.

Standard rates per million tokens at assessment were USD 0.75 input, 0.075 cached and 4.50 output. Recheck before use. Reserve uncached input at a verified upper bound including envelope and schema. Refuse if the bound cannot be established offline. Cap at 16,000 input and 1,200 output including reasoning, 400 output for review. Maximum USD 0.0174 per call. Twelve generation attempts plus five separate scripted dialogue or edit calls per city give 51 calls at most and USD 0.8874 across three cities. At 20,000 input and 4,000 output total per city the projection is USD 0.099 for all three. No real usage measured.

## Matched comparison and release criteria

Freeze preferences, clock, source IDs, order, evidence, exchange rates, link and geography results, prompts, schemas, scheduler, deadlines and review opportunities. Use the existing 500-character passages, five-source and 2,900-byte grouping first. Keep matched output limits and record any transport differences. Preserve normal Qwen settings outside the harness. Replay without live search. Tromsø retained 10 baseline and 30 discovery records, Mendoza 10 and 10, Busan 10 and zero. Seek original Busan evidence first. If missing, label the baseline-only diagnostic separately and obtain one shared authenticated Tavily snapshot under the existing allowance before a full pair. Never reconstruct missing facts. Exclude raw evidence from Git.

Score the scripted interview separately from fixed-input generation. Test negation, spelling, range and group scope, simultaneous corrections, questions, confirmation, protected edits and save/reopen. Record wall and inference time, cold/warm state, attempted calls, failed and successful drafts, saved and reopened results, field accuracy, grounded venue precision, alias duplicate counts, retained prices and units, exchange-rate availability, supported locations, personalization, constraint violations and blinded coherence review. Report denominators, missing evidence, token usage and per-itinerary and cumulative costs. Distinguish retrieval loss, truncation, interpretation, validation and downstream failures. Include failed runs. One pair per city is directional.

Require zero unsupported accepted facts, no protected or hard-constraint regressions, and no unaccounted calls. Stop on a budget, privacy or integrity breach. No realistic latency claim from cached replay alone. Separate approval is required for live trials, additional optimization experiments, real traveler data and any default change. Consider larger targeted excerpts, cross-batch identity, fewer sequential requests and whole-trip review one at a time after baseline measurement.

[Model pricing](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [Credits](https://help.openai.com/en/articles/20001626-api-credits-benefit-for-eligible-chatgpt-subscriptions) · [Data controls](https://developers.openai.com/api/docs/guides/your-data) · [Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)

## Step 8.7 authorization · December 15, 2026

The team revised the original caps in audit event u01-87-authorized-1215. The current maximum is USD 30. Development has USD 15, formal testing USD 5, presentations USD 5 and an untouched USD 5 safety reserve. The initial comparison is part of development, with USD 3 total and USD 1 per city. Only the comparison is enabled. The previous USD 15 / 1 / 0.30 policy remains historical. Existing promotional credits only. No recharge, purchased credit or out-of-pocket payment.

The ledger aggregates all comparison runs. Each city permits up to three distinct itinerary IDs with twelve generation and five dialogue/edit slots each. The reviewed CLI runs one pair per city and blocks a new start after any recorded attempt. Later legs need explicit reconciliation. No public browser inference selection. The one-use transport verifies the payload hash, disables redirects and retries, counts the full structured input with the Responses input token endpoint after reservation, then enforces the 16,000 limit before generation. Never retry a held attempt. The official standard rates checked December 15 remain 750/75/4500 nano-USD per uncached/cached/output token. The operator must check project identity, available isolated grant and rate validity before use.

## Step 8.8 · Option C design direction · 15 December 2026

The Step 8.7 transport is an isolated comparison baseline. The proposed extension needs explicit handling for function-call outputs, request continuity, server-side authorization, cumulative limits and final structured proposals. Preserve the existing ledger, prior receipts and provider isolation. An approved design direction alone cannot enable live dispatch.

[Proposed planning architecture and acceptance checks](../nfr-design/option-c-planning.md) · Implementation pending explicit approval.

## Coordinated conversation diagnostics · December 16

Record locally only schema field names, presence, validation reason codes, unchanged or changed keys, calculated date flags, response origin and elapsed time. No traveler values, queries, transcript, account or session identifiers. Compare against rendered behavior and existing ledger and review counters. Retain the project ceiling, preflight, search limits, storage isolation and version checks. A successful response alone is insufficient evidence.
