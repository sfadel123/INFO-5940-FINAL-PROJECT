# Contextual day planning

Construction U01 · Step 8 · December 14, 2026 UTC

## Rome replay

Three budget-conscious study abroad students requested museums, Roman culture and a cooking class for January 10–12, 2027. Lodging was arranged. The original preview used 27 saved evidence records. The browser rebuilt the same request with those records and exchange rates, without a fresh Tavily call. The candidate pool includes named listings from the saved text and venues from the original preview. This comparison controls the sources, although it cannot reproduce every original model nomination.

| Local date | Original preview | Browser replay |
| --- | --- | --- |
| Jan 10 | 12:30–13:30 Vulio · 15:00–16:30 Turtle Fountain · 17:00–20:00 Spritz, Fettuccine & Tiramisù cooking class · 20:30–21:45 Giulio Passami L’Olio | 09:30–10:55 Bocca della Verità · 12:30–13:30 Vulio · open afternoon for exploring, rest and travel · 17:00–20:00 same class with optional light bite |
| Jan 11 | 09:30–11:30 Ara Pacis Museum · 12:30–13:15 Forno Campo de’ Fiori · 15:00–16:30 Bioparco di Roma · 19:00–20:15 Trattoria Vecchia Roma | 09:30–12:40 Ara Pacis Museum · 13:10–13:55 Forno Campo de’ Fiori · 15:00–15:15 Turtle Fountain · open time · 19:00–20:15 Trattoria Vecchia Roma |
| Jan 12 | 09:30–11:00 Bocca della Verità · 12:30–13:15 La Nicchia Cafe · 15:00–16:30 Appian Way & Catacombs of San Callisto · 19:00–20:15 Cesare al Pellegrino | 09:30–12:40 Vatican Museums & Sistine Chapel · 13:10–13:55 La Nicchia Cafe · 15:00–16:20 Bioparco di Roma · open time · 19:00–20:15 Cesare al Pellegrino |

The class listing gave the times, a three-hour duration and EUR 60 per person. Dinner is plausible but unconfirmed. The backup café suggestion has no verified venue and creates no charge, marker or event. Saying “Keep a separate dinner” in chat requests restaurant service even with an included meal, subject to space and budget.

| Cost coverage | Original | Replay |
| --- | ---: | ---: |
| Estimated subtotal per person | USD 100.63 | USD 122.27 |
| Estimated subtotal for three | USD 301.88 | USD 366.80 |
| Stops with price evidence including free admission | 5 of 12 | 6 of 11 |
| Unpriced restaurants | 6 | 5 |

The difference comes from replacing an unpriced outing with a EUR 20 museum visit. The original dinner was unpriced. Removing it does not create a measurable saving. Totals use unrounded values. Food costs remain incomplete, lodging is excluded and fares are separate. All opening hours still require confirmation.

## Implementation and constraints

- The prior scheduler filled meals before overflow visits, counted any visit as occupying the morning and used a generic fallback for landmarks. The new scheduler considers experiences before restaurants. Source duration takes precedence over bounded subtype estimates. Category recognition uses the title, scoped text, existing lesson and request signals and bounded model suggestions. A generic visit remains an estimate when evidence is thin, including the 85 minutes at Bocca della Verità.
- Each stop carries characteristics alongside source, fit, area, cost and time fields. Purposes can overlap. Meal coverage distinguishes a listed meal, likely meal, light food, exclusions and unknowns. Timing determines which meal is displaced. Brunch can cover two meals. Lodging breakfast is acknowledged when disclosed. The planner normally searches restaurants for lunch and dinner only.
- The day search uses local bounds, published sessions and hours, pace, interest, effort, recovery, neighboring stops, lunch space and overnight rest. The default visit count is a target, with extra capacity for short visits. Explicit counts remain caps. Long gaps receive open-time guidance. Days without feasible stops are flagged. No booking or route was made.
- Location evidence uses scoped areas or cached exact public coordinates. Walking and other transfers are estimates based on straight-line distance and buffers. Only three stops in this preview had planning location evidence. Actual routes, queues, venue size and current transit conditions remain uncertain. Daylight uses estimated solar times from coordinates, date and time zone. With no coordinates, ordinary outdoor visits use a conservative daytime window and explicit sunset visits are withheld.
- Local Qwen receives the whole chronological draft, preferences, prices and short evidence excerpts in a single structured review, within the existing call and time budgets. Limits are 25 seconds, 400 output tokens, 15,500 bytes of serialized trip data and one possible rebuild. Long drafts and unavailable reviews retain deterministic planning. Only constrained actions may change timing or classification. A trial must preserve matched requests, coverage and activity counts, then pass proposal checks. Prices and evidence stay under application control.
- The first cold review timed out. The compact review completed on the browser run with qwen3:4b. It suggested later dining for a sightseeing stop, which the application discarded. The observed improvements came from deterministic planning. Model findings are advisory and can be wrong.
- The application builds costs, saved views, map queries and exports from scheduled rows. Calendar and HTML notes include meal uncertainty and free time. Saved moves refresh notes and reject duplicate meal coverage. Older saved plans retain their original data.

## Verification

The full suite passed 156 tests with a Starlette test-client deprecation warning. The new scenarios cover the meal types, recovery, pace, short stops, timing, model fallback, overrides, duplicate meals and calendar charges. Run the suite with pytest and Hypothesis seed 5940.

The browser on 8041 showed the three-person summary and revised preview. An isolated copy of this preview was accepted through the application API. The saved calendar contained 11 events with matching titles and UTC start and end times. Both exports carried the optional food note. The map endpoint counted 11 stops. A controlled provider test confirmed that all five lookup names belonged to the scheduled set. The live public provider returned two approximate matches from five attempts, Bocca della Verità and Vulio. Remaining pins and route accuracy are unverified. No changes were made to the original saved trips or external calendars.

Step 8 remains open. This record does not certify full team evaluation, live route verification or a refresh of vendor data.
