# Structured venue resolution decision

**Construction U01 · Step 8 · December 14, 2026 · Historical proposal · isolated test completed, rollout deferred. See [handoff](frontend-handoff.md)**

The recommended decision is to test Geoapify on an isolated copy of the planner, using only its no-card free allowance and only for already discovered public venues. Keep the current planner as the control. A separate approval should follow measured results before any default rollout. No changes to the application, frontend, dependencies, accounts, approved design documents or provider settings were made.

## Fresh baseline and evidence limits

The [previous checkpoint](venue-coverage.md) was tested before further fixes. This run used the restarted loopback service on 8040 in a new isolated sample session. Its PID differed from the prior process. The startup-loaded browser script matched the checkpoint byte for byte, including the main-course label. The live backend returned the corrected adult admissions (€17.50, €4), the €11.20–17 main-course band and no prior editorial headings or transit pass. This verifies behavior, not a remote build attestation. The complete local Git bundle for cee7e24 passed verification. No existing saved plan was overwritten.

Input was Amsterdam, February 2–4, 2027, three students, local experiences, famous museums and canals, mixed mode, budget-conscious, lodging booked, USD, no hard maximum. POST /sample/trips/stream returned a new draft. Seven Tavily attempts, ten baseline records, 29 unique discovery sources by URL, six model selection calls and a completed local Qwen day review. There was no cached-source phase, flag or retry. The discovery records equal the preceding run's records. This was live retrieval at the application boundary. Upstream cache behavior is unknown. The user-restarted launcher defaults to requiring an API key and disables keyless mode when a key is set. The server response does not attest the authorization header or account charge. No secrets were inspected. The live path uses local Qwen irrespective of the separate sample-only use_qwen flag.

| Indicator | Previous measurement | Fresh result |
|---|---|---|
| Generation | 230.35 s server | 218.72 s server, 218.85 s client |
| Venue pages before map / after map | 2 / 3 | 2 / 3 of 16 (18.75% after map) |
| Approximate map matches | 5/16 | 5/16 (31.25%), 0 independently verified. 0/16 had usable locations in the generation note |
| Any checked page or matched feature | Different lineup | 6/16 unique, including approximate map listings. Do not count this as six official sites |
| Named destinations | Two editorial headings in prior raw run | 16 named stops, zero obvious article headings. Garden view and rooftop are areas. Names do not prove correct identity, access or meal service |
| Supported planning prices | 8/16 on prior corrected replay | 8/16 live, two listed adult admissions, five comparison meals and one main course |
| Complete meal prices | 0/6 on replay | 0/6. Six estimates, zero verified full meal prices |
| Hours, travel and caps | — | 0/16 hours_verified, 0/13 same-day legs with both endpoints or routing. No numeric ceiling tested |
| Broken primary pages | — | Zero known among three checked pages. Thirteen lack checked pages. Five generation HTTPS requests include guide checks |

Cost evidence covers USD 80.28–111.99 per person, including USD 57.02–88.72 for food. The group subtotal is USD 240.85–335.96. Eight unpriced stops prevent a trip total. One third-party museum listing and two café sites passed name/location checks. Domain ownership was not separately certified.

