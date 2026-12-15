# Public venue links, restaurant pricing and map coverage

Construction U01 Step 8 · December 14, 2026

Three travelers, February 2–4 in Amsterdam, student budget, booked lodging, museums, canals and local experiences. The reference is the second authenticated run in [Amsterdam quality](amsterdam-quality.md). Both use the same preferences and the first pass through all map pages. Fresh results can differ, so changes in the samples cannot be attributed solely to code.

| Coverage | Previous | New |
|---|---:|---:|
| Checked venue pages before maps | 1/14 (7.1%) | 2/16 (12.5%) |
| Displayed prices before inspection | 5/14 (35.7%) | 6/16 (37.5%) |
| Meal amounts displayed before inspection | 0/5 (0.0%) | 6/6 (100.0%) |
| Approximate OpenStreetMap matches | 4/14 (28.6%) | 5/16 (31.2%) |
| Checked venue pages including map referrals | 1/14 (7.1%) | 3/16 (18.8%) |
| Tavily attempts including baseline | 7 | 7 |
| Bounded HTTPS checks during generation including guide reads | 1 | 5 |
| Generation seconds before map | 194.06 | 230.35 |

**Manual review found one invalid range.** The live output used starter prices for stop 5. Five of the six meal amounts were usable comparisons. Two experience headings (6 and 12) failed manual review. The table preserves the raw run for diagnosis. The later replay below is the corrected version.

## New live results

