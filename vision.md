# Vision Document

## Executive Summary

Our project is an LLM-powered travel planner that turns personal interests and travel constraints into sourced, feasible itineraries. It helps travelers discover local experiences and, when desired, iconic attractions without doing all the research themselves. A reusable profile and an adaptive typed or spoken conversation establish what matters for this trip. The traveler confirms the agent's understanding, chooses among grounded recommendations and approves changes.

Status: RA1 approved the revised vision baseline at 2026-12-09T21:58:03Z. SA1/WA1 later approved stories/workflow; ADR1–ADR7 approved the design plan and selected routes at 2026-12-09T23:32:55Z. DA1=A approved the generated Application Design and the provider/export refinements below at 2026-12-10T18:41:59Z. UGR1 approves the unit plan; UA1=A approves the generated unit package at 2026-12-10T19:08:08Z. Revised Inception is complete after final consistency checks. No implementation is claimed; Construction remains on hold.

## Business Context

Oftentimes when traveling, users rely on a few key places for recommendations: google, social media, or a travel agent. More recently, however, users have started to rely on LLMs to provide them with recommendations of where to eat or what to do when they are traveling. We have found that these recommendations are very similar, bringing tourists to the same overcrowded places or telling them to engage in activities that may not be what they want to spend their vacation doing. Our agent plans to address the pain point these travelers face by giving customized recommendations and building a catered itinerary based on budget, travel dates, and user preferences.

We are aiming at targeting individuals in their 20s and 30s. These are travelers who are already accustomed to LLMs, likely utilize social media in their travel preparation, and do not have the money to afford a travel agent. They are young and adventurous, hoping to immerse themselves in the local culture without solely going to places coined “tourist attractions.” Ultimately, we aim for this tool to be helpful for any traveler, regardless of age.

| User | Description | Primary Need |
| --- | --- | --- |
| Recent Graduates | Individuals who are traveling and want to explore local activities on a budget | Local recommendations that fit within a certain budget |
| Abroad Students | Living in a new place for the first time, want to go beyond basic tourist attractions | Want recommendations catered to preferences and interests to explore a new city. Wants drop-in activities that help them meet locals, like a run club meetup or a cooking class |
| Cultural Explorers | Individuals seeking local cultural experiences, including hobbies such as pottery and painting and time-limited pop-ups | Recommendations matched to their interests and travel dates, with evidence of local relevance |

The team selected these three traveler personas during User Stories planning (S1 and SC1). The Team Evaluator is a separate project role for the existing evaluation process, not another traveler persona or product account. Hobby activities and pop-ups remain in scope.

### Success measurement

KPIs are measured in team evaluation rounds, not live-user telemetry. Retain ten synthetic traveler profiles across New York City, London and Paris (4/3/3); update the fixtures for the new scope during Application Design. Team ratings and outcomes must be real observations, not fabricated favorable results. Candidate hotel variants are not separate accepted test itineraries.

Use each final accepted itinerary and its latest activity ratings, retaining the full revision-request count. Report generation failures separately and empty denominators as N/A.

| KPI | Definition | Target |
| --- | --- | --- |
| Activity approval | Final activities rated four/five stars divided by rated final activities | At least 70%, across modes |
| Revision rate | Test itineraries with more than two revision requests divided by test itineraries | Under 30% |
| Local discovery | Qualifying local activities divided by all final recommended activities in the reported mode | At least 70% for Hidden gems; report actual Mixed/Iconic results without that target |
| Baseline mix | Baseline overlaps divided by all final recommended activities in the reported mode | Report actual mix; no fixed Mixed/Iconic percentage |
| Source coverage | Final activities whose source link loads automatically divided by all final recommended activities | 100%, across modes |

Keep anonymous random itinerary IDs, activity/revision/baseline counts, link-check results and star ratings in ratings.jsonl. This draft adds attraction mode and qualifying-local count so the chosen mode-specific KPIs can be reproduced. Keep identifying data and free-text feedback out of that export; it remains ignored by Git and deleted after the demo. Source-link loading measures availability, not factual accuracy.

