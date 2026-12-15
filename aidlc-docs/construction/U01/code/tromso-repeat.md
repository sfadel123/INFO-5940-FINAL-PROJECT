# Tromsø repeat test, 15 December 2026

U01 Step 8, generation and map review. Working build ab2c8bc, browser on isolated port 8067. Test-only SQLite, local Qwen and keyless Tavily. No customer trips changed.

## Controlled repeat with the original evidence

> Family of 5 going to Tromso norway from feb 12–15. We want to do cultural activities and are interested in the aurora and reindeer. Our budget is USD 10–15k for the whole group. We don't have our lodging booked.

The interview captured February 12–15, 2027 and USD 10,000–15,000 total, USD 2,000–3,000 each. First fresh search hit HTTP 429. During cooldown I seeded the isolated test database with the earlier five-person test's saved discovery as a fixture. The built-in fallback reuses previous venue selections. This exercises the same competing museum names without requiring identical web search rankings.

The original ten activities became nine. Only Tromsø Troll Museum remained. Both requested tours survived. The same nine appeared after Accept and save plan → My trips → Open trip → reload. A removal request and a move with a specific time failed. “Move Magic Ice Bar Tromsø to day 1” succeeded at 16:55 on February 12. Saving and refreshing preserved the move and the nine distinct stops. The date parser in application/chat_edits.py compares the entire target against day labels, so an appended time prevents a match.

## Why the budget was empty

The budget showed no confirmed prices and retained both budget endpoints. All nine activities remained unpriced. I separately ran the live Qwen venue selection function on three batches of the saved activity evidence using the trip dates, party, currency and requests. This isolates model behavior without claiming to reconstruct the original model output.

| Evidence | Live selection probe | Validation |
| --- | --- | --- |
| [Sledding](https://www.visittromso.no/long-reindeer-sledding-and-sami-culture), request-14 and request-15 | 2350 NOK per person twice | price_for returned None both times |
| [Aurora](https://www.visittromso.no/northern-lights-tour-tromso-sami-local-storytelling), request-10 batch | Included 1900 NOK and an unsupported approximate USD 240 | Fails verbatim validation and price parsing |
| [Museum guide](https://fjordscout.com/hidden-gems-tromso), source-3 | 180–220 NOK | Approximate adult range, no single verified amount |

The app truncates each snippet to 500 characters before model selection. Both tour amounts appeared in that window. The later adult and child breakdowns were beyond it. The ordinary per-person parser in application/day_plan.py allows EUR, GBP, USD, CAD and AUD, omitting NOK. Recovery also skips starting prices. Even exact source text can disappear before coordinator.py decides to request rates. Currency conversion itself supports NOK.

Using the app's Dec 15 ECB snapshot (1.0733 USD and 10.8450 NOK per EUR), 2,350 + 180 + 1,900 NOK gives USD 438.42 each or USD 2,192.12 for five at full precision. The [ticket page](https://trollmuseumtromso.no/en/tickets) shows 180 while Visit Tromsø shows 200. With 200 the group illustration becomes USD 2,202.02. These are estimates for three activities only. Starting prices, ages, family tickets and availability can change the payable amount.

## Map diagnosis

After loading public venues the first page located Bardus Bistro. Check next venues added Tromsø Cathedral. The final two pins produced zero walking estimates. February was outside the forecast horizon.

| UI result | Stops |
| --- | --- |
| No results | Tromsø Troll Museum, Northern Lights tour, Polar Museum, Magic Ice Bar |
| Provider unavailable | Reindeer sledding, Restaurant Skirri |
| Ambiguous or rejected | Tromsø Museum (Arctic University Museum of Norway) |

Five follow-up public lookups through geography/locations.py found a unique verified match for Troll Museum without the extra city. Polarmuseet returned two matches and Magic Ice Bar returned none. Both tour meeting addresses (Samuel Arnesens gate 5 and Kirkegata 2) returned a single address each. Venue-name validation rejected both because an address is a different kind of result. An outage alone cannot explain the missing pins.

## Recommended follow-up within the existing architecture

Keep monetary calculation in Python. Retain currency, amount or range, payer, price qualifiers, age bands and source together. Validate against the full listing and show dated starting estimates separately from confirmed costs. Never accept a model-supplied exchange rate. Prefer direct ticket pages and flag unresolved discrepancies. Reuse city normalization for map queries, verify local aliases and separately validate sourced meeting addresses by street, number, city and country. Label meeting points explicitly and leave ambiguous venues unpinned. Retry transient failures within the public provider limits.

Regression suite with Python 3.12 and Hypothesis seed 5940 passed 246 tests with one Starlette deprecation warning. No product changes or gate advancement.

## Fresh browser run after cooldown

A connection error on the first new interview cleared on resubmission. A noncached generation completed in 172.85 seconds with nine Tavily attempts, seven model selections and seven web checks. The eleven displayed stops matched the order on reopening from My trips and after refresh. “Move Troll Museum to day 2” moved its only occurrence to Saturday at 16:15. Accept and save changes and a second refresh preserved it.

**Duplicate protection is partial.** One Troll Museum, but three Bardus Bistro entries on separate days. The stored activities already contained all three. Source meal-17 supplied the plain name, meal-31 appended “– Modern Norwegian Cuisine” and meal-32 appended “(, Tromso)”. The city-prefix comparison does not reconcile these labels. The food suffix check compares the city against the full destination and identity strips dash descriptions only for markets. Test descriptor and city suffix handling against a matching base venue with safeguards for genuinely different branches.

**Prices.** No retained price_quote or planning_price for any of the eleven stops. Request-9 and request-10 contained 2350 NOK within Qwen's input. Qwen selected only request-6 and request-7 from that batch. The application's independent candidate extraction scheduled request-9 without recovering the price. The fresh aurora result was a different product, a dinner cruise. Qwen included 1990 NOK for that cruise. The earlier storytelling rate cannot be applied to it.

**Map.** After all three batches the app counted five of eleven entries, including two variants of Bardus Bistro, so only four distinct named locations. Troll Museum, Restaurant Skirri and Tromsø Cathedral were the others. The dinner cruise, Polar Museum, reindeer tour and botanical garden returned no results. The university museum and third Bardus variant were ambiguous or rejected. Two walking estimates. Fresh and replay results show how naming and provider availability affect coverage.
