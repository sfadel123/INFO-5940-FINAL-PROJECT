# Step 8.7 · Does a faster model make a better trip?

December 15, 2026 · Construction U01 · Evaluation only

**Recommendation for review.** Adopt GPT-5.4 mini for hosted planning when the team approves a switch. Retain Qwen3:4b for local use. The measured benefit is speed. Destination coverage, price reliability and location accuracy still depend heavily on the rest of the application. Keep Qwen as the current default and make provider failures visible.

## Controlled generation

The comparison starts at preview creation and ends when the validated draft returns. The interview, editing, saving, geographic lookup and browser rendering are separate. Both application runs started from the same fixed requirements, research records, application clock and scheduling code for each city. Each fixture had ten baseline records plus 30, 10 and 10 discovery records respectively for Tromsø, Mendoza and Busan. Busan originally had zero discovery entries. Two authenticated searches restored ten shared records before running either provider. The original reason they were absent is unknown.

| City | Provider | Total s | Model s | Other s | Calls | Input / output | USD | Stops |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Mendoza | GPT | 6.59 | 6.48 | 0.11 | 3 | 3,600 / 646 | 0.00560700 | 1 |
| Mendoza | Qwen | 73.58 | 73.48 | 0.10 | 3 | 3,297 / 1,407 | 0 | 2 |
| Busan | GPT | 5.34 | 5.20 | 0.14 | 3 | 4,369 / 427 | 0.00519825 | 5 |
| Busan | Qwen | 83.99 | 83.87 | 0.12 | 3 | 4,090 / 1,719 | 0 | 5 |
| Tromsø | GPT | 15.84 | 15.48 | 0.35 | 8 | 11,185 / 1,291 | 0.01419825 | 7 |
| Tromsø | Qwen | 276.63 | 276.13 | 0.50 | 6 | 4,231 / 2,040 reported | 0 | 9 |

**Interpretation.** GPT finished 11.2 times faster in Mendoza and 15.7 times faster in Busan. Both used all available batches with no generation retries or timeouts. All six drafts completed review. The three hosted generation runs had zero failures. The 17.5-fold Tromsø wall-time ratio includes local failures. Two 60-second attempts and one 41-second attempt expired, with two retries included in the six calls. Only two of seven selection batches plus the final review returned usable Qwen responses. Token counts exclude failed calls. Python completed the itinerary from shared evidence. Regression tests overlapped part of this laptop run, so hardware contention is a possible confounder. The earlier hosted Tromsø generation took 15.666 seconds, with 15.184 seconds in eight calls, 11,353 input and 1,390 output tokens, $0.01476975 and nine stops including the Troll Museum. The repeat used identical selection request hashes and returned seven stops. Neither model has demonstrated stable superiority in itinerary quality.

Times include the respective client and structured response handling. Application time is wall time less measured model calls, including local validation, scheduling, storage, instrumentation and any offline link checks. Tavily time was zero on every replay. A call means one generation request. Each successful hosted call also made a separate input-count request. Input includes cached tokens. No local API fee is assigned to Qwen. Electricity and laptop cost are outside this test.

Both adapters received the same selection messages and equivalent closed schemas. Provider tokenizers differ. The hosted adapter allowed 1,200 output tokens per selection and Ollama allowed 8,192. Both limited review to 400. Review input follows each actual schedule, so it can differ. The trial compares implemented systems under these conditions. It cannot isolate model architecture, establish a latency distribution or predict concurrent performance. Warm state was uncontrolled. Only one application pair per city is used for the main comparison.

## Actual schedules

Local start times below come from saved results. The application combines model nominations with Python extraction and scheduling. A title appearing in an itinerary does not establish that the model selected it.

| Trip | GPT-5.4 mini | Qwen3:4b application |
|---|---|---|
| Mendoza 2027-04-09 | 09:30 Municipal Museum of Modern Art | 09:30 Municipal Museum of Modern Art · 15:00 La Enoteca |
| Busan 2027-04-09 | 09:30 Beomeosa Temple · 12:30 Kanda Soba Ramen · 15:00 UN Memorial Cemetery Reflection · 16:35 Haedong Yonggungsa Temple · 19:00 Haeundae Galbi | 09:30 Beomeosa Temple · 12:15 Kanda Soba Ramen · 13:45 Haedong Yonggungsa Temple · 15:00 UN Memorial Cemetery Reflection · 19:00 Haeundae Galbi |
| Tromsø 2027-02-12 | 12:30 Art Café Bistro · 17:00 Northern Lights Tour from Tromsø with Sámi & Local Storytelling | 12:30 Art Café Bistro · 17:00 Northern Lights Tour from Tromsø with Sámi & Local Storytelling |
| Tromsø 2027-02-13 | 12:30 Bardus Bistro · 20:25 Sámi Reindeer Camp Visit & Northern Lights Experience | 12:30 Bardus Bistro · 14:30 Tromsø Troll Museum · 20:25 Sámi Reindeer Camp Visit & Northern Lights Experience |
| Tromsø 2027-02-14 | 11:00 The Polar Museum (Polarmuseet) · 19:00 Restaurant Skirri | 11:00 The Polar Museum (Polarmuseet) · 19:00 Restaurant Skirri |
| Tromsø 2027-02-15 | 10:00 Tromsø Museum (Arctic University Museum of Norway) | 11:00 Magic Ice Bar Tromsø · 15:00 Tromsø Museum (Arctic University Museum of Norway) |