## Full Scope Vision

The product supports planning, in-trip discovery and learning from feedback. Saved profiles/history, group planning, lodging alternatives, maps, voice, calendar-file export and recaps are now part of the team's final-demo scope, subject to the specific boundaries below. Personalization uses saved context and confirmed preferences; automatic model retraining is not promised.

## MVP Features in Scope

### Accounts, profile and adaptive interview

Provide real signup/login and email-code verification through the selected planned Gmail SMTP/TLS route. Sender access is unconfigured and real delivery remains a Construction check. Require name, email/password, birthday, at least one interest, and diet/accessibility responses allowing none/prefer not to share. Support up to five interests. Gender, dislikes and a perfect-day description are optional. Settings and chat can edit preferences; ask whether edits affect future trips only or propose changes to the current trip.

The profile survey supplies reusable starting information. The LLM's trip interview adapts to the answers: extract several facts at once, skip known details, ask focused follow-ups, explain conflicting wishes and distinguish strict constraints from flexible preferences. Inferred pace, mood, social intensity or aesthetic preferences stay proposals until corrected/confirmed. Retain at most three optional interest-clarification turns after required fields are valid; required corrections and unresolved conflicts still need resolution.

Offer English typing or turn-taking English speech, with visible text and a full typing fallback. Browser voice support is documented after testing; no universal-browser promise. Explain possible external audio processing and provide microphone controls. Never store raw recordings in the app. The interface stays English while searches may use relevant destination languages.

### Trip scope, budgets and lodging

Accept a single destination and one to ten inclusive days for solo or group travel. New live trips begin today or later in destination local time; saved trips may become ongoing or historical. Collect party size and relevant arrival/departure, trip type, reservations, must-see activities, transport preferences, spending tier, pace/free time and lodging-radius preferences. Optional omissions are not invented.

Use separate activity-ticket/fee, lodging and food budgets, each per person for the whole trip; derive and show party totals and estimated shares. Flights/local transport remain excluded. Preserve the selected currency (default USD) and compare verified budgets/costs in USD using dated ECB reference data. Label conversion estimates with source/date, retain the trip snapshot and seven-day freshness policy, and pause if the budget cannot convert. Unknown prices or unclear price units are unverified and excluded from verified totals, never treated as free; partial prices do not prove overall budget compliance.

Booked lodging anchors one plan, using the supplied location and labeled entered cost. Otherwise, compare up to three suitable sourced hotel options and an itinerary variant for each, sharing the search allowance and evidence. The traveler selects one accepted plan. Provide fewer options honestly. Dining recommendations respect the stated food budget and constraints; no invented availability or suitability.

### Deliberate discovery and evidence

The model proposes specific interest/neighborhood and relevant local-language queries. Discover through supported non-social sources such as local news, venue/city/community listings, event listings, tourism boards and independent blogs; verify important facts through suitable venue/organizer/official evidence. Named services in the meeting notes are candidates for access review, not automatically selected integrations.

The trip shares min(2 × trip days, 10) discovery searches across generation, hotel alternatives, activities, dining, requested nearby discovery and revisions; each returns up to five results. Retries and extra query languages count. Existing evidence is reused when the allowance is exhausted. Separate source verification, weather/map and other provider calls need explicit bounds during design; they cannot be used to bypass discovery limits.

Run the separate system Tavily baseline search for "top things to do in [destination]" once at generation, returning up to ten results. Cache it for the trip and reuse it for variants/revisions. Stop generation if no usable baseline is available. Python checks overlap by name/URL; the model cites evidence.

An activity is local only when absent from the baseline and supported as independent/not a chain, a time-limited event, or found through a local source. Hidden gems permits at most one baseline attraction; all other activities meet local criteria. Mixed and Iconic permit popular attractions and use qualitative preference ranking, not a fixed percentage. Report actual proportions honestly.

A seven-factor 0–100 heuristic ranks interest fit, local authenticity, budget, geography, source reliability, review quality and uniqueness. Weights and missing-evidence rules need design review; scores never replace evidence or override strict constraints. Preserve original-language links and explain recommendations in English. Unverified translations/claims remain uncertain, with essential unverified candidates omitted.

