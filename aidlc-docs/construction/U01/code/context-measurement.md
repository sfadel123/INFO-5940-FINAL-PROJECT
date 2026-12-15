# Qwen context and research evidence · December 15, 2026

U01 Code Generation Step 8 · Diagnostic only. No provider, runtime setting, product code or approval changed.

## Decision

Retain 4,096 tokens on the current 8 GB M3 MacBook Air for now. The measured Tromsø draft had room in each call. The application discards research before inference, and the model calls already use most of the generation time. First compare evidence quality and latency within the existing allocation. No implementation approval is implied.

## Installed model versus active allocation

Ollama 0.40.22 identified qwen3:4b, digest prefix 359d7dd4bcda, Q4_K_M, 4.0B parameters. The installed model metadata reports Thinking and qwen3.context_length 262144. The matching [Ollama build](https://ollama.com/library/qwen3:4b-thinking-2507-q4_K_M) and [Qwen model card](https://huggingface.co/Qwen/Qwen3-4B-Thinking-2507) identify the 256K variant. The [original Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B) had 32,768 native tokens and a documented 131,072 with YaRN.

The server startup log reported OLLAMA_CONTEXT_LENGTH=0. No explicit override was found in the shell, launch environment, model parameters, application source or launch scripts. The [Ollama defaults](https://docs.ollama.com/context-length) and observed runtime agree. Initially idle, ollama ps during inference showed 3.2 GB, 100% GPU placement, context 4096, llamacpp. The server logged one sequence and a 576 MiB KV buffer. GPU placement is not utilization. The local /v1/chat/completions adapter sets max_tokens to 8192 for selection and 400 for day review. Those values cap output requests and cannot expand the shared input and output context.

## Authenticated live Tromsø generation

February 12–15, 2027, five travelers. The earlier 8067 authenticated browser run is documented in [quality verification](quality-verification.md). The 8040 server uses the same working checkout. The numbers below come from matching the recorded call sequence, timing and saved draft to the local Ollama server log. No claim that the historical run was performed on 8040. Full prompt counts use task.n_tokens including reused prefixes. Output counts use the server evaluation token count. The terminator may not remain in the final slot. No truncation was flagged on these calls.

| Dec 15 EST end | Stage | Input | Output | Combined | Seconds at app |
|---|---|---:|---:|---:|---:|
|14:26:21|Interview, outside generation|401|191|592|19.98|
|14:27:54|Culture 1|1524|659|2183|38.49|
|14:28:27|Dining 1|1474|604|2078|33.78|
|14:28:50|Culture 2|1503|300|1803|22.43|
|14:29:21|Dining 2|1445|315|1760|31.43|
|14:29:46|Culture 3|1459|87|1546|25.04|
|14:30:17|Dining 3|1006|215|1221|30.98|
|14:30:34|Culture 4|1029|148|1177|16.64|
|14:30:53|Day review|1391|70|1461|12.88|
|**Generation only**|**8 calls**|**10831**|**2398**|**13229**|**211.67**|

The peak was 53.3% of one context. The sum across calls counts work, not simultaneous occupancy. Seven selections plus one review occupied 79.3% of the 267.07-second draft. Separate generation peaks from the same test series were 1719 for Brno, 1791 for Busan and 1993 for Mendoza. Busan did not yield a draft. Seven older December 13 log warnings show prompts of 4355–6389 tokens cut to 2050. Attribution to a particular older route is uncertain. They do not establish truncation in the current four-city series.

## Research pipeline

The [search adapter](../../../../src/travel_planner/adapters/search.py) requests [basic search snippets](https://docs.tavily.com/documentation/api-reference/endpoint/search) without raw pages or an answer. The four-day run used nine attempts including the baseline. The application requests up to ten baseline results and five per discovery query. [Source normalization](../../../../src/travel_planner/adapters/sources.py) validates and deduplicates URLs, keeps 180 title characters and at most 1600 snippet characters. Baseline and accommodation are processed separately. Raw response bodies from the earlier run were not retained.

| Evidence stage | Sources | Snippet characters |
|---|---:|---:|
|Saved baseline, outside Qwen selection|10|9954|
|Saved discovery, before selection|30|30745|
|Reconstructed selection input across seven batches|30|14844|
|One fresh authenticated aurora search, raw result content|5|5794|
|Same search after normalization|5|5794|
|Same search after application batching|5|2491|

The five new snippets matched saved snippets exactly. This is a subset of the 30, not an additional five for the historical trip. The new request measured raw content and was run through the prompt builder without a separate model call. Counts exclude titles, URLs, instructions and JSON. The 30-source calculation replays the current batching function over retained evidence. None reached 1600 characters. Of 30 snippets, 28 exceeded 500. Retention was 48.3%. Brno retained 5000 of 12906 and Mendoza 4946 of 11112. A character ratio does not measure factual quality.

[Research excerpts](../../../../src/travel_planner/application/research.py) prioritize passages about prices, hours and related signals but still cap each snippet at 500 characters. Groups use up to five sources and a 2900 UTF-8 byte budget for titles and excerpts, excluding other prompt fields. Restaurant filtering may discard repetitive or generic pages. Calls have no shared list of previously selected venues. Python uses longer evidence for source checks, scheduling and pricing. The [day review](../../../../src/travel_planner/application/day_review.py) sees a compact schedule with 155-character listing excerpts and limited price evidence. It skips above 15500 serialized bytes or under four seconds of remaining review time. The [coordinator](../../../../src/travel_planner/coordinator.py) caps selection attempts at 12, normally 60 seconds each including a possible retry as a separate attempt, with a 300-second overall deadline and a 35-second reserve. Day review has at most 25 seconds.

The named tour listing snippet retained NOK 1900 and its payer basis. A different travel guide lost a generic 1500–1900 range. No 2350 price was found in these 30 saved snippets. A 180–220 range is not sufficient to assign an exact 180 price to a specific museum. The authenticated draft had four priced stops and no exchange-rate snapshot. The older long-sledding evidence and the different 1950 camp must remain separate. Context alone cannot supply missing exchange rates, resolve ambiguous identities or repair a failed map lookup.

## Separate local replay and memory

A temporary harness ran the current coordinator and real Ollama adapter with the saved baseline and reconstructed discovery groups, no persistent writes and no live lodging, ECB or web checks. The original search order was reconstructed from stored IDs. This was a performance diagnostic, not a fresh end-to-end test. The first two batches each hit a 60-second failure before succeeding on retry. Ollama usage returned 1524 + 385 tokens in 53.88 seconds and 1474 + 411 in 58.09 seconds, with nearly the full input cached on retries. The next attempt had only about 32 seconds left for selection. It failed, and the 25-second review was unavailable. Five selection attempts yielded two completed selections out of seven planned batches. The scheduler still assembled nine stops in 292.16 seconds using retained evidence. Incomplete calls are excluded from successful usage totals. No new trip was saved.

System-wide free memory reported by memory_pressure -Q was 28% before loading and 9% at one point during inference. Swap-in and swap-out counters rose during the run. These are whole-machine measures, not a causal attribution to Qwen. The present KV buffer is 576 MiB. At unchanged cache type and parallelism, 6144 tokens imply about 864 MiB, 8192 about 1152 MiB, 16384 about 2304 MiB and 262144 about 36 GiB just for KV. Additional weights, temporary buffers, applications and macOS need memory too. No alternate context size or performance improvement was tested.

## Next experiment, subject to team direction

Keep 4096 and the current providers. Compare the same saved trips with a dynamic token budget that retains named product, price, currency, payer, date and location together. Keep full validated evidence available for calculations. Compare batches completed, duplicate rate, grounded prices, usable map locations, timeouts and latency. Investigate the missing rate snapshot separately. Prefer smaller structured outputs and fewer repeated selections before increasing capacity. Only consider a controlled 6144-token trial if relevant evidence still cannot fit. Hold model, trip, input lengths and background workload constant and compare cold and warm latency, memory pressure and swap activity. Raising the window alone cannot change the excerpt policy.