| Stop | Name | Service | USD per person | Basis | Checked venue page | Map match |
|---|---|---|---|---|---|---|
| 1 | The Grachtenmuseum Amsterdam (Museum of the Canals) | Experience | Unknown | — | Unconfirmed | Unmatched |
| 2 | Cafe Berkhout (Stadhouderskade) | Lunch | 5.41–8.12 | [local special comparison](https://amsterdam.ue.is/en/top-10-budget-eats-amsterdam) | [Page](https://www.cafeberkhout.nl) | [Approximate](https://www.openstreetmap.org/node/2456734510) |
| 3 | Royal Palace Amsterdam | Experience | Unknown | — | Unconfirmed | Unmatched |
| 4 | Rembrandt House Museum | Experience | Unknown | — | Unconfirmed | Unmatched |
| 5 | Bouillon d’Amsterdam | Dinner | 3.25–16.23 (invalid) | [starter prices](https://www.timeout.com/amsterdam/restaurants/cheap-eats-in-amsterdam) | Unconfirmed | Unmatched |
| 6 | Dam Square, Royal Palace & City Centre Landmarks | Experience | Unknown | — | Unconfirmed | Unmatched |
| 7 | View of Willet Holthuysen House Garden | Experience | Unknown | — | Unconfirmed | Unmatched |
| 8 | Cafe Hoppe (Spui) | Lunch | 7.03–10.28 | [local special comparison](https://amsterdam.ue.is/en/top-10-budget-eats-amsterdam) | Unconfirmed | [Approximate](https://www.openstreetmap.org/node/725239184) |
| 9 | NEMO Science Museum Rooftop Square | Experience | Unknown | — | Unconfirmed | Unmatched |
| 10 | Stedelijk Museum | Experience | Unknown | — | [Page](https://eurolandmarks.com/attractions/netherlands/amsterdam/stedelijk-museum) | [Approximate](https://www.openstreetmap.org/way/44508819) |
| 11 | Cafe ‘t Gasthuys | Dinner | 10.82–16.23 | [meal comparison](https://adamandevetours.com/is-amsterdam-expensive-to-eat-and-drink-honest-tips-for-dining-on-any-budget) | [Page](https://www.gasthuys.nl) | Unmatched |
| 12 | A network museum | Experience | Unknown | — | Unconfirmed | Unmatched |
| 13 | Cafe Krull (Sarphatipark) | Lunch | 10.82–19.48 | [meal comparison](https://adamandevetours.com/is-amsterdam-expensive-to-eat-and-drink-honest-tips-for-dining-on-any-budget) | Unconfirmed | [Approximate](https://www.openstreetmap.org/node/527528305) |
| 14 | Max Euwe Centre (Chess Museum) | Experience | Unknown | — | Unconfirmed | Unmatched |
| 15 | Amsterdam Noord Museum | Experience | Unknown | — | Unconfirmed | [Approximate](https://www.openstreetmap.org/node/2848801798) |
| 16 | Singel 404 | Dinner | 10.82–16.23 | [meal comparison](https://adamandevetours.com/is-amsterdam-expensive-to-eat-and-drink-honest-tips-for-dining-on-any-budget) | Unconfirmed | Unmatched |

Day review status was reviewed. Generation used 6 selection calls. No citywide guide is counted as a checked venue page. Unmatched locations and unknown prices are retained explicitly.

## What changed

- The original three-day query plan asked for a second list of restaurant names and skipped local price research. The revised plan uses that slot for meal benchmarks and retains targeted research within the existing search allowance. Lunch, dinner, group and currency contexts are checked separately. Only planning estimates use comparisons. No comparison establishes compliance with a hard spending limit.
- Search snippets often omitted outbound links. Generation checks up to three frequently cited pages for links bearing the venue name within the existing 12-request, 22-second allowance. Redirects and final identity are checked. A successful HTTP response cannot independently establish that the owner runs the site.
- A parenthetical branch could replace the venue in the geocoder query. The main name now leads. Branch and address evidence constrain results, address-specific cache entries remain distinct and ambiguous candidates are withheld. Only after the map action, matched public website tags can supply additional candidates for checked links. Each map page has an eight-second website budget. Map pins are approximate and do not verify a physical entrance.
- The workflow retains local Qwen, authenticated Tavily, chat, voice and the separate public map action. Existing source and provider limits remain in effect.

## Regression and replay evidence

184 tests passed with one existing Starlette deprecation warning. The browser script passed a JavaScriptCore syntax check in an async context for top-level await. Saved-source Qwen runs for Paris and Rome returned supported prices for 15/20 and 16/21 stops. In a second pass with the previous Amsterdam sources, the new local-special comparison supported 2/6 meals, increasing priced stops from 5/15 to 7/15. Both comparisons concern local lunch formats, with no verification of the specific venue's current menu. No numerical maximum was set.

## Corrections tested against the same retrieved evidence

The live result used a price for starters and sides in place of a dinner. The source lists €11.20–17 for mains. Extraction now scopes that range to one main course. The estimate excludes other courses and drinks. Two museum ticket sections yielded standard adult prices. The application does not assume a student discount. Editorial headings, grouped landmark lists, transport passes and duplicated information subheadings surfaced in the live run or intermediate replays and were filtered. The last local Qwen replay produced the following stops without new Tavily calls. No new map or website coverage is inferred for the changed lineup.

| Day | Stop | USD per person | Basis |
|---|---|---|---|
| 2027-02-02 | The Grachtenmuseum Amsterdam (Museum of the Canals) | 18.94 | listed |
| 2027-02-02 | Cafe Berkhout (Stadhouderskade) | 5.41–8.12 | local special comparison |
| 2027-02-02 | View of Willet Holthuysen House Garden | Unknown | — |
| 2027-02-02 | Rembrandt House Museum | Unknown | — |
| 2027-02-02 | Bouillon d’Amsterdam | 12.12–18.39 | main course estimate |
| 2027-02-03 | Royal Palace Amsterdam | Unknown | — |
| 2027-02-03 | Cafe Hoppe (Spui) | 7.03–10.28 | local special comparison |
| 2027-02-03 | Jewish Museum (Jewish Cultural Quarter) | Unknown | — |
| 2027-02-03 | NEMO Science Museum Rooftop Square | Unknown | — |
| 2027-02-03 | Stedelijk Museum | Unknown | — |
| 2027-02-03 | Cafe ‘t Gasthuys | 10.82–16.23 | meal comparison |
| 2027-02-04 | EYE Film Museum | Unknown | — |
| 2027-02-04 | Cafe Krull (Sarphatipark) | 10.82–19.48 | meal comparison |
| 2027-02-04 | Max Euwe Centre (Chess Museum) | Unknown | — |
| 2027-02-04 | Amsterdam Noord Museum | 4.33 | listed |
| 2027-02-04 | Singel 404 | 10.82–16.23 | meal comparison |

Eight of 16 stops have cost evidence. All six meal amounts are estimates, including five local comparisons. The meal range is USD 57.02–88.72 per person. The partial subtotal including two adult admissions is USD 80.28–111.99 per person. Eight unknowns prevent a full trip estimate.

The live map added a checked Café Berkhout website. The other two checked pages were the Gasthuys site and a third-party Stedelijk Museum listing. Only five stops matched approximately. No claim of independent coordinate verification or full geographic feasibility is justified. Remaining work includes improving local-name matching, corroborating more menu prices and obtaining more direct venue sites. The post-run changes require a server reload before a fresh live test. Construction Step 8 remains open.
