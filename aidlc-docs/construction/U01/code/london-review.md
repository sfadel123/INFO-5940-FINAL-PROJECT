# London review | U01 Step 8, Increments 3 and 4

**December 14, 2026 · Verification open.** The team authorized corrections only. No acceptance, stage transition, or Increment 5 approval has occurred.

## What we measured

The saved London preview matches February 2–4, 2027, three students, booked accommodation, sightseeing, markets, art and museums. It recorded 154.34 seconds, seven search attempts, six selection calls and two web checks. That time belongs to the earlier build. The team reported zero of fourteen stops on the map and all expenses unknown.

**Controlled replay.** The earlier fourteen scheduled rows were reused as the candidate pool with their saved research, the original preferences, no new rates, and the revised local layout, description and price functions. There were no new searches, model calls or live geographic responses. This isolates scheduling changes. It cannot test new candidate discovery, Qwen quality or the rendered application. No private trip database or raw source captures are included.

## Original stops and corrected replay

The original persisted plan had no assigned coordinates or venue addresses for any stop. It had zero planning ranges and only one nonempty price quote, the Tower line. Every original stop therefore reached the old price display path as unknown. Actual browser values after correction remain unverified. Numbers below refer to the original saved order.

**Geography key.** A, B and C identify the revised request groups using a controlled provider returning no matches. These rows were eligible but received no coordinates in that simulation. Excluded rows failed the public URL check because the source used a query string. The historical server did not persist provider attempts or individual rejection reasons. Original network delivery, results and marker rendering for each row are unknown.

| # | Saved stop | Map | Price evidence and reason | Revised pricing output |
|---|---|---|---|---|
| 1 | Borough Market Food Tour | Excluded | Tour heading without a usable ticket amount | Unknown |
| 2 | Tate Britain | A | Guide distinguishes permanent collection from £18–25 exhibitions. No verified general ticket amount | Unknown |
| 3 | Cafe Metro Express | A | £7–9 wraps describe items, not a full meal | Unknown |
| 4 | British Museum | A | Free-entry claim from a roundup, no official confirmation in the bound record | Unknown |
| 5 | South Bank and Borough Market | A | No priced standalone component | Overlap removed |
| 6 | C & R Cafe Restaurant | B | Approximate £14.50 mains do not establish meal total | Unknown |
| 7 | Tower of London | B | Parser rejected the combined adult, children and family line. Recover the explicit adult rate only | GBP 29.90 per adult, GBP 89.70 for three |
| 8 | Kenwood House | B | Guide mentions free entry without official confirmation | Unknown |
| 9 | Cafe Mondo | B | £11 sandwich in a multi-venue fragment is not a complete meal | Unknown |
| 10 | Natural History Museum | B | Bound heading lacks a usable general ticket quote | Unknown |
| 11 | Borough Market | Excluded | No admission evidence | Overlap removed |
| 12 | Indian YMCA Restaurant | C | £4.50–9.50 dishes do not price a meal | Unknown |
| 13 | Jack The Ripper Tour | C | £14 listing lacks explicit payer basis. Weekday departure time is usable | Unknown |
| 14 | Roti King | C | Qualitative price language only | Unknown |

**Budget coverage.** Original 0/14. Revised replay 1/12. Adult-rate subtotal only, with eleven unknowns. A guide price is not a guarantee for February 2027. There was no saved ECB snapshot. Native GBP remains available without conversion. The missing amount was already absent before the frontend consumed the data. The old summary could show category totals, whereas the redesigned charts read planning ranges. No evidence supports a claim that every price was lost in rendering. Unverified free claims, single dishes and incomparable menu items stay outside totals. No budget compliance claim is possible.

