# Trotters · Split evidence and itinerary workspace

December 14, 2026 · Construction U01 Step 8 · Increments 3 and 4 in review

The team authorized implementation in audit event 20261214-split-workspace-approval. This supersedes the earlier hold. No provider, billing, account, model, microphone, conversation prompt, acceptance or search allowance change. No additional phase is approved by this record.

## Controlled comparison

Used the same 14 control sources and frozen Qwen nominations from the [Split investigation](split-research.md) and [source register](split-evidence.md). The comparison uses e4a78a0 and 89fb34c. No new selection inference, web checks or provider requests. One warm-up then 15 calls to candidates_from per version with fixed preferences. Median wall times include candidate extraction and eligibility, excluding I/O. Shared machine timings are indicative.

| Measure | Previous | Revised |
|---|---:|---:|
| Accepted names | 7 | 6 |
| Identifiable restaurant names in those results | 2 | 6 |
| Editorial labels accepted | 4 | 0 |
| Unconfirmed names accepted | 1 | 0 |
| Missed names from the three independently checked low-cost control leads | 3 of 3 | 2 of 3 |
| Recovered Qwen nominations by checking other sources, with automatic extraction disabled | 0 | 2 |
| Venue-specific primary links in control | 0 | 0 |
| Supported complete meal prices in control | 0 | 0 |
| Additional Tavily credits | 0 | 0 |
| Candidate time | 24.48 ms | 55.65 ms |

The previous results contained Villa Spiza and Konoba Kod Joze, plus an uncorroborated Pizzeria To Je To. Counting Joze as a name does not endorse C3's conflicting address. The four other results were The Cheap Local Lunch Nobody Tells You About, Eating well on a budget, Meals and mealtimes in Split and Marenda. The revised result was Villa Spiza and Kantun Paulina (C4), Pizzeria Kaleta (C12 corroborated by C5), Pizzeria Galija, Konoba Matejuška and Figa Food Bar (C2). Individual portions, mains and row prices are not complete bills. No automatic claim about present affordability follows from identity.

The three reference leads in the prior manual six that actually occur in C1–C14 are Kantun Paulina, Bigoli and Pizzeria Skipper. Bigoli and Skipper remain missed. No exhaustive false-negative count is possible from unlabelled fragments. A broader name-only comparison also loses Joze from C3 until independently researched. With only model nominations, association changes Villa Spiza alone to Villa Spiza plus Kantun Paulina and Pizzeria Kaleta. With all automatic extraction enabled, the same two names are independently found. The incremental unique count from reassigning citations alone is zero. There is no double counting.

## Implementation

- Recheck name hypotheses within the same evidence category. Rescore independent mentions, list items, table rows, headings and page titles. Cross-source hypotheses carry only a name and source identifier. Reject price-bearing names and generic labels without business evidence. Keep weak multi-address directory bullets as discovery leads. Exclude clipped and multi-branch address lines from branch binding. Evidence is heuristic and cannot verify every business or opening time.
- Deduplicate selection material, skip low-information pricing sources for selection while retaining evidence for calculations, and prioritize underfilled categories. Reserve up to two unused attempts for trips of three or more days when capacity allows. Use destination language menu terms in supported zones and rerun validation on supplemented results. Keep the separate baseline, shared min(2 × days, 10) discovery allowance, 12 model call ceiling and 300-second deadline. No additional provider. Coverage is estimated before model selection so late rejections can still leave gaps.
- Keep day grouping, map, costs and weather attached to the current draft. Split the chat and itinerary on desktop, stack on smaller screens. Show day filters, collapsible cards, source details, transfer information, confirmed gaps and an editable chat reference. Only verified matching imagery is intended for exact stops, with category icons otherwise. The design uses the supplied Rome hero and a generic travel illustration for other cities. Save remains explicit. Map and weather require separate public lookup consent. Distinguish partial estimates, unpriced items, currencies and group totals. Preserve status, cancel, history and voice controls.

## Live generation and isolation

The original experiment provided a structured profile, not a chat transcript. Reused Split, Croatia, Europe/Zagreb, January 10–12 2027, three budget-conscious study abroad students, booked accommodation and no cuisine restriction. Used the streaming HTTP route through 8050 to the user-restarted 8040 server. No trip accepted or saved. Each run used seven Tavily attempts including baseline, six selection calls and eight page checks. These are application counters, not independently metered account charges. No key was read or persisted in this work.

1. First live generation took 173.15 s. It scheduled Details and a weakly supported directory entry. Directory gating and page-title scope were tightened.
2. Second live generation took 172.26 s. Details disappeared but a guide's priced main-course line was scheduled. Both live drafts handled a later-start chat edit, shifting three mornings. Neither generation passed final quality review.
3. Corrected replay used the second run's 26 sources and prior selections in a temporary database, with actual local qwen3:4b review. It ran in 8.83 s, with zero new searches, selections or live link checks. This is not a fresh generation benchmark. The priced heading was replaced by Pizzeria Galija. The six names have independent business references, listed below for manual review. Current operations, January hours, prices and branch coordinates remain unverified. The replay did not revalidate primary links. The previous live run checked one restaurant link, Konoba More. No complete meal prices were established.

| Date | Lunch | Dinner |
|---|---|---|
| Jan 10 | [Konoba Tinita](https://www.timeout.com/croatia/restaurants/konoba-tinita) | [Figa Food Bar](https://www.timeout.com/croatia/restaurants/figa) |
| Jan 11 | [Konoba Kod Joze](https://smokvina.hr/bookyour/r/kodjoze) | [Konoba More](https://konobamore.com/kontakt/) |
| Jan 12 | [Pizzeria Galija](https://pizzeriagalija.com/reservation/) | [Konoba Matejuška](https://www.falstaff.com/en/restaurants/konoba-matejuska) |

## Regression and handoff

- 213 tests passed with seed 5940. One Starlette test-client deprecation warning. Tests cover cross-source quote isolation, menu and heading rejection, local names, duplicate and price-only sources, closed meal periods, branch ambiguity, price labels, direct page scope and the review photo allowlist.
- Separate cached replays with local Qwen review ran for Rome (38 sources, 17 stops, five restaurants and one meal replacement, four lunches open) and Amsterdam (29 sources, 12 stops, two restaurants, four open meal periods). Coverage is a remaining risk. The prior Rome evidence includes clipped address fragments, now suppressed. No inferred coordinates or replacement prices.
- Browser tests used isolated recorded plans, separate from live HTTP verification. Checked Split day filters and the unpriced state, Amsterdam four of 14 recorded approximate pins, day filtering, marker-to-card navigation, outside-window weather and USD 96.30–98.46 per person versus 288.89–295.39 for three. Checked a recorded Rome 21-stop plan showing 16 priced stops and USD 214.24–311.62 partial estimate, plus a separate five-day forecast replay in Celsius and Fahrenheit without mismatched markers. These older fixtures test rendering only. No new map coverage claim, saved-trip mutation, full mobile pass, microphone capture or team acceptance.
- Both ports served the same workspace JS. Use 8040 directly for bundled photos. The older 8050 bridge shadowed the photo route. Its corrected checkout needs a bridge relaunch to serve photos. The last address-only guard was committed after the last 8040 restart and requires reload there. The menu label correction was already present at that restart. Full fresh post-fix generation and formal team verification are still open.
- Recovery starts at e4a78a0. Key commits are 779b288, a3a3e2c, 7530a6c, dec3bcf and 89fb34c. Restore the chosen bundle into a new folder with git clone -b frontend/trotters-mvp /path/to/after.bundle restored-trotters. Private captures, credentials and databases stay outside Git. No push performed.
