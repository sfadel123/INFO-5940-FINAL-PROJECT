# Geoapify pilot scorecard

December 14, 2026 · Construction Step 8 · Standalone evaluation, no permanent rollout

The fixed input is the 16 ordered stops of the [December 14 baseline](structured-venue-decision.md). All public names are preserved in the isolated fixture `pilot/amsterdam.json` at 0c74766. The control uses that recorded run. No planner or LLM call changes the comparison set. Manual checks below use additional published addresses and official names. They do not independently certify a precise entrance, opening schedule, price, or continued operation. Reference links are research evidence and are excluded from both systems’ link scores.

## Decision

**Keep disabled.** All 20 fixed searches returned valid responses in the focused run. Only one new Amsterdam venue passed the gate beyond the five control pins. This arm cannot approach the proposed 95% target. No production latency or application state changed.

| Coverage, same 16 Amsterdam stops | Recorded control | Focused Places alone | Union on paper |
|---|---:|---:|---:|
| Approximate venue points | 5 (31.25%) | 3 (18.75%) | 6 (37.50%) |
| No usable point | 11 | 13 | 10 |
| First-party domain candidates | 2 | 3 | 4 |
| Verified hours for scheduled date | 0 | 0 | 0 |

The control capped map lookups at five. Its remaining rows include unattempted stops. The union retains all control pins and adds Singel 404. It is not a deployed result. The three focused matches have unique IDs and independent name and address support. No wrong venue or branch was identified among these three, no ambiguous matches were returned, and precise entrance accuracy remains unmeasured. Two pins share the control’s OSM IDs. Do not double-count agreement as independent confirmation. All three returned site candidates, two supplied hours and two passed same-ID detail validation. Domain evidence does not certify a functioning booking page. The control also had one third-party page.

## Live run accounting

| Focused test | Search replies | Provisional | Empty | Rejected | Requests incl. details | Reserved credits | Elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Amsterdam | 16/16 | 3 | 12 | 1 | 19 | 22 | 13.440 s |
| Paris | 2/2 | 2 | 0 | 0 | 4 | 6 | 4.709 s |
| Rome | 2/2 | 0 | 2 | 0 | 2 | 2 | 4.032 s |

The focused arm used 25 requests and reserved 30 credits over 22.181 seconds of standalone case time. Including both failed attempts, 46 requests reserved 51 credits in the same ledger. Actual provider debits are unknown without the dashboard delta. No request was sent to the production planner for this comparison. Adding 13.44 seconds serially to the old 218.85-second generation would give 232.29 seconds before map retrieval. This is a projection only.

Focused Places used identical public names with smaller central rectangles and narrower categories. Amsterdam connection setup took at most 0.095 seconds. Search header arrival ranged from 0.257 to 5.859 seconds including connection, with some searches exceeding the old 3.5-second timeout. First search headers arrived at 0.593 seconds. A shorter response time does not prove the previous timeout cause. Category choice, area and differences between local and English names could all affect recall. Empty results cannot establish venue absence.

**First live attempt failed.** All 20 searches ended in an undifferentiated transport or schema error. Amsterdam returned no usable records in 16 attempts (15.299 seconds), Paris none in two (3.875 seconds) and Rome none in two (3.827 seconds). These are standalone elapsed times. The ledger reserved 20 credits. Actual debits require dashboard confirmation. No branch, identity, website, hours or pin accuracy can be inferred from these failures. A separate no-key connection took 10.6 seconds to negotiate TLS, exceeding the first runner’s 3.5-second socket timeout. This makes timeouts plausible but does not establish the cause in the operator’s Terminal.

**Operator retry.** Amsterdam search 1 timed out after 14.136 seconds. No other searches or details were sent. The other 15 Amsterdam rows and all four supplemental rows were withheld. Across both runs the ledger reserved 21 credits including 17 for Amsterdam. No dashboard figure is available. This retry added no venue evidence. A no-key curl probe returned HTTP 401 in 6.90 seconds while isolated Python DNS failed in the test environment. The same no-key Python check on the operator Mac reached DNS at 0.01 s, TCP at 0.08 s, TLS at 0.17 s and the expected HTTP 401 at 0.51 s. The original failure stage remains unknown.

The control found 5/16 approximate map matches, 11 unresolved, two first-party site candidates plus a third-party page and no verified hours. No verified wrong-match count can be claimed without independent coordinate review. No new service is enabled.

