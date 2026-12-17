# U01 Step 8 · Reviewing and editing a trip before saving

## Decision and boundaries

FR02 keeps preference confirmation. FR23 permits map review on a candidate. FR13 keeps explicit confirmation for persistence, including revisions. “Accept and save plan” or an explicit chat save commits the visible version. History and calendar export use the accepted version. No revision to final acceptance is needed. Edits to a reopened trip create a separate working copy. The initial generated proposal lives in trip storage. Subsequent unsaved edits use owner, trip and base-version scoped tokens in one process for one hour, subject to a 128-entry cap. Reloading or restarting can lose those edits.

The planner uses existing local Qwen and Tavily discovery. Targeted edits use deterministic language patterns, the original evidence and currency snapshot, and fixed unaffected visits. They can decline unsupported requests. The editor checks conflicts, protects recorded bookings and visited stops, recomputes cost ranges and restores displaced meal coverage when possible. Long breaks can prompt requests for optional afternoon ideas. These suggestions do not establish walking distance.

ADR4 retains an explicit public lookup, up to five venues per request and one Nominatim request per second. Loading enables refresh for the trip within the current page. Weather may reuse a 30-minute cache. Provider failures leave the itinerary usable. The map uses city-qualified names, alternate labels, address hints and unique results. Earlier failures included timeouts, composite titles returning no results, and names shared with stations. Ambiguous matches stay unresolved. No authenticated mapping provider was configured. Discovery can reuse cached coordinates. New public lookup waits for permission.

## Browser evidence from December 14, 2026 UTC

Three students, December 16–20 in Rome, budget-conscious, lodging booked, museums, Roman culture and a cooking class. These dates tested forecast coverage. The authenticated run on 8040 returned 38 fresh sources and 20 stops. Before saving, the browser showed map markers, five forecasts and USD 187.19–262.93 per person for 15 priced stops. Thursday’s Ara Pacis Museum became Mercato Rionale Nuovo Esquilino. Moving the cooking class to Saturday at 17:00 moved Trattoria Vecchia Roma to Wednesday. The meal assumption needs confirmation. Friday’s dinner stayed unchanged because a lower price was unsupported. Reopening version 1 and delaying three mornings left version 1 intact.

| Saved version measure | Observation |
| --- | --- |
| Mapped | 10/20 (50%) after four live batches in the final 8043 build using the saved trip. Markers use chronological numbers, day colors and links. |
| Hours | 0/11 experiences verified by authoritative evidence. Secondary sources supplied usable windows for 6/11 (55%). No restaurant service windows verified. |
| Restaurant prices | 8/9 (89%) comparable estimates, zero verified menus. Bono Bottega Nostrana remained unpriced. |
| Projection | 14/20 stops, USD 172.04–247.78 each or USD 516.11–743.33 for three. Six unknowns preclude a full total. |
| Transfers | 3/15 same-day legs (20%) with approximate walks. No measured routes. One 27-minute estimate left only three minutes for transition. |
| Forecast | 5/5 days from Open-Meteo including temperatures, conditions and precipitation probabilities. |
| Calendar | Rendered accepted version through the application exporter and checked all 20 titles and UTC start and end times. No external insertion. |

An independent application replay with live public requests also reached ten matches. A disk-full error interrupted a temporary result write during retries. The final browser measurement above completed independently. The suite passed 160 tests with one test-client deprecation warning. The authenticated server needs another restart for the final pagination, lookup, routing adapter, lodging and refresh changes. Port 8043 uses saved sources for discovery.

## Open design decisions

Keep Step 8 open. Proposed extension for approval before activating external routing or a second geocoder: select a free provider, review attribution, quotas and retention, obtain permission for sending ordered public coordinates and departure times, and retain unknowns on failure. The optional route interface accepts walking, driving and transit minutes. No remote engine or citywide optimization is enabled. FR29 shows unavailable dates outside the forecast horizon. A historical climate provider would need its own provenance, years and separate display. Seasonal hours, holiday exceptions and last entry depend on parseable evidence. Further work includes authoritative venue and menu research, more reliable fallback matching, broader conversational edits and team evaluation.
