# Step 8.13 v2 · Offline corrective review

December 15, 2026 · Construction U01 · Code Generation · Live execution paused

**Recommendation.** Review the corrected runner before releasing any more sessions. The fixes preserve the existing GPT-led architecture, authenticated Tavily, Python verification, Qwen default and guest interface. They require a comparison protocol amendment because the planning contract changed after seven observations. There is no new provider or architecture decision. Step 8.14, acceptance and PR merge remain gated.

## What failed

The [first report](step-8-13-live.md) and seven private session records remain the v1 baseline. The price and conversion examples there came from the previous orchestration. The GPT-led Tromsø attempt never delivered a verified plan.

| Observation | Cause | v2 behavior |
|---|---|---|
| Fresh agent read three passages and proposed source IDs | A single inspect tool accepted passage reads, venue nominations or candidate lookups. The visit schema accepted generic strings. Reading did not register a venue. | Separate read_source, register_venue and inspect_venue. A source_ reference can identify evidence only. Python issues a venue_ ID after checking the named listing, provenance and cited fields. |
| Matched agent used invented names, then combined four different places into one nomination | The nomination contract expected several sources for one establishment. The error did not explain the required split. | One establishment per registration, parallel registrations allowed. A dedicated section can be bound automatically with null evidence. A mixed nomination gets a specific split instruction. Ambiguous passages still require exact evidence. |
| Repeated invalid schedules consumed the correction allowance | The model saw a generic error and its own invalid IDs. | Require a tool call until a venue exists. Restrict visit, cost, inspection and geography schemas to the issued set. Independently reject unregistered IDs in Python and return invalid references, eligible IDs and the next action. These errors do not debit the three schedule repairs. Turn, tool, repetition, time, token and cost limits still apply. |
| Corrected fields coexisted with a high budget and lodging request | The intake model copied phrases into an additive context list. Old transcript and previous reply were also supplied. A second clause excluding lodging lookup masked a booking. | Send active facts, outstanding topic and latest reply. Store cited occasion, party description, routine and travel purpose by topic. Keep booking when the same reply declines search. Persist notes and use the current trip projection for generation and edit intent. |

Registration verifies attribution to retrieved evidence. It cannot guarantee that an establishment is open, independently validate a guide's accuracy or substitute for geographic checks. The current trip remains authoritative for research decisions. Free text can still be misclassified by a model. Live generalization remains unmeasured.

## Why 170,798 input tokens accumulated

Across the 15 matched planning responses, 131,200 of 170,798 input tokens were cached. The first call asked for context already present. Three queries on page zero of the single matched packet returned identical ten-source outputs, each 12,440 characters. The next turn read three passages. A schedule with invented IDs failed. One multi-establishment registration failed, followed by seven lookups of unregistered candidates interspersed with unsuccessful proposals. The entire conversation kept growing from 1,553 to 13,815 input tokens per call.

v2 keeps the active requirements, current draft, page history, source index, venue registry, location results, transfer checks and latest tool exchange. Duplicate sources within a batch are referenced once. The original evidence remains available at offsets through read_source. The model can still compare candidates and request full sections. No reduction to the approved evidence or inference ceilings was made.

| Offline check | Observed outcome |
|---|---|
| Decode the two captured fresh intake replies and apply the corrected merge | Five travelers, moderate budget, lodging booked. Culture, aurora and reindeer retained. No old lodging or spending phrases in context. |
| Force the captured matched outputs through the corrected contract | The four-place nomination is rejected with split instructions. All unverified proposals remain blocked. A replay of fixed bad answers cannot demonstrate model recovery. |
| Compare the same 14 request positions after omitting the redundant context call | 772,625 to 138,324 compact UTF-8 request bytes, 82.1% lower. The comparison includes schemas and input, translates old tool names and IDs and forces the old outputs even where the new schemas would prevent them. This is a serialization measurement only. |
| New offline scenario with overlapping queries and four invalid references | One copy of the evidence, then successful verification, validation and final review. The scripted reply sequence checks the recovery path only. |
| Fresh and matched mock transports through application routes | Corrected party, lodging and budget plus unchanged interests and anniversary survived review, preview, move, explicit save, reopening and resumed conversation. No live browser success inferred. |
| Isolated copy of the ledger with provider dispatch replaced by slot recording | Exactly 17 distinct unused slots. Original 72 settlements and all seven trace hashes unchanged. |

## Amendment for the next controlled run

Keep the seven v1 results, including every failure, in the original denominator. Tag all subsequent records and databases v2. The older orchestration remains the control. Report arm, version, condition, input drift and whether each session used the browser. Keep the overall original completion threshold visible. It is already impossible to achieve 11 of 12 agent completions in the original cohort because four agent attempts have failed. Do not reset the threshold or present a pooled result as a v2 pass.

| Cohort | Remaining slots | Valid inference |
|---|---:|---|
| Tromsø | 0 | Original failures and offline replay only. A new live v2 Tromsø attempt would need a separately approved additional slot. |
| Mendoza | 2 | Matched comparison using the complete hash-verified Step 8.7 packet. The two fresh failures stand. |
| Busan | 3 | Browser legacy fresh control and two matched runs if a baseline is available. The fresh agent result belongs to v1. |
| Three unseen cities | 12 | Both arms and both conditions per city. Only these cities have complete prospective v2 pairs. |
| Total | 17 | Eight revised agent sessions and nine controls. Report missing packets, intake differences and incomplete sessions explicitly. |

No extra session, rerun or change to the USD 30 ceiling is authorized. At the checkpoint, evaluation usage was USD 0.17121390 and total project usage USD 0.26091600. The 17 remaining session caps sum to USD 3.30. The USD 4.80 trial limit remains inside USD 5. Thirteen of 100 search permits were used. Original traces and ledger receipts remain local. The old launch command stops before network access. After review, continuation requires the versioned review flag, renewed isolated promotional coverage, authenticated free capacity, unchanged receipts and slot set, future travel dates, the original case hash and a current dated exchange snapshot. If those prerequisites expire, stop for reconciliation. No automatic replacement of dates or evidence.

## Verification boundary

Both working and public checkouts passed 359 tests at 85% coverage with one Starlette deprecation warning. The offline suite runs with external networking blocked and Hypothesis seed 5940. PBT-02 covers projection round trips. PBT-03 covers venue-only scheduling and current-fact invariants. PBT-07 uses generated text, party sizes and distinct IDs. PBT-08 and PBT-09 use Hypothesis shrinking and reproducible execution. Security and Resiliency extensions remain disabled by project configuration. No live provider request, new evaluation charge, formal stage transition or change to the primary application was made in this review.