### What a traveler would notice

- **Mendoza** covered art but missed parks on both frozen runs. Neither provided meals. Qwen added a winery museum, which fills more time without satisfying the second interest. The fresh three-stop itinerary below came from different research.
- **Busan** covered temples, including the coastal Haedong Yonggungsa Temple. Both included a museum-like editorial title, “UN Memorial Cemetery Reflection,” which needs canonicalization. Four addresses per plan are leads. No route or verified map match establishes that the sequence is viable. Qwen left only 30 minutes after lunch to reach the next temple. GPT put the cemetery before the coastal temple and left a short transfer between them.
- **Tromsø** covered aurora and reindeer. Two aurora-themed activities can overlap in purpose even when titles differ. A 20:25 start with a 22:00 finish for a combined excursion needs operator duration and session verification. Museum prices labeled 2026 cannot establish February 2027 admission. Missing meals, unsupported opening windows and unverified travel remain visible quality risks.

Both providers retained offers on four Tromsø stops and on zero Mendoza and Busan stops. No duplicate exact titles appeared in the compared schedules. No independent blinded reviewer scored these plans. A title copied from a listing is weaker evidence than independent establishment verification. The false-positive rate, seasonal availability, transfer feasibility and cross-city geographic accuracy remain unmeasured.

## Mendoza performance with fresh research

The original browser session on localhost used an isolated temporary store. It retained request receipts but no start-to-finish generation timer. The follow-up ran the same preview service with authenticated Tavily, matching trip requirements and a new evidence set. It reproduced all three names and start times and zero locations. The following timings apply to the indicated run only.

| Measurement | Original browser generation | Instrumented repeat |
|---|---:|---:|
| Preview wall time | Unrecorded | 10.745 s |
| Hosted calls including input counting | 6.721 s | 5.706 s |
| Tavily | Unrecorded | 0.337 s across three searches |
| Direct page verification | Unrecorded | 4.609 s across three checks |
| Remaining application work | Unrecorded | 0.092 s |
| Generation calls | 3 | 3 |
| Input / output tokens | 3,588 / 547 | 3,579 / 581 |
| Estimated generation cost | $0.00515250 | $0.00529875 |
| Hosted retries / timeouts | 0 / 0 | 0 / 0 |

The residual includes about 54 ms of candidate processing. Validation alone was not separately clocked. Map requests occurred after generation. The separate map diagnostic skipped weather for the out-of-window date. The original browser interview added three requests and 9.886 seconds of hosted work. Its six total calls used 9,935 input tokens including 3,840 cached, plus 1,615 output tokens for $0.01212675. Editing was deterministic. The isolated browser accepted the change from four to two, asked redundantly about the country, moved the museum to 10:00, removed lunch and retained both edits after saving, reopening and refreshing. Account sign-in and microphone capture were outside this run.

## From Tavily to the screen

The repeat logged authenticated search results, compact input, decoded output, Python candidates, saved activities and public lookup responses. The screen observations are from the original browser test. Source numbers belong to the repeat. The original session did not preserve its raw evidence or provider responses.

