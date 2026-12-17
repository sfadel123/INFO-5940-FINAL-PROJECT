# U01 team evaluation run sheet

Use the exact [ten approved fixtures](../../../inception/application-design/application-design.md#8-ten-revised-synthetic-evaluation-inputs). Resolve dates in each destination's time zone using the round start and the approved offsets. Run all ten cases against one build. Record a case as complete only after exercising the approved interaction and reviewing the result. Record failures and cases without an accepted itinerary separately. The team collects evaluation responses separately via Google Form. This sheet contains no ratings or completion counts. Keep responses private. Reconcile sanitized totals with the ten fixtures and FR-18/19 before reporting outcomes.

## Current instructions · 16 December 2026

Use [the amended scope](../../../inception/requirements/requirements.md#8090-scope-decision--16-december-2026). FR-20 permits guest sessions. Verified accounts and profiles are optional. Retain all ten fixtures and report deferred weather and nearby features separately. Do not count them as successes or silently change denominators. No new paid evaluation is authorized.

Each teammate should run the application. One teammate should install from the README in a fresh environment. Record the commit, OS, browser and version, desktop and narrow widths, zoom, keyboard focus, labels, contrast, microphone result and typed fallback. Record actual outcomes and gaps privately and share only sanitized evidence. Keep test ratings separate from scripted checks.

## Historical readiness snapshot

The earlier plan required verified accounts and profiles. The current build has a local session, chat confirmation, mode and currency inputs, and a browser-dependent editable voice draft. Those features establish development readiness only. The table lists additional case-specific gaps.

| Fixture | City | Required mode and currency | Case-specific coverage to verify | Current readiness |
| --- | --- | --- | --- | --- |
| F01 | New York City | Hidden gems, USD | One typed reply and unknown lodging cost | Booked lodging anchor is unavailable. Quiet pace is collected as a venue preference |
| F02 | New York City | Mixed, USD | Editable voice, strict vegetarian and hotel comparison | Strict diet and separate hotel itineraries are unavailable. Voice needs a browser run |
| F03 | New York City | Iconic, EUR | Arrival/departure and room/night price basis | Schedule boundaries and lodging basis are not applied |
| F04 | New York City | Hidden gems, GBP | Ten-day cap and out-of-range weather | Free-time scheduling is unavailable. Variant quota needs live verification |
| F05 | London | Hidden gems, GBP | Typed fallback after microphone denial and map failure | Booked anchor is unavailable. Denial and map failure need browser verification |
| F06 | London | Mixed, USD | Strict step-free and date-specific evidence | Strict step-free admission and dated evidence remain incomplete |
| F07 | London | Iconic, EUR | Locked activity and revision elsewhere | Activity locking is unavailable |
| F08 | Paris | Hidden gems, EUR | Low budget, cached nearby and manual location | Manual location and booked anchor are unavailable |
| F09 | Paris | Mixed, USD | Strict vegetarian, original-language evidence, HTML and ICS | Strict diet, source-language queries and separate hotel itineraries remain incomplete |
| F10 | Paris | Iconic, GBP | Party totals and booked item protection | Booked activity protection is unavailable |

## Recording a round

Keep fixture observations local and omit addresses, email, account identifiers and free text from the anonymous export. The evaluator reviews the final accepted version, records their own latest ratings, and notes the actual revision-intent count. Run the source checker once before publication so outcomes follow the final displayed order and duplicate links reuse the same observation. Failed and unavailable sources stay in the source-coverage denominator. Zero denominators are N/A. A round with fewer than ten completed cases is incomplete.

The local evaluation CLI accepts the reviewed snapshot as JSON on standard input. Use `--check-links` to observe HTTPS source availability and publish using those outcomes. Run `--summary` on the local anonymous file for KPI numerators and denominators. Use `--publish-pending` if publication was interrupted. Use `--clear-anonymous` after the final demo under the team's retention decision. Do not commit private evaluation input, anonymous output, or the runtime database.