### Itinerary, schedule, map and weather

Target two to four distinct activities daily, with room for the chosen pace/free time and known arrival/departure limits. Show location, time, duration, cost/uncertainty, source and interest-fit explanation. If too few suitable options exist, report how many were found, suggest broader interests and never invent fillers.

Use destination-local time, no activity overlap, a 30-minute buffer, and the 9 AM–10 PM activity window. Respect known opening hours; otherwise label hours unverified. Source durations when available or label positive activity-based estimates. Time-limited events require evidence of dates during the trip. Preserve fixed reservations and explain conflicts; overnight lodging is not a daytime activity slot. Route optimization is excluded.

Show an interactive Leaflet map using OpenStreetMap tiles, with bounded Nominatim lookups of known public places under its use policy. Display lodging and activity/dining symbols; do not invent coordinates or claim travel-time guarantees. The itinerary stays usable when map data is unavailable. Use the selected Open-Meteo route for sourced current weather/forecasts only for supported dates, with Celsius/Fahrenheit, attribution and source/time; otherwise show unavailable. Access, limits and actual coverage remain unverified. Weather never silently changes a plan. Live transport-disruption monitoring is future scope.

### Nearby results and confirmed changes

Offer a non-social nearby activity/venue list, initially within ten miles with an adjustable radius. With permission, movement while the page is open reorders/filters previously retrieved candidates. A manual-location fallback remains. Additional discovery is deliberate and spends remaining trip searches; movement itself does not. Do not track in the background or retain location history.

Show proposed changes and obtain confirmation. Preserve completed, booked and explicitly locked items unless the traveler unlocks them; preserve unaffected activities/preferences. Unlocking an app item does not cancel an external booking. If a replacement cannot be found, retain the accepted activity and explain the shortfall. Saved history is preserved when starting a confirmed new trip.

### Sharing, booking links, feedback and history

One organizer edits. Friends receive a downloaded static, read-only HTML snapshot with safe trip/source/cost details and styling that can match the website. It excludes private account/profile/feedback data and active scripts. The organizer sends the file independently; already downloaded or shared copies cannot be remotely revoked. The app supplies external booking links, a user-maintained checklist and arithmetic cost shares; it does not book, charge or transfer money. Download a .ics calendar file for import into the traveler's calendar; no calendar-account connection or automatic sync.

Collect one-to-five-star activity ratings, favorites and open-ended post-trip feedback for future personalization. Feedback alone does not replace activities; explicit locks remain separate from star ratings in this draft. Provide monthly/yearly recaps from actual saved history; show empty periods honestly and label any synthetic demo history.

### Data and interface

Retain selected profiles/preferences, trips with citations, favorites, ratings and feedback until account deletion, and wipe all demo application data after the final demo. Keep product stores out of Git. Do not retain raw audio, full chat logs or location history long term. Private product feedback and anonymous evaluation data are separate.

Temporary sessions remain random, backend-authoritative and expiring; restart clears temporary memory, not authorized saved history. The browser supplies a session ID plus authenticated context and holds a display/input copy. Backend checks account/trip/source ownership; reload cannot restore forged evidence or reset quota. SQLite behind storage interfaces is now selected for durable local data; exact schemas, authentication, concurrency and deletion controls remain later design work.

Use a responsive English browser interface with keyboard-operable controls, focus/contrast, text labels and clear progress/errors. Keep ordinary bounded retries and valid prior state on failure. Tested device/browser/voice coverage will be documented, not assumed.

### Planned model

Qwen3 4B (qwen3:4b via Ollama), called with the OpenAI Python client through Ollama's OpenAI-compatible API, remains planned and unverified. Construction must test suitability, tool/structured-output behavior, latency and memory. Qwen3 8B (qwen3:8b) on a higher-memory laptop remains the fallback.

## MVP Features Out of Scope

Social-media scraping/media feeds; direct reservations, payments and transfers; friend editing; calendar account connection/two-way sync; live transport-disruption monitoring; route optimization; multi-city trips; native/background location tracking; public/cloud deployment and containers. A separate personality quiz is not added beyond the selected profile/interview experience.