| Stop | Tavily result | What GPT saw and returned | Python and saved plan | Nominatim query and response | Original interface |
|---|---|---|---|---|---|
| Municipal Museum of Modern Art, 09:30 | [WhichMuseum](https://whichmuseum.com/place/mendoza-8964/best-museums) source-1 described exhibits and free concerts. No ticket amount or street address. | The English listing fell outside the excerpt. GPT nominated a Spanish museum name from source-5. No price. | A separate parser recovered the English heading from source-1. No address or admission amount. | Municipal Museum of Modern Art, Mendoza, Argentina → empty list. No local-language alias in the saved record. | Museum shown, price unknown, no pin. |
| Anna Bistró Restaurant, Mendoza, 12:30 | [En Primeur Club](https://www.enprimeurclub.com/restaurants/anna-bistr-mendoza-restaurant) meal-8 provided a relative price tier and an incomplete avenue reference. | GPT saw the brand and nominated Anna Bistró. No numeric meal price. | Python retained the longer listing title and canonical name Anna Bistró Restaurant. No street address or meal amount. | Anna Bistró Restaurant, Mendoza, Argentina → one Anna Bistro result at 161 Avenida Juan Bautista Justo. Matcher rejected it. | Lunch shown, price unknown, no pin. |
| M Bistro, 19:00 | [Winerist](https://magazine.winerist.com/restaurants/best-restaurants-in-mendoza-argentina) meal-10 included the name, Chile 1124 and general value language. No meal amount. | The excerpt kept several addresses but lost the M Bistro heading. GPT returned an address as a venue and nonnumeric text as a price. | Python ignored those claims and recovered M Bistro with Chile 1124 from the full section. No valid amount. | M Bistro, Mendoza, Argentina → empty list. The first query omitted the retained street address. | Dinner shown, price unknown, no pin. |

The Anna result was rejected after retrieval. The recorded display name lacks the trailing Restaurant descriptor and the matcher strips leading descriptors only. This is a plausible cause. The trace retained display names and diagnostic classes, so it cannot prove which individual comparison failed. Do not accept a result solely because it is the only one. The Mendoza city fallback returned two candidates, neither a venue match.

A separate $4 quote belonged to Museo del Área Fundacional. Applying it to the selected art museum would misprice the trip. No selected stop supplied a defensible admission or full meal amount. Currency conversion could not create one. The UI accurately surfaced the missing prices and empty geographic results. The map action label “On map” was visible even before any match, which can mislead users.

Tromsø illustrates a different issue. The diagnostic replay retained offer records for four of seven stops even though the older price_quote counter read zero. Examples include a starting price of NOK 1,900 per person and a published NOK 1,950 per person. The saved fixture lacked exchange rates. No verified USD total follows, and the use of age-specific and dated offers needs separate checks. Measure confirmed amounts, starting prices, ranges, eligible travelers and currency conversion separately.

## Where the park disappeared

1. **Conversation.** The summary displayed two travelers, April 9, a booked hotel, moderate spending and art and parks. Both generation prompts received art and parks as separate interests.
2. **Research.** The baseline searched top cultural attractions. The two one-day discovery slots went to landmarks, museums and historic sites, then restaurants. Neither query named art or parks. The coordinator only adds general cultural topic searches on trips longer than a day. A [travel guide](https://sg.trip.com/moments/mendoza-province-13692) nevertheless included Rosedal Parque San Martín.
3. **Extraction.** The 500-character excerpt retained the rose garden and opening text. GPT nominated the exact name in source-4. The listing was present in research and reached the model.
4. **Filtering.** A local execution trace reached the failed admissible check in day_plan.candidates_from. The section function in application/research.py stops at the closing parenthesis of a location. This removed the hours and rose-garden description. The remaining name contained Parque, while the culture pattern recognized park. The candidate never reached the scheduler.
5. **Ranking.** The ranking function gave the art museum 30 points for the explicit art interest. Its separate subtype check labeled it uninterested because the term museum was absent. The final review saw scheduled stops and could only suggest changes to those stops. It could not restore rejected candidates.

### Isolated checks with no additional inference

Using the same returned nominations, normalized evidence and local scheduler, I changed only the interest list first. With parks alone the art museum fell to zero points and Fundacional Museum ranked first. Adding Spanish park recognition in memory increased the accepted pool from ten to eleven and put the rose garden on the schedule. It still scored zero as a generic visit. Classifying it under outdoors gave it 15 points and put it first in the parks-only run. This tests the mechanism. It does not verify the park's current opening hours or establish that the general fix is ready. The diagnostic used baseline titles with placeholder URLs, so URL-based overlap was unavailable. No product setting changed.

## Shared constraints and follow-up priorities

| Priority | Measured limitation | Smallest useful follow-up and acceptance check |
|---|---|---|
| 1 | Two general discovery searches on a one-day trip can omit the actual interests. One location parser and English category filter removed a requested theme. | Include user interests in the first query. Preserve complete listing boundaries and local-language names. Check that each interest has a selected stop or an explicit explanation. Test false positives on unrelated guide headings. |
| 2 | Source capture keeps up to 1,600 characters, but model selection gets roughly 500 per source and at most five sources or 2,900 bytes per group. It cannot see other batches. | Keep each venue heading with its address, hours and price. Add separate schema fields for addresses, aliases, payer basis and evidence identifiers. Compare against the same frozen inputs and require fewer misattributed fields. |
| 3 | First-pass map searches used names despite an available street number. The matcher also discarded one plausible result. | Within the existing lookup allowance, use local names and exact address as fallback. Normalize trailing business descriptors. Require corroborating city, category and street or identity evidence. Track wrong matches as well as coverage. |
| 4 | General listings did not provide meal amounts. The page verification step checks identity and links after scheduling. It does not extract a missing menu. | Target official menu and ticket pages before final selection. Separate ranges, starting prices, per-person amounts and unknowns. Validate eligibility, date, currency and conversion before including totals. |
| 5 | Review gets 155 characters per scheduled stop and up to two short offer fragments, with no rejected alternatives. It can flag two issues by prompt and cannot add a venue. | Supply missing-interest coverage and a shortlist of vetted alternatives. Test a bounded swap through the existing conflict, cost and evidence checks. Measure end-to-end impact before combining sequential batches. |

An offline serialization check regenerated all 11 original venue-selection request hashes. The frozen selection excerpts retained 14,838 of 30,735 snippet characters for Tromsø, 4,946 of 11,112 for Mendoza and 4,790 of 10,021 for Busan. Character counts measure volume, not factual completeness. Keeping the same batch memberships but expanding each excerpt to 1,600 characters produced a largest serialized request of 11,127 bytes, below the current 14,000-byte gate. The separate live token bound would still apply. On the fresh Mendoza evidence, the museum heading appeared at 900 characters and M Bistro needed more than 900. Both were present at 1,600. This establishes feasibility for these samples only. It does not establish an accuracy gain or justify increasing every input.

The production safeguards worth keeping include exact source linkage, owner isolation, budget arithmetic, verified rates, date and party constraints, geographic disambiguation, consent, hard request limits and ledger settlement. A larger model alone cannot reconstruct absent facts. Structured output is already enabled. The current schema lacks dedicated address and alias fields and the scheduler can override nomination order. Improve those interfaces before paying for more review calls.

## Conversation and accounting

The original fixed dialogue and the generation test were separate. Each hosted interview met three of four expected party-size checks, recognized the group budget range and excluded clubs. The misspelling, compound correction, question-preservation and confirmation probes failed. The correction metric combined multiple conditions. The confirmation probe calls a Python rule directly. It strips the leading yes and fails to match “confirm the plan.” Attributing every miss to the model would be incorrect. All three original hosted plans passed the protected edit and save/reopen checks. There was no complete healthy local dialogue series. A better conversational experience across providers remains unproven.

The initial Tromsø interview stopped on an invalid second response and cost $0.00470010. The three subsequent full hosted scripts cost $0.02499900, $0.01440150 and $0.01397775 for Tromsø, Mendoza and Busan respectively. The original browser session, full Tromsø generation repeat and fresh Mendoza diagnostic added $0.01212675, $0.01419825 and $0.00529875. These figures include the generation subsets above. Do not add the table again.

| Promotional ledger | Calls | Estimated spend | Limit |
|---|---:|---:|---:|
| Tromsø | 23 | $0.04389735 | $1 |
| Mendoza | 17 | $0.03182700 | $1 |
| Busan | 8 | $0.01397775 | $1 |
| Total | 48 | $0.08970210 | $3 |

All 48 entries settled with zero holds. Estimates use the [standard rate](https://developers.openai.com/api/docs/models/gpt-5.4-mini) of $0.75 per million uncached input tokens, $0.075 cached and $4.50 output. The $3 allowance sits inside the $15 development allocation and $30 project maximum. No new credits, recharge, personal billing data or automatic default switch. The $5 evaluation, $5 demonstration and $5 safety allocations remain separate. The three-itinerary limit was reached in Mendoza and Tromsø. No automatic repeat of the paid test is appropriate.

## Verification boundaries

The private traces stay outside Git. The generation-only runner uses fixed synthetic cases, isolated temporary databases and owner-only logs. Matched runs use saved evidence, while the fresh diagnostic uses Tavily. The original hosted run retained only the first five examples per city. The full Tromsø schedule is from the instrumented repeat, which differed from the original. The original local run returned a seven-stop fallback after eight failed requests including dialogue and edits. Its 291.19-second generation is excluded from successful model comparisons. The earlier Mendoza local attempt was interrupted and Busan had no initial local record. Recovery runs record individual outcomes.

The reviewed public checkout initially lacked scripts/review_preview.py, causing two test failures. Restoring the working copy fixed both. The entire public suite passed with 311 tests, seed 5940, 84% package coverage and one Starlette dependency warning. Ordinary planner defaults and approval gates are unchanged. Security and Resiliency extensions remain disabled per the team configuration. The enabled pure-function and serialization property tests ran with the suite. This is comparison evidence within Code Generation, not formal Build and Test acceptance.