| # | Fixed input | Control feature | Focused Geoapify result | Independent public reference |
|---|---|---|---|---|
| 1 | The Grachtenmuseum Amsterdam (Museum of the Canals) | Unresolved | No result | [Grachtenmuseum, Herengracht 386](https://grachten.museum/en/address-directions/) |
| 2 | Cafe Berkhout (Stadhouderskade) | [Approximate](https://www.openstreetmap.org/node/2456734510) | Branch supported at 77-H, same OSM point. Site and hours supplied | [Stadhouderskade 77](https://www.cafeberkhout.nl/) |
| 3 | View of Willet Holthuysen House Garden | Unresolved | No result | [House and garden. No exact public viewpoint established](https://www.amsterdammuseum.nl/en/public-program/pasen-huis-willet-holthuysen/188769) |
| 4 | Rembrandt House Museum | Unresolved | No result | [Museum Rembrandthuis, Jodenbreestraat 4](https://www.rembrandthuis.nl/en/plan-your-visit/visitor-information/address-route/) |
| 5 | Bouillon d’Amsterdam | Unresolved | Rejected 178 within published range 176–180. Likely false negative, excluded | [Nieuwezijds Voorburgwal 176–180](https://www.bouillondamsterdam.nl/en/contact) |
| 6 | Royal Palace Amsterdam | Unresolved | No result | [Koninklijk Paleis Amsterdam on Dam Square](https://www.paleisamsterdam.nl/en/contact/) |
| 7 | Cafe Hoppe (Spui) | [Approximate](https://www.openstreetmap.org/node/725239184) | No result | [Spui location](https://cafehoppe.com/en) |
| 8 | Jewish Museum (Jewish Cultural Quarter) | Unresolved | No result | [Joods Museum, Nieuwe Amstelstraat 1. Differentiate from quarter](https://jck.nl/en/plan-your-visit) |
| 9 | NEMO Science Museum Rooftop Square | Unresolved | No result | [Rooftop square, distinguish from building center](https://www.nemosciencemuseum.nl/en/to-do/exhibition/rooftop-square) |
| 10 | Stedelijk Museum | [Approximate](https://www.openstreetmap.org/way/44508819) | Museumplein 10, same OSM point. [Site](https://www.stedelijk.nl/) and hours supplied. Details unconfirmed | [Museumplein 10](https://www.iamsterdam.com/en/whats-on/calendar/museums-and-galleries/museums/stedelijk-museum-modern-and-contemporary-art-and-design) |
| 11 | Cafe ‘t Gasthuys | Unresolved | No result | [Grimburgwal 7](https://www.gasthuys.nl/en/contact) |
| 12 | EYE Film Museum | Unresolved | No result | [Eye Filmmuseum, IJpromenade 1](https://www.eyefilm.nl/en/contact) |
| 13 | Cafe Krull (Sarphatipark) | [Approximate](https://www.openstreetmap.org/node/527528305) | No result | [Sarphatipark 2-H, municipal record from 2025. Current status uncertain](https://zoek.officielebekendmakingen.nl/gmb-2025-13675.html) |
| 14 | Max Euwe Centre (Chess Museum) | Unresolved | No result | [Max Euwe Centrum, Max Euweplein 30a](https://maxeuwe.nl/en/contact-2/) |
| 15 | Amsterdam Noord Museum | [Approximate](https://www.openstreetmap.org/node/2848801798) | No result | [Museum Amsterdam Noord, Zamenhofstraat 28A. Postcode differs from input](https://www.iamsterdam.com/en/whats-on/calendar/museums-and-galleries/museums/museum-amsterdam-noord) |
| 16 | Singel 404 | Unresolved | New point at Singel 404, 1016 AK. [Official site](https://singel404.nl/), hours absent | [Eetcafe Singel 404, additional evidence](https://eetspots.nl/en/amsterdam/restaurant/eetcafe-singel-404) |

## Supplemental controls

Two public stops each from earlier Paris and Rome itineraries stress-test names and categories. They are separate from the 16-stop denominator. Do not confuse the Roman square with the similarly named bakery. The restaurant in Paris must match the specific branch.

- [Musée du Louvre, Paris](https://www.louvre.fr/en/visit/hours-admission)
- [Pho Tai, 13 rue Philibert-Lucot, Paris](https://guide.michelin.com/gb/en/ile-de-france/paris/restaurant/pho-tai)
- [Campo de’ Fiori, Rome, the square](https://www.turismoroma.it/en/places/campo-de%E2%80%99-fiori)
- [Forno di Campo de’ Fiori, Rome, the bakery](https://www.turismoroma.it/it/accoglienza/forno-di-campo-de-fiori)

Paris matched Louvre by ID and name with an official domain and hours, but details did not corroborate it. The Rue de Rohan point is not a verified visitor entrance. Pho Tai matched its published street number and street with hours and a social profile, without a confirmed official domain. Neither Rome query returned a candidate. No alternate Rome branch was substituted.

## Proposed next experiment, pending approval

Replay the frozen responses offline to test range-aware address comparisons, with exact street, locality and branch safeguards. A house number within a range alone cannot establish identity. Separate first-party domain validation from pin acceptance. Next test independently sourced local aliases on empty results, retaining the same fixed denominator and separate baseline. Do not mix human-supplied aliases into automated results. Compare a name-first geocoder on the same inputs if approved. Require demonstrable incremental map accuracy, verified sites, wrong-branch review and acceptable latency before runtime integration.

## Verification rules

Keep absent, failed, ambiguous, contradictory and returned-but-unverified rows in the denominator. A provisional candidate requires a unique ID and agreement on category, location, name and available branch evidence. Manually reject a false match even if the software accepts it. Report rejected suggestions separately from false pins. Keep evidence from the same OSM object correlated. A tagged website is a candidate, a raw opening string is availability of hours data, neither is a verified booking or schedule. No exact wrong-pin rate is reported without supporting evidence.

## Isolation and testing

The full run returned 211 passes (184 original tests and 27 new isolated tests), with one pre-existing Starlette test client deprecation warning. Pilot tests cover typed alias handling, ambiguous IDs, location and category rejection, malformed responses, redaction, HTTP 401/403/429/500, timeout, no spill after the trip and UTC daily ceilings, contradictory coordinates and URL sanitization, TLS connection reuse and redirect refusal. Synthetic results do not count as provider coverage. A disabled startup made no provider request. The control remained reachable on port 8040. No production token, prompt, private trip or provider output is included in the branch.

Keep the pilot isolated. Require higher independently correct coverage with no additional wrong branches, acceptable cost and latency, and explicit approval before considering a runtime change. See the separate [Qwen assessment](qwen-selection-review.md). Geoapify provides no remedy for full-meal pricing by itself.

Data attribution when present: [Geoapify](https://www.geoapify.com/) · © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
