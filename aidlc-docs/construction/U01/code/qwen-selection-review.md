# Qwen selection performance · separate decision pending

December 14, 2026 · Read-only assessment, isolated from Geoapify. No configuration, model, selection, prompts or application changes.

## Observations

The original live Amsterdam generation took 218.85 s, including 192.005 s in six selection windows (87.7%) and 19.802 s in final review and validation. The [previous report](structured-venue-decision.md) separates those timings from the 17.09 s subsequent public map and weather operation.

For this assessment, an external measurement harness ran the original selector function and assembled the same tasks, schema and inputs from the previous 29 saved discovery records. It used the unmodified local adapter, timing each call and reading only aggregate usage from the existing non-streaming response. No new Tavily requests, no conversation and no writes to live itineraries. This is a selection-only local inference replay. It did not define the venue pilot inputs.

| Call | Pool | Sources | Input tokens | Cached input | Output tokens | Nominations | Seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | Culture | 5 | 1347 | 0 | 406 | 8 | 34.250 |
| 2 | Food | 5 | 1319 | 3 | 372 | 8 | 24.456 |
| 3 | Culture | 5 | 1304 | 3 | 380 | 8 | 29.113 |
| 4 | Food | 5 | 1211 | 445 | 226 | 5 | 20.101 |
| 5 | Culture | 4 | 1290 | 436 | 214 | 3 | 27.075 |
| 6 | Food | 5 | 1462 | 445 | 292 | 5 | 47.309 |
| Total | | 29 | 7933 | 1332 | 1890 | 37 | 182.304 |

[Batching](../../../../src/travel_planner/application/research.py) caps each group at five sources and 2,900 UTF-8 bytes of titles plus snippets, each snippet truncated at 500 characters. The [coordinator](../../../../src/travel_planner/coordinator.py) splits 14 culture and 15 meal sources and alternates 5/5/4 and 5/5/5 synchronously, protecting dining from starvation. Six calls follow from these limits on this sample. They are not an intrinsic Qwen requirement. The same instructions (1,532 or 1,577 characters) and 531 characters of non-source JSON repeat each time. About 16.8% of input tokens were reported cached. The five remaining calls took 148.054 s after call one. Initial loading alone cannot explain most elapsed time.

Ollama 0.40.22 reported no resident models before the probe. After each call qwen3:4b reported 3,180,247,121 bytes (about 2.96 GiB), with a 4,096-token context. Largest observed prompt plus completion was 1,754 tokens. No duration fields were returned from the [existing adapter endpoint](../../../../src/travel_planner/adapters/model.py). The slowest request was the final warm batch with 292 generated tokens. Neither pure loading time nor the proportion spent on prefill versus decoding can be recovered from these measurements. Token counts alone do not establish which dominates. Model residence is not peak process memory. On the M3/8 GB target, retain 4B and one model worker until a measured memory-pressure and cold/warm test supports alternatives. No evidence here warrants an 8B swap or parallel local inference.

## Quality and proposed experiments

Applying the existing candidates_from function to these same records returned 19 distinct candidate rows with model nominations and 19 without. Zero unique accepted names were added by the 37 nominations. This diagnostic compares names only. Evidence quality, eligibility, ranking, requested activity recall and final itinerary quality could still differ. Do not remove selection on this evidence.

1. After approval, instrument load, prompt evaluation and generation separately using model-server timing telemetry where supported. Compare cold/warm repeated trials. No prompts, private fields or raw model output in logs.
2. Deduplicate exact evidence and repeated branches before inference. Pre-extract direct structured prices, service, activity types and explicit closures. Route conflicts, rare activities and uncertain local venues to Qwen. Preserve evidence IDs and requests. Never drop an item solely for missing provider data.
3. Test smaller structured evidence packets and output IDs with evidence spans, avoiding copied prose and repeated full-source quotes. With verified venue IDs, deterministic facts can stay outside the prompt except when needed for selection. Keep source material for disputed claims. The adapter's 8,192-token output ceiling exceeds actual completions, so lowering it alone does not imply a speedup.
4. Compare the current six passes with three balanced passes and an ambiguity-only arm. Where permitted reuse stable prompt prefixes. Keep final review and all constraints. Re-run the approved ten profiles and Amsterdam/Rome on identical evidence with blinded quality checks, at least three cold and warm repeats per arm. Report latency distribution, model memory, missing requests, unsupported claims, branch errors, price completeness, duplicate stops and timeouts. Target a matched median reduction of at least 30% and warm median at most 150 s without quality regression. Approval for an experiment is separate from production rollout.
