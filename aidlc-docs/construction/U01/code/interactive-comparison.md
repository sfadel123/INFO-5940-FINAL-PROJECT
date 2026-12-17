# Interactive comparison and decision record

16 December 2026 · Construction U01 · Code Generation Step 8 · Existing observations only

**Original decision before stabilization approval.** Prioritize the Python-coordinated GPT implementation on 8090 for MVP planning. The [stabilization proposal](../../plans/U01-8090-stabilization.md) awaits approval. Preserve the Qwen default and both hosted paths. No new implementation, provider choice, live evaluation, acceptance or merge follows from this decision.

## Evidence from the three Rome previews

These were traveler-led observations. A read-only check of the latest private trip previews confirmed entry counts. The 8091 request covered an extra day, a larger group and a different budget. These observations do not isolate model effects. Generation elapsed time excludes intake and later mapping. The comparison uses only aggregate results and does not publish chat or trip databases.

| Configuration | What coordinated the work | Observed result | Limitations |
|---|---|---|---|
| 8040 | Local Qwen3:4b through Ollama. Python prompts, search and scheduling | 12 entries over three days, 212.11 s, seven authenticated search attempts, seven model selections and a review. Included a cooking class. | Three mapped initially. Repetition, uniform durations, generic content, incomplete pricing and reported budget misinterpretation. Original raw extraction unavailable. |
| 8090 | GPT-5.4 mini intake, selection and review with Python coordinating Tavily and scheduling | 15 entries over three days, 27.12 s, seven authenticated search attempts. About 7.8 times faster in these two runs. | Five meal labels traced to related sources for one restaurant, including an invalid listing title. The requested class reached research but disappeared from the schedule. One pin, three failed lookups and eleven pending despite map badges. |
| 8091 | GPT-5.4 mini directs tool use and composition. Python verifies evidence and executes tools. | Two entries over four days, one activity and one food entry. The traveler reported only one activity. | Sparse schedule. No comparable elapsed time, map tally or individual cost established here. This preview is separate from the earlier failed intake. |

Source trail in the [audit](../../../audit.md), searchable by event ID: compare-coordinated-8090-20261216, rome-8090-result-20261216 and its transcription erratum, u01-8090-foundation-plan-20261216. The reported speed advantage alone does not establish suitability. The proposed 35 s target is prospective.

## What preceded this choice

1. [Step 8.7](step-8-7-comparison.md) compared hosted inference with Qwen. See the [inference questions](../../plans/U01-hosted-inference-questions.md) and [Option C decision](../../plans/U01-option-c-questions.md). Authorization evolved from USD 15 to USD 30. Earlier limits remain historical evidence.
2. [Seven original observations](step-8-13-live.md) remain separate from [17 additional sessions and supplemental Tromsø](step-8-13-v2-live.md). Across the original 24 slots the agent completed 0/12 against an 11/12 minimum. The coordinated arm completed 9/12 using the same hosted model. Tromsø exposed registration, reference and repair failures. Later offline replay improved registration from 1/72 to 50/72. This was not a live completion.
3. [Interactive GPT](interactive-gpt.md) and [interactive agent](interactive-agent.md) document earlier successes and failures. [Decision review](../../plans/U01-8091-review.md) separates D01–D07 design approval from subsequent steps 1–13 implementation and offline verification. [Refactor amendment](../nfr-design/8091-planning-refactor.md) and [verification](implementation-verification.md) retain the rehearsal, unsaved editing, persistence and corrective work.
4. The earlier Paris itinerary showed repetition, missing interests and edit interception. A subsequent Paris attempt stalled during intake. London exhausted recovery on incomplete input. The simplified conversation then encountered a Rome settlement failure before generation. These are distinct regression cases. Scripted outcomes cannot establish live reasoning.
5. [Transport and settlement](8091-transport.md) records the 78-token discrepancy and missing exact receipt. Full reservation counted once with uncertainty retained. Interactive admission uses remaining authorized headroom and verified promotional coverage. The separate USD 3 cap was removed by explicit authorization. Closed study allocations do not authorize further testing.

## Outstanding requirements across configurations

| Requirement | Evidence available | Work still open |
|---|---|---|
| Intake, corrections, edits and persistence | 8090 intake was useful. 8091 has isolated continuous-edit and reopen evidence. | Verify the selected workflow with real user input, protected visits, version checks and persistence. Do not transfer 8091 results to 8090. |
| Suitable venues and requested experiences | 8090 creates populated schedules. | Resolve identity, diversity, unmet requests, substitutions, meaningful descriptions, durations and final review. |
| Geography, cost and lodging | Existing lookups, estimates, currency arithmetic and budget views | Verify consent, coverage, accurate indicators, price provenance, free versus unknown, group totals, lodging scope and itinerary feasibility. |
| Product completeness | Existing U01 designs and implementation summaries | Reconcile accounts, profiles, voice, exports, accessibility, browser coverage, fresh installation, evaluation evidence and remaining story criteria before closure. |
| Formal delivery | Approved Code Generation plan, interim tests and failed evaluations | R4–R7 remain deferred. Map applicable obligations to any approved work. Step 8.14, Step 9 traceability, generated-code approval and formal Build and Test remain open. |

This register supplements the [code-generation plan](../../plans/U01-code-generation-plan.md). It does not change acceptance criteria or prescribe a new architecture.


## 16 December 2026 · 8090 local stabilization verification

The team subsequently approved the [8090 plan](../../plans/U01-8090-stabilization.md). The comparison above remains pre-change evidence. [Local verification](implementation-verification.md) does not replace any live result or establish improvement on the same traveler request.

## 16 December 2026 · Coordinated selection follow-up

The subsequent user-led 8090 check failed itinerary quality despite a 31.067-second completion. The stored request retained all interests, no food preference and one class. Seven authenticated searches, five selection calls, two activities and five meals. Day two had only meals. Two map matches and five unresolved. One listing belonged to a different town. Final review made a revision without correcting the deficit. Stored evidence could produce all seven labels through automatic extraction alone. This establishes a bypass, not authorship of individual choices. Full provider nominations and geocoder responses were unavailable. The four later local corrections have no live result yet.

## 16 December 2026 · Coordinated trip before the quality follow-up

The traveler tested the 40-attempt build on 8090. The retained preview reported 93.44 seconds, 19 search attempts and 12 stops including one restaurant. Nine meal periods were open. Repetition included an institution with conflicting address detail and an exhibition there. Two similar religious visits appeared on one day. A requested interest was absent. The user reported failed plural replacements and missing visible reference numbers. The earlier single-target prompt did not establish that GPT had attempted a replacement.

The manual lookup produced four venue matches and two address-only results, leaving six unresolved. Only two stops contributed to a partial budget. Three lodging alternatives had no supported price. These results predate dec16-8090-quality. The subsequent offline replay checks identity and price classification only. It does not replace this observation, demonstrate better retrieval or establish live success. Private prompts, itinerary payloads and accounting records remain outside Git.