| # | Stop | USD per person | Evidence | Checked destination page | OSM feature |
|---|---|---|---|---|---|
| 1 | The Grachtenmuseum Amsterdam (Museum of the Canals) | 18.94 | [listed](https://black-bikes.com/city-guide/amsterdam/things-to-do/museums/history) | — | — |
| 2 | Cafe Berkhout (Stadhouderskade) | 5.41–8.12 | [local special comparison](https://amsterdam.ue.is/en/top-10-budget-eats-amsterdam) | [Site](https://www.cafeberkhout.nl) | [Approximate](https://www.openstreetmap.org/node/2456734510) |
| 3 | View of Willet Holthuysen House Garden | Unknown | — | — | — |
| 4 | Rembrandt House Museum | Unknown | — | — | — |
| 5 | Bouillon d’Amsterdam | 12.12–18.39 | [main course estimate](https://www.timeout.com/amsterdam/restaurants/cheap-eats-in-amsterdam) | — | — |
| 6 | Royal Palace Amsterdam | Unknown | — | — | — |
| 7 | Cafe Hoppe (Spui) | 7.03–10.28 | [local special comparison](https://amsterdam.ue.is/en/top-10-budget-eats-amsterdam) | — | [Approximate](https://www.openstreetmap.org/node/725239184) |
| 8 | Jewish Museum (Jewish Cultural Quarter) | Unknown | — | — | — |
| 9 | NEMO Science Museum Rooftop Square | Unknown | — | — | — |
| 10 | Stedelijk Museum | Unknown | — | [Third-party listing](https://eurolandmarks.com/attractions/netherlands/amsterdam/stedelijk-museum) | [Approximate](https://www.openstreetmap.org/way/44508819) |
| 11 | Cafe ‘t Gasthuys | 10.82–16.23 | [meal comparison](https://adamandevetours.com/is-amsterdam-expensive-to-eat-and-drink-honest-tips-for-dining-on-any-budget) | [Site](https://www.gasthuys.nl) | — |
| 12 | EYE Film Museum | Unknown | — | — | — |
| 13 | Cafe Krull (Sarphatipark) | 10.82–19.48 | [meal comparison](https://adamandevetours.com/is-amsterdam-expensive-to-eat-and-drink-honest-tips-for-dining-on-any-budget) | — | [Approximate](https://www.openstreetmap.org/node/527528305) |
| 14 | Max Euwe Centre (Chess Museum) | Unknown | — | — | — |
| 15 | Amsterdam Noord Museum | 4.33 | [listed](https://black-bikes.com/city-guide/amsterdam/things-to-do/museums/history) | — | [Approximate](https://www.openstreetmap.org/node/2848801798) |
| 16 | Singel 404 | 10.82–16.23 | [meal comparison](https://adamandevetours.com/is-amsterdam-expensive-to-eat-and-drink-honest-tips-for-dining-on-any-budget) | — | — |

## Where the time goes

The running service emitted the following phase boundaries. These are wall-clock windows, including serialization, network and other work in each phase. No inference-only server telemetry, individual header trace or request instrumentation was added.

| Phase | Live seconds | Interpretation |
|---|---:|---|
| Acknowledgment | 0.008 | API time, not a browser paint measurement |
| Start through discovery | 2.687 | Includes acknowledgment, SQL, baseline and six discovery attempts plus preliminary shortlist work. Seven windows from first search were 0.146, 0.105, 1.887, 0.107, 0.219, 0.111 and 0.099 |
| Qwen selection | 192.005 | Six serial batches at 31.975, 23.953, 21.484, 24.569, 46.281 and 43.743. About 88% of elapsed generation |
| Candidate extraction and checks | 0.210 | Final nominations to rate phase, includes candidate filtering |
| ECB and initial scheduling | 0.452 | Currency lookup and layout share this window |
| Final review and validation | 19.802 | Includes local model, any proposed edits, checks and proposal validation |
| Preview descriptions | 0.036 | Intro and context |
| Website checks through result | 3.644 | Five bounded HTTPS checks plus pricing, persistence and response |
| Map after preview | 17.09 | Four explicit batches. Cumulative elapsed 223.812, 228.458, 234.781, 235.935 s. Includes weather, tag checks and geography. No per-provider split |

A separate isolated, instrumented replay of the just-returned sources took 8.49 s. Selection was bypassed, so this is not a proposed latency. Candidate processing took 161 ms including 85 ms closure checks, 47 ms enrichment and 6 ms specific/admissible checks. Materializing 77 raw listing nominations alone took 1.1 ms median over 20 warm iterations. Layout took 32 ms, final validation 1.2 ms, outlook 87 ms and local Qwen review 8.06 s. Nested timings must not be added to the live run. No fresh searches or network page checks were counted in this replay.

The [coordinator](../../../../src/travel_planner/coordinator.py) alternates groups of up to five sources, waits on each call and only then runs the final candidate pass. The [map handler](../../../../src/travel_planner/geography/preview.py) resolves missing places after scheduling. [Matching](../../../../src/travel_planner/geography/locations.py) requires geographic and name agreement, with restrictive parenthetical qualifiers. Translated museum names, alternate local names, neighborhood qualifiers and parent/child places can therefore fail. Raw failed geocoder responses are unavailable. The exact rejection for each miss is unknown. No evidence justifies silently loosening identity or city checks.

## Provider decision

**Recommend a no-card Geoapify Places and Place Details pilot for named venues only.** Keep Tavily for discovery. Compare against the current resolver on the same fixed candidate lists before enabling it for normal trips. No account, subscription, paid feature, credential, trial or data transmission to a new provider was initiated. Geoapify uses substantial OpenStreetMap data. Better query handling and extra names can improve recall, but overlapping upstream data means the two services may share gaps. A record from each is not independent corroboration.

### Access and operating constraints

Official documentation reviewed December 14, 2026. Numbers are published allowances or guidelines. Endpoint availability, commercial terms and actual regional coverage need a fresh check before activation. Unknown means the cited documentation did not establish the detail. Complexity and latency are engineering judgments, with no benchmark against a new provider.

| Provider | Free allowance, credentials and payment | Throughput, storage and display | MVP assessment |
|---|---|---|---|
| [Geoapify](https://www.geoapify.com/pricing/) | [Free account, key, no card](https://www.geoapify.com/get-started-with-maps-api/). 3,000 shared daily credits. No paid plan proposed. | Up to 5 requests/s. Soft quota, so enforce a lower hard local cutoff. [Places FAQ](https://www.geoapify.com/places-api/) allows caching and storage. [Geoapify plus OSM credit](https://www.geoapify.com/terms-and-conditions/) and any endpoint-specific requirements apply. Confirm retention for other endpoints before persistence. | Medium. Name and area filters, compatible with Leaflet. Bounded parallel requests add seconds to a cold run. No guaranteed improvement to LLM time. |
| [Google Places New](https://developers.google.com/maps/documentation/places/web-service/usage-and-billing/) | Billing-enabled project and key or OAuth. Payment setup required for ordinary self-service billing. Global monthly no-cost events per eligible SKU generally 10k Essentials, 5k Pro, 1k Enterprise, with exceptions. Field mask affects billing. | Per-method, per-project minute quotas. [Policies](https://developers.google.com/maps/documentation/places/web-service/policies) restrict storage, allow persistent place IDs and limited exceptions. Mapped results generally require a Google map. Branding and third-party credits apply. | High. Rich responses can avoid additional calls, but billing exposure and existing Leaflet workflow conflict. Exclude. |
| [Foursquare Places](https://docs.foursquare.com/developer/reference/upcoming-changes) | Account and service credential. June 2026 schedule states 500 free Pro calls. Do not assume free Premium fields or a particular reset period without console confirmation. [Billing](https://docs.foursquare.com/developer/docs/manage-organization-billing) says card optional for pay-as-you-go, automatic recharge default where configured. | Current Places throughput, retention and attribution for this project unconfirmed. Do not apply legacy V2 limits or Personalization terms. Block durable use until confirmed. | Medium–high. Search may include many useful fields in one response. A 40-call workload would consume 8% of 500. Exclude until entitlement and costs are clear. |
| [OpenStreetMap via Overpass](https://dev.overpass-api.de/overpass-doc/en/preface/commons.html) | Public instance, no card, key or billing. About 10k requests and under 1 GB/day per user are shared-service guidance, not an entitlement. | Dynamic slots, cooldowns, queues and load shedding. ODbL permits storage with [attribution](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines) and applicable derivative database obligations. [Nominatim](https://operations.osmfoundation.org/policies/nominatim/) is separate, maximum 1 request/s and cache repeated requests. | Medium–high. A small batched query may be fast but load is unpredictable. Avoid public endpoints as a production bulk backend. Same underlying OSM gaps. |
| [Wikidata](https://www.mediawiki.org/wiki/Wikidata_Query_Service/Implementation) | Public query service, no key, billing or card. No guaranteed daily allowance. | 60 s processing per 60 s per client, 60 s query deadline, up to five parallel queries/IP. Use an identifying agent and back off. [Structured data CC0](https://www.wikidata.org/wiki/Wikidata:Licensing), cacheable. Cite provenance. Images and prose have separate rights. | Medium. Batch known IDs only. Small joins may help landmarks, broad queries can time out. No reliance for food. |
| [OpenTripMap](https://dev.opentripmap.org/price) | Noncommercial free tier, 5,000 requests/day, 10/s. [Registration and key](https://dev.opentripmap.org/examples). Card requirement not confirmed. | [ODbL, indexing and caching allowed](https://dev.opentripmap.org/product). Credit provider and upstream sources. Verify terms for media and any commercial use. | Medium. Search plus one detail request per XID adds round trips. Tourism focus and missing commercial clarity reduce fit. |
| [Overture Places](https://docs.overturemaps.org/guides/places/) | Public release files available without an API subscription. Use only anonymous open downloads. No hosted search quota. Avoid cloud compute, storage and network charges. | Local extracts under source-specific CDLA Permissive 2.0 and Apache 2.0. Preserve source, license and notice requirements. Refresh by release. | High. Very fast indexed lookup after ingest, but storage, updating and regional indexes burden the 8 GB reference laptop. Consider later for a small offline benchmark. |

### Attribute coverage

All seven have international scope with regional differences. Food and attraction assessments indicate likely fit based on the documented product, not measured fill rates. No service guarantees accurate complete meal totals, future opening dates or complete branch coverage.

| Provider and schema | Restaurants / attractions | Identity, address and coordinates | Website and hours | Prices, ratings and reviews | Routing |
|---|---|---|---|---|---|
| [Geoapify](https://apidocs.geoapify.com/how-to/place-discovery/place-details-by-id-or-coordinates/) | Both, dependent on mapped POIs | Place ID, names, categories, address, point | Optional site and hours. Distinguish brand site from branch | No dependable complete prices or consumer review feed assumed | [Separate routing API](https://apidocs.geoapify.com/docs/routing/routing/), separately metered |
| [Google](https://developers.google.com/maps/documentation/places/web-service/data-fields) | Broad commercial and attraction coverage | Place ID, address, point, types | Optional website, regular and current hours | Price level/range, ratings and review samples where available, higher SKUs | Separate Routes service |
| [Foursquare](https://docs.foursquare.com/fsq-developers-places/reference/response-fields) | Strong business focus, attractions too | FSQ ID, categories, address, point | Website in Pro, hours in Premium | Premium price tier 1–4, ratings and tips. No complete menu promise | No itinerary routing assumed |
| [OSM](https://wiki.openstreetmap.org/wiki/Map_features) | Both, volunteer coverage | Type plus ID, local names, address tags, point or geometry. Center may differ from entrance | Optional website, contact and opening_hours tags | Occasional fee/charge tags. No standard consumer reviews | Overpass queries objects only. Separate engine needed |
| [Wikidata](https://www.wikidata.org/wiki/Wikidata:Data_access) | Limited routine dining, useful cultural landmarks | QID, aliases, P625 location, P17 country, P131 jurisdiction, P6375 address where supplied | P856 site, sparse hours | Sparse prices, no dependable review feed | None |
| [OpenTripMap](https://dev.opentripmap.org/product) | Tourism first, some dining | XID, categories, point, address where present | URL possible, verify ownership. Hours unreliable | Attraction importance is not a review score. No dependable menus | No routing assumed |
| [Overture](https://docs.overturemaps.org/schema/reference/places/place/) | Both | ID, names, point, categories, addresses, provenance | Website list where present. No schedule dependency assumed | Confidence measures record quality, not visitor satisfaction. No menu dependency | Separate network data requires a router |

## Proposed workflow and unified record

1. **Keep intake unchanged.** Continue Qwen/Ollama conversation, microphone and typed correction, summaries, manual preferences and confirmation. Ask separately whether this draft can send public venue names, public addresses and destination to Geoapify for verification. Describe attribution and purpose. Declining keeps the current experience. No account identifiers, lodging details, profile, GPS, raw chats, audio, dates, budget or private custom stops go to this provider. No map tiles, weather or device location are automatically enabled.
2. **Discover and narrow.** Tavily continues to discover general, local, seasonal and requested experiences. Keep citations separate from establishments. Python deduplicates names, source URLs and branches before model work. Protect individual user requests, rare local candidates, accessibility constraints and alternates from premature pruning. Feed short evidence packets with source IDs to Qwen. Require quotation support for every extracted fact. Preserve the separate baseline and mode-specific scoring.
3. **Resolve existing names before layout.** In C12 use [name plus category within a destination filter](https://apidocs.geoapify.com/how-to/place-discovery/places-by-name-or-brand) with a small limit. Use a city boundary where supported. Check country, administrative locality, public address, local aliases, category, brand branch and distance to the confirmed area. If the exact establishment cannot be distinguished, withhold the pin. Reject contradictory branches or category mismatches. Do not assign a museum entrance to its rooftop, city centroid to a venue, or a provider office to a tour meeting point. Use only the matching entry. A lookup producing novel candidates is discovery under FR-03 and must consume an available permit or be discarded. No broad POI harvesting.
4. **Verify fact by fact.** C05 checks direct targets and relevant official pages with the existing HTTPS, destination, redirect, content and identity safeguards. Prefer official dated tickets and service-specific menus, then scoped secondary evidence, then explicitly labeled comparisons. A menu main is partial. Check exceptions, last entry, holidays, party basis and eligibility. Missing hours remain unknown. The lower of two conflicting prices cannot establish a cap. Keep checked website, booking, menu, directions and research references distinct. Never assume ownership because the website was tagged on a map.
5. **Rank and schedule.** Prefer strong matches with equivalent interest fit. Preserve approved weights, required activities, reservations, hard budget checks and explicit splurge scope. For each feasible anchor compare meal candidates on additional distance to both neighbors and available buffers. Penalize backtracking. Great-circle distance is a lower bound, not routed time. Unknown distances remain unknown. Optional route integration is outside this decision. Qwen reviews the whole sequence. Python revalidates time windows, costs, duplicate purposes and geography after every repair. Flag unresolved requested activities rather than silently deleting them.
6. **Publish a consistent version.** One active draft references immutable venue revisions. Chat edits resolve stable stop IDs, preserve unchanged reservations and re-evaluate affected dates, adjacent legs, weather, costs, links and export fields. Version-check before publishing. Reopen saved versions without overwriting prior facts. Use confirmed cached coordinates for map projection and weather after separate consent. No second lookup while fresh. Never make saving a prerequisite for review. Provider timeout, refusal, invalid response, quota or disabled key returns the existing Tavily/Qwen flow with explicit uncertainty. Do not retry via an undisclosed processor.

### Proposed data contract

| Record | Fields and ownership |
|---|---|
| Venue revision | App-owned venue UUID and immutable revision, provider plus external ID crosswalk, canonical name, aliases with language, category/subtype, parent and branch relations. Never use normalized name as an ID. |
| Attribute assertion | Field, typed value, source URL or provider record, upstream dataset, checked time UTC, effective dates, expiry, confidence class and reasons, conflict status, license and display credit. Keep competing claims. Reverification creates a revision. |
| Location and links | Public address, locality, country, lat/lon pair, precision, building vs entrance vs meeting point, official website candidate, checked venue link, map feature link, menu, ticket and booking. Preserve unavailable and restricted states. |
| Operations and cost | Local time zone, weekly and exceptional hours, service, last admission, reservation state, duration range and basis, amount or interval, currency, units, inclusions, taxes, eligibility, party basis and price confidence. Distinguish verified, supported, comparable, conflicting, stale and unknown. |
| Trip stop | Owner-scoped trip, version, stable stop ID, venue ID and revision, schedule and selected offer IDs, user overrides, private reservation references, export UID and sequence. Private details stay outside shared public cache. |

Store only permitted public facts, TTL and provenance in a separate cache. Keep owner-scoped evidence inaccessible across users. Cache keys include city, country, branch, address, provider and normalized alias. Start with seven days maximum for public location facts, shorter if required. Revalidate volatile hours, prices and links for the travel date. Weather stays on its existing 30-minute policy. Expired data cannot qualify as verified. Honor deletion, cancellation, stale-write and license requirements. No permanent raw payloads or unreviewed third-party content in exports. Preserve existing snapshots during migration, allow missing venue references and provide rollback by disabling the adapter.

## Five-day consumption and performance envelope

Planning assumption for sizing, not a measured provider trial. Five experiences or meals per day, 25 stops, ten reserve candidates, one city, empty cache. No lodging search outside current rules.

| Operation | Calls | Geoapify credits |
|---|---:|---:|
| [One city lookup](https://apidocs.geoapify.com/docs/geocoding/forward-geocoding) | 1 | 1 |
| [35 named lookups](https://apidocs.geoapify.com/docs/places/places/) returning at most five matches each | 35 | 35 |
| [Basic details](https://apidocs.geoapify.com/docs/place-details/) for 15 unresolved fields | 15 | 15 |
| Optional details.names on five of those requests | 0 additional | 5 |
| **Cold example** | **51** | **56** |

Propose a hard limit of 60 credits per trip including edits and retries, 300 daily per demo installation with shared account usage checked separately, maximum four requests/sec and four in flight, 18-second overall optional resolution window, no automatic retry loop. Stop at the first applicable limit. Ten cold examples at 56 credits would exceed this local daily policy. Five fit. The existing whole-app one-request-per-second constraint would require amendment for this pilot. Keep it unchanged for public Nominatim. A demo key must be server-only, runtime-injected, redacted from URL logs, independently revocable, never pasted into chat, and restricted to the free plan. If payment is requested, stop. No routing, bulk download, automatic subscription or paid overage.

Existing Tavily allowance for five days remains at most ten discovery attempts with up to five results each, plus the separate initial baseline of up to ten results. The [current implementation](../../../../src/travel_planner/coordinator.py) uses “top cultural attractions in …” instead of FR-04's approved phrasing and its baseline retry is separate. Reconcile wording and count retries explicitly before the evaluation. Retain twelve known-page fetches per planning operation including redirects, 256 KiB per page, one redirect per source and the separate final-link evaluation ceiling of forty. A 25-stop plan with twelve fetches cannot freshly check 23 different websites in one pass. Use eligible fresh cached checks or clearly labeled verified map features. Do not silently expand the limit.

At four requests/sec, 51 calls take roughly 13 seconds of dispatch time before tail latency and dependencies. This is a projection, with a hard cutoff at 18 seconds. A fully warm cache could avoid these calls. Run independent lookups concurrently only after permits, cancellation and rate controls are in place. A serialized provider addition alone could make the planner slower.

**Latency experiment.** Keep one model-backed planning operation. Deduplicate before inference and evaluate three smaller structured selection passes against the current six. Preserve evidence coverage, local review and deterministic gates. Three passes at the observed average 32 s each plus about 27 s for other work and up to 18 s for resolution imply roughly 141 s without overlap. Larger prompts may erase the gain. Compare this against a control, then overlap permitted resolution with later selection and bounded known-page checks. Stream acknowledgment, phase and coverage counts. Only display a bookable recommendation or cost once validated. Preserve previously accepted versions on interruptions. Add sanitized elapsed timers for search, token counts, model queue, parsing, scheduling, verification and provider failure, without retaining raw prompts or travel data. Count the day review within the twelve-call ledger even on retries.

## Targets, rollout and approvals

| Proposed measure | Assessment and acceptance test |
|---|---|
| 100% identifiable establishments, zero scheduled articles | Keep as release gates. Require a named identity and review evidence. Count an unresolved listing as a failure. Track public areas and experiences with meeting points separately. An empty plan cannot pass. |
| ≥95% correct location coverage | Stretch target. At 16 physical stops this requires 16 correct matches. Report approximate matches separately. Human-check name, branch, city and location against independent evidence, including parent/child areas. Track wrong pins as failures, even when a provider returns a high score. |
| ≥90% direct links, zero known broken | At least 15 of 16. Track verified official sites, direct listings and verified map features separately and as a deduplicated union. Report blocked and unchecked pages. No generic URLs or map searches as verified destinations. |
| ≥90% supported prices | At least 15 of 16. Unlikely from a POI service alone. Break out verified, published, comparable, partial and unknown costs. Free requires explicit evidence. Report complete-meal coverage separately. A main alone cannot count as a complete meal. |
| Zero known explicit-cap violations | Mandatory. Test person/party, category/day/trip, free items, currency, uncertain fees and upper bounds. Unknown or incomplete costs cannot certify a capped plan. Revalidate edits and exports. This qualitative baseline provides no proof of hard-cap compliance. |
| Meaningful latency improvement | Proposed warm median ≤150 s and at least 30% faster than matched controls. Track cold runs, p95, deadline failures, time to first useful progress, browser acknowledgment ≤1 s, map time and readiness separately. Do not claim a percentile from one sample. Keep the 300 s end-to-end ceiling. |

Use all scheduled stops as a conservative denominator alongside eligible subsets with written exclusions. Keep unresolved, unknown, blocked, ambiguous and failed records visible, including consent declines. Report requests fulfilled, gaps by day, missed meals, drops, trip failures and replacements so shorter itineraries cannot inflate success. Freeze inputs before testing. Keep both exact same-candidate comparisons and independent fresh runs. No changing targets after seeing results.

### Approval boundary

The following are proposed revisions only. Existing approvals remain in place.

- [Requirements](../../../inception/requirements/requirements.md) FR-03/04, FR-06, FR-10/11, FR-15, FR-23/24 and [technical environment](../../../../tech-env.md) ADR4 specify bounded Tavily discovery, Leaflet/OSM and Nominatim. Approve an ADR4 addendum for optional Geoapify known-venue verification, pre-scheduling data sharing, an independent lookup budget and user-facing attribution. Confirm the boundary between discovery and identity resolution. Preserve ADR5 weather, local Qwen, current acceptance and free-access decisions.
- [Application design](../../../inception/application-design/application-design.md) and [functional rules](../functional-design/business-rules.md) place orchestration in C03, discovery in C05, validation in C07, geography in C12 and persistence in C14. Amend the entity contract, snapshot behavior and current five-place explicit-operation rule for this provider only. Document consent, private overrides, deletion, stale evidence, fallback and attribution for maps and exports.
- [Tech stack](../nfr-requirements/tech-stack-decisions.md), [NFR requirements](../nfr-requirements/nfr-requirements.md), [NFR design](../nfr-design/nfr-design-patterns.md) and [infrastructure](../infrastructure-design/infrastructure-design.md) require a reviewed provider, bounded host/key handling, privacy, cache policy, failure tests and measured laptop performance. Reopen DEF-07/10/11 for evidence and DEF-15 for the new provider budget. Keep current model, response, search, retry and overall ceilings. No architectural approval can be inferred from this report.

### Delivery plan after approval

1. Confirm free/no-card enrollment, host allowlist, terms, export attribution, retention and consent text. Reverify the Git bundle. Freeze a redacted test corpus and baseline metrics. Use isolated test profiles.
2. Implement optional typed adapter and provenance contract behind a default-off switch. Compare identities in shadow mode without changing rankings or saved trips. Validate ambiguity, partial data, category and address mismatch, concurrent quotas, duplicate aliases, 429, missing key, outages, malformed data and cancellation. Fail back to the current resolver only within its existing consent and limits.
3. Only after review, incorporate the verified record into ranking, scheduling and projections. Test consistent stop IDs for chat replacement, movement, undo, reopening, edits and calendar UID/sequence. Verify map, legs, time zones, weather, budgets and export links together. Run authentication, session isolation, deletion, voice upload, continuous microphone and typed-chat tests. Check keyboard, zoom and attribution in desktop Chrome and Safari. Run the entire regression and property suite with deterministic seeds. The prior 184-test checkpoint is historical, not evidence for an unbuilt adapter.
4. Retest Amsterdam and Rome as supplemental cases. Retain the ten approved New York/London/Paris cases (4/3/3), all six teammates and the independent setup check. Measure repeated cold/warm controls on the M3/8 GB laptop, including ten-day and lodging variants. Report failure denominators, quality, privacy and cost. Seek rollout approval only after reviewing outcomes. Rollback disables the adapter and reads previous snapshots. No Figma work in this checkpoint.
