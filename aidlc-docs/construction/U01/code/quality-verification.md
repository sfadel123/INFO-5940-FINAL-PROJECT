# U01 Step 8 · Venue, cost and itinerary verification · 15 December 2026

Increments 3 and 4 remain open for corrections. No acceptance decision or new provider. The comparison cities were chosen before coding. The historical Tromsø run was keyless and is unsuitable as an authenticated control.

## Decisions and limits

Keep Qwen for interpretation, candidate proposals, day review and ambiguous edits. Keep arithmetic, scope, evidence validation, time feasibility and persistence in Python. Reuse source sections and retain listing URLs, labels, aliases and conflicting location evidence. A shared name alone cannot transfer prices between listings. An explicit return on another day needs a fresh event identity. Preserve dated ticket options separately from applicable party totals. A published starting price is a lower bound. Unknown costs stay outside totals. Use decimal conversions only with a dated ECB snapshot. Reuse a validated snapshot in process within seven days on failure. No added model calls for routine price parsing or clear numbered removals. Public meeting addresses require matching street, number and locality. Pickup alone cannot establish a public pin. Unresolved venues stay visible. Source text, provider responses and traveler data remain local.

## Controlled comparisons

Each row uses the same invented four listings on the baseline and revised code. Counts are stops / distinct identities / unintended repeats. Two listings have scoped price evidence in each case. Conversions use synthetic rates. The map test is a separate single address challenge per city with negative controls. No external calls, credits or model latency. No baseline map or edit measurement for these fixtures.

| Case | Before | After | Retained before → after | Converted after | Valid address | Edits |
|---|---|---|---|---|---|---|
| Tromsø NOK | 4/3/1 | 3/3/0 | 0 → 2 | 2 | 1/1 | 2 |
| Brno CZK | 4/3/1 | 3/3/0 | 0 → 2 | 2 | 1/1 | 2 |
| Busan KRW | 4/3/1 | 3/3/0 | 0 → 2 | 2 | 1/1 | 2 |
| Mendoza ARS | 4/3/1 | 3/3/0 | 0 → 2 | 0, unavailable rate | 1/1 | 2 |

No false merges or price misattributions observed in these fixtures. Rejected conflicting city, country, number, road and ambiguous candidates. Each scenario moves a visit to Saturday at 16:00 and removes it, then checks the revised count. See tests/integration/test_quality_matrix.py. Separate replay of the historical 11 stops produced 9 distinct stops and 4 with offers, including NOK 2350 and 1990. This is evidence replay, not current availability.

## Live browser attempts

Isolated database on port 8067, Qwen3:4b and strict authenticated Tavily. Counts refer to the generated draft before editing. Searches are attempts and model counts include interview, selection and review where present. Times exclude interview. A dash means unmeasured or inapplicable. Live comparisons use different sources. No prior live baseline exists for the three new cities.

| Case | Stops/distinct/repeats | Stops with retained offers / converted | Seconds | Searches | Model calls | Saved edits |
|---|---|---|---|---|---|---|
| Historical Tromsø, keyless | 11/9/2 | 0/0 | 172.85 | 9 | 7 selections | — |
| Tromsø | 10/9/1 | 4/0 | 267.07 | 9 | 9 | — |
| Brno | 4/4/0 | 1/1 | 97.24 | 3 | 4 | 1 |
| Busan | no feasible draft | — | — | 3 | 4 | — |
| Mendoza | 2/2/0 | 0/0 | 127.36 | 3 | 4 | 1 |

- Tromsø, February 12–15, five travelers, USD 10–15k group. The live result had one Bardus but two labels for the Polar Museum. The follow-up article and alias correction produced 9/9/0 on the same retrieved evidence with all 4 priced stops retained. The live feed supplied no rate snapshot. The tour starting at NOK 1900 had adult and child options. The NOK 1950 camp is a different product from long sledding. Two museum listings had dated 2026 rates, not guaranteed 2027 admission. The Troll Museum selection had no retained ticket price. Do not infer a current price from user examples alone.
- Historical map had five pins, four distinct. Direct public lookup on the revised authenticated replay returned two of nine (Troll Museum and Bardus). Five provider failures, one empty response and one rejected or ambiguous result. No independently surveyed coordinates. Browser connection was lost before Tromsø save and map interaction.
- Brno browser showed approximate CZK 150 per adult converted to USD 6.57 dated December 15. Saved, reopened through My trips, removed the first stop, saved changes and refreshed to the saved workspace. The edited map located one of three. Two unresolved, exact reasons unverified. A prose prefix in the original first stop prompted a title cleanup. Neither this change nor the final rate cache was verified by a new live generation.
- Busan returned no sourced experience after successful retrieval. Candidate rejection versus extraction loss remains undetermined. Mendoza generated two unpriced stops. After a browser timeout, the same draft saved successfully. Chat moved La Enoteca from 15:00 to 16:00, persisted after save and reopen. Map showed La Enoteca (1/2), no results for Municipal Museum of Modern Art. Budget warned of incomplete costs. The museum description had a missing space. Independent map accuracy remains unverified.
- No confirmed incorrect price attribution or false branch merge in the inspected live rows. Independent ground truth, all available source prices, rejected candidate counts and wrong-pin totals are unknown. Zero retained offers does not establish absence from a website. The four attempts logged 18 successful authenticated search calls. Provider counters moved from 186 after the probe to 195 at one reading, with zero paid usage. Per-city credits cannot be inferred from calls. The separate minimal authenticated request returned one result in 4.75 seconds.

## Regression run

Python 3.12, pytest -q --hypothesis-seed=5940, 270 passed, one Starlette test-client deprecation warning.

## Follow-up

Keep acceptance open. Repeat the affected browser paths under normal local load, inspect rejected Busan evidence, verify map coordinates and comparison coverage, and exercise changes in saved plans with the final build. Do not count controlled replay as fresh browser acceptance. Existing user trips were not migrated.