**Map coverage.** Original reported 0/14. Twelve eligible venue attempts across three controlled actions, two rejected source URLs, two destination fallback attempts, zero real network requests. A separate fixture returns a city center without any venue matches and simulates a weather timeout. Neither test demonstrates live coverage. The earlier and redesigned interfaces share the Leaflet path. It returned before initialization with zero venue matches, even if a city anchor existed. The old full batch could consume every available lookup. The city query also repeated the city name and excluded administrative boundaries. The revised first batch reserves room for a city lookup, returns a separate center, distinguishes pending, unavailable, empty and rejected results, and keeps weather errors from clearing the map. The city center never counts as a venue. Preserve the approved maximum of five public lookups per action and one request per second. A new batch requires another action. Geoapify stays disabled.

## Revised schedule from saved candidates

| Local date | Stops in order | Scheduled time excluding travel and gaps |
|---|---|---|
| Feb 2 | 09:30 Natural History Museum · 12:00 C & R Cafe Restaurant · 13:30 Jack The Ripper Tour · 16:25 Kenwood House · 19:00 Cafe Metro Express | 6 h 55 min |
| Feb 3 | 09:30 Borough Market Food Tour · 15:00 Tower of London · 19:00 Cafe Mondo | 5 h 20 min |
| Feb 4 | 09:30 British Museum · 13:10 Indian YMCA Restaurant · 15:00 Tate Britain · 19:00 Roti King | 6 h 50 min |

The replay uses flexible morning starts because an arrival clock was not supplied. The food tour may cover lunch. Confirm it before relying on it. Day 2 retains a long midday break. Travel feasibility, opening hours, event availability, age eligibility and geographic efficiency still require review. The candidate pool had no separately validated South Bank replacement. The combined visit was removed rather than inventing a new stop.

## Implementation and checks

- Exact-name filtering allowed a market, a food tour and a combined market visit to coexist. Selection instructions now ask Qwen for varied choices and short sourced detail. Scheduling compares named components and checks the final set. This is a heuristic. Different spellings, aliases, requested repeats and novel combinations still need live review.
- Presentation previously fell back to name-based templates. The new path preserves excerpts from a matching listing and distinguishes full-service cues from a café name. The Cafe Metro source described a Moroccan café and wraps. It did not establish a full-service Moroccan restaurant. Several sparse headings still cannot support a rich description.
- Repeated 85-minute estimates came from interpolating visit ranges. The British Museum was also shortened by text introducing the next house museum. Bound the size signal and include sightseeing minutes in the day-load score. A cited weekday departure constrains the tour. The generic visit and museum ranges can still yield 85 minutes.
- The workspace uses a 33% chat column at desktop widths, explicit panel widths, compact cards, day themes, travel gaps, a map resize observer, separate expense exclusions and group-level price data. The Make integration returned a source manifest. The direct resource read failed, so the earlier locally captured Make source and CSS guided these changes. Visual parity is unconfirmed. Only existing matched local assets are used for venue photographs. No new photo service or licenses added.
- Backend checkpoint **d9f09b0** and frontend checkpoint **6015648**. Separate complete local bundles exist outside the tracked tree. The public GitHub main page displayed only the Inception-era files. Remote Git listing and dry-run push failed at DNS resolution. No remote update was made.
- **Automated** — 217 tests passed with one Starlette deprecation warning in 8.83 seconds using local dependencies and Hypothesis seed 5940. JavaScriptCore syntax and shell syntax checks passed. In-process FastAPI requests returned matching CSS and JavaScript revision 35 and established a session. A regression where café categorization dropped district information was caught and fixed during development.
- **Open** — The sandbox denied listening on ports 8040 and 11434. Authenticated Tavily, Qwen, live map coverage, a fresh budget, real generation time, chat revision synchronization, screenshots, computed widths, zoom, mobile and team review remain open. No before/after screenshot or live preview is represented as verified.

## Next verification

Use only the recovered checkout and port 8040. Launch Ollama with qwen3:4b available, then use the local planner launcher with private Tavily credentials. Start a new browser session, submit the original London request, confirm the summary and generate. Record time, per-stop lookup diagnostics and price evidence. Review all days and all three tabs, request a later morning, check synchronized edits and return to the conversation. Capture desktop, narrow and increased-zoom evidence. Keep the previous private data isolated. Obtain personal review before any progression.