## Design and Verification Still Required

ADR1–ADR7 select clear internal boundaries, SQLite, planned Gmail SMTP/TLS, Leaflet/OSM/Nominatim, Open-Meteo, static HTML and .ics. The generated design proposes fourteen logical components within one local app; Units review still determines the formal work breakdown. Review authentication/deletion, exact schemas/source recovery, provider access/cache/request limits, scoring/freshness, hotel/party arithmetic, changed-trip invalidation, calendar-import behavior and recap windows at their named detailed design gates. Verify model and live integrations during Construction; no provider account, purchase or successful test is assumed.

The [revised requirements](aidlc-docs/inception/requirements/requirements.md), [Application Design](aidlc-docs/inception/application-design/application-design.md) and [current change review](aidlc-docs/inception/plans/inception-revision-application-design-review.md) trace the actual decisions. Revised stories/workflow are approved; DA1 approves the generated design and UA1 approves the revised unit mapping; revised Inception is complete. Original versions remain historical; see the [completion review and handoff](aidlc-docs/inception/plans/inception-revision-completion-review.md).

## Future Scope

Explore social-media recommendations/media, direct bookings/payment handling, calendar synchronization, collaborative editing and live transport-disruption information through future scope/access reviews. The team also hopes to relax the MVP search constraints later; that does not authorize unlimited usage or bypass provider limits now.

## December 15, 2026 · Optional inference pilot

The team authorized design of a credit-funded comparison to address latency on the reference laptop. Preserve the free local experience and existing traveler goals. Success requires measured speed and grounded recommendations.

[Amended design](aidlc-docs/construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](aidlc-docs/construction/plans/U01-code-generation-plan.md#step-8-amendment)

## Delivery checkpoint · 16 December 2026

The team is prioritizing a usable, personalized, researched itinerary. The [interactive comparison](aidlc-docs/construction/U01/code/interactive-comparison.md) records which features were demonstrated, which fell short and why 8090 was selected for planning. The vision remains the target. This checkpoint does not reduce scope or assert acceptance.

The 16 December 8090 follow-up supports the same vision through editable, distinct recommendations and clearer consent and cost coverage. Reliable live dining, mapping and price coverage remain product goals.

16 December 2026 · The coordinated MVP prioritizes distinct supported visits, editable itineraries and automatic public mapping. The team removed weather from this MVP. Historical comparison configurations retain their earlier scope.


## 8090 scope decision · 16 December 2026

The approved local MVP centers on a traveler describing a trip, confirming the party and priorities, exploring a researched plan, understanding costs and places, revising it conversationally and saving it. GPT should understand the traveler and choose supported recommendations. Python protects facts, feasibility, privacy and transactions. Live testing exposed lost intent and repeats, so a reliable guest journey takes priority over mandatory onboarding, multiple hotel itineraries, nearby tracking, recaps and weather. See the [scope register](aidlc-docs/inception/requirements/requirements.md#8090-scope-decision--16-december-2026) for current targets and deferrals.


## 16 December 2026 · U01 review

The team selected coordinated 8090 as the MVP demonstration path. Keep the local alternative. Weather and device-based nearby discovery are deferred. Requested experiences, venue diversity and reliable editing remain quality obligations. See [current evidence](aidlc-docs/construction/U01/code/gate-review.md).

## U01 submission scope · 16 December 2026

The team retained the guest planning journey while [deferring four improvements](aidlc-docs/construction/plans/U01-scope-review.md) for the deadline. Missing or repeated recommendations, incomplete edits and unmatched places remain visible limitations.

## Formal verification · 16 December 2026

The [formal Build and Test results](aidlc-docs/construction/build-and-test/build-and-test-summary.md) supersede earlier testing status. The team approved the amended implementation. Offline checks and package installation passed with cached dependencies. The team subsequently confirmed the fresh-laptop walkthrough. Live quality remains unverified. The team approved the recorded results and stopped after Build and Test.
