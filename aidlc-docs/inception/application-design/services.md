# Application Services and Orchestration

Status: DA1=A approved these revised service flows at 2026-12-10T18:41:59Z. These are high-level internal use cases in one local app, not implemented algorithms or executed tests. Construction remains on hold.

## Common execution boundary

C01 validates request structure; C10 establishes authenticated identity; the target service/repository verifies owner, trip and current session at access time. C03 coordinates trip use cases with request_id/expected_version, a serialized mutation boundary and the remaining operation budget. Model/browser proposals cannot change this order.

Reserve discovery attempts durably before calling C05. Record successful evidence/actual consumed attempts independently of acceptance. Validate candidates, time, mode, costs, source ownership and protected differences before committing selected state. A failed proposal leaves accepted content intact and never refunds consumed external attempts. Short storage transactions surround state changes; detailed locking/recovery belongs to DEF-04.

## Service catalog

### S01 — Register, verify and authenticate

**Components:** C01, C10, C08, C14. **Stories:** US-18, US-19.

1. Accept signup credentials through C10 only; validate required account information and protect password/challenge material.
2. Request actual delivery through the selected planned Gmail SMTP/TLS route within reviewed controls. Delivery failure remains visible; no simulated code delivery counts as success.
3. Check the entered code under the later expiry/attempt policy; grant verified account state only for a valid challenge.
4. Authenticate a verified owner and create a random temporary session. Subsequent resource access still checks ownership.
5. Sign-out, expiry, deletion or restart invalidates the relevant temporary access. Saved trip recovery requires reauthorization.

Gmail account permission/authentication setup and real delivery are still unverified. No social login, purchased domain, extra account role or outbound message is created during this design stage.

### S02 — Maintain reusable profile

**Components:** C01, C11, C02, C14; C03 for current-trip consequences. **Stories:** US-20, US-11.

Validate required name/account fields, birthday, one-to-five interests and diet/accessibility responses, allowing the approved none/prefer-not-to-share values. Keep optional gender, dislikes and perfect-day description absent when omitted; retain approved categories including Other. Separate credentials from reusable preferences. Save only owner-authorized values.

A settings/chat edit asks whether it affects future trips or also the current trip. Future-only updates do not mutate accepted trip preferences. Current-trip effects enter S07 preview/confirmation. The app does not infer new dietary/accessibility facts from demographics.

### S03 — Adaptive text or spoken interview

**Components:** C01, C03, C02, C04, C08, C11, C14. **Stories:** US-01, US-02, US-21.

Load minimal relevant profile/history context. C04 extracts multiple facts and proposes a focused follow-up; C02 distinguishes actual statements, tentative inference, strict/flexible constraints and current/lasting scope. Skip already supplied facts. After required information is valid, allow at most three additional optional clarification turns; required corrections/conflicts still need resolution. Present a readable summary for explicit correction/confirmation.

For example, a traveler can supply dates, a quiet pace and gallery interests together; the next question addresses a remaining constraint instead of asking those three questions again. This is an illustrative conversation, not a recorded team answer or model test.

English speech is an optional input/output path around the same conversation. Show notice of possible external recognition processing and microphone controls, display correctable recognized text, and retain full typing when support/permission fails. Keep raw audio out of app persistence. Exact microphone/listening limits and tested browser/device coverage remain DEF-09.

### S04 — Discover, verify, assess and draft variants

**Components:** C03, C04, C05, C06, C07, C08, C12, C14. **Stories:** US-22, US-03, US-23, US-04, US-07, US-41, US-24, US-25, US-05, US-06.

1. Require confirmed valid trip facts and budget comparability. Reuse an authorized fresh pinned ECB snapshot or follow the reviewed correction/refresh path; unavailable budget conversion pauses the operation.
2. Obtain the separate system baseline once if not already successfully saved for this trip. It returns up to ten evidenced results. Failed/empty usable baseline stops the attempt; later bounded retry cannot pretend the empty list proves locality.
3. Have C04 propose specific interest/neighborhood/language queries; Python validates necessary disclosure and allowed purpose. Reserve each discovery attempt against min(2 × days, 10), with up to five results. Lodging, food, variants, nearby requests, revisions, language changes and retries share this ledger.
4. Register retrieved source records to this owner/trip/session. Use bounded legitimate known-source verification for consequential claims; no autonomous crawling or hidden discovery.
5. Separate claim evidence and uncertainty. Reject unsupported essential dietary/accessibility requirements or event occurrences, and preserve original-language sources with English explanations. Python checks source/excerpt linkage; it does not prove every real-world assertion.
6. Assess the seven factors and produce an explainable 0–100 heuristic under later reviewed weights/missing-evidence rules. Hard constraints override ranking. Hidden gems allows at most one baseline overlap and requires local evidence for other activities; Mixed/Iconic allow multiple suitable baseline activities without a fixed mix.
7. With booked lodging, use the labeled supplied anchor for one plan. Otherwise produce up to three sourced hotel-based variants from shared evidence; fewer is honest. Each variant has its own costs/schedule; never sum mutually exclusive alternatives.
8. Draft and validate two-to-four distinct activities per day as a target, separately typed dining/lodging, positive durations, local time/known hours, 9–22 window, 30-minute buffers and supplied arrival/bookings/pace constraints. Explain fewer or zero valid activities and suggest broadening interests.
9. Return server-held candidate variants for selection, with costs, citations, fit and uncertainty. Present weather/maps as information with their own unavailable states; failure cannot silently change accepted content.

The existing 300-second/twelve-model-call generation cap applies to the whole operation, not to each variant. Verification/geocoding/weather require finite additional call/cache limits before implementation. No feasibility or live-result quality is claimed.

### S05 — Select one accepted plan

**Components:** C01, C03, C07, C08, C14. **Stories:** US-24, US-05, US-07.

Show source-backed hotel/itinerary alternatives and honest shortages. The user selects one current server-held variant. Recheck ownership, base version, confirmed constraints, evidence and validity; commit one selected snapshot. Save selected citations/preferences and required shared baseline/rate/quota/control state. Unselected variants are not accepted trips, combined budgets or additional KPI cases; detailed transient retention is DEF-04.

### S06 — Rate, lock, complete or mark a booking

**Components:** C03, C07, C11, C14. **Stories:** US-08, US-30, US-31, US-36.

Persist one-to-five stars, explicit lock controls, completion and traveler-reported booking state as separate concepts. A rating/favorite alone neither changes an itinerary nor toggles a lock. Four/five stars mean approval only in the KPI calculation. A booking checkbox is not a reservation made by the app.

Source/booking links lead to external pages; the app has no payment, transfer, booking or cancellation capability. Unlocking removes app protection only and does not cancel a real reservation or approve a replacement.

### S07 — Preview and confirm protected changes

**Components:** C03, C02, C04–C08, C11, C14. **Stories:** US-09, US-10, US-11, US-30, US-41.

Record each actual revision request for later complete accounting, including failed/rejected requests under the later precise event policy. Identify only the requested targets/preferences; preserve unaffected and completed/booked/locked items unless explicitly unlocked. Use valid cached evidence first and only remaining shared discovery if necessary. Ordinary revisions reuse the baseline and the same valid pinned rates.

Produce a difference preview against the accepted base version. The accepted plan remains unchanged on decline, missing replacement, invalid evidence, timeout or stale version. Confirmation rechecks current ownership/protections/version and constraints, then commits atomically. An unmatched item stays visible with an explanation. Weather, movement, feedback and profile edits cannot accept a revision automatically.

Destination/duration/currency/rate-snapshot changes must pass a consistent reviewed invalidation policy before dependent code. This stage defines that dependency and safe refusal; it does not invent when a changed trip becomes new, silently reuse wrong evidence or reset quota.

### S08 — Create a genuinely new trip

**Components:** C03, C02, C08, C11, C14. **Stories:** US-35, US-01, US-11.

Require explicit new-trip intent and confirmation. Create a new trip context with its own evidence/baseline/allowance and valid intake, retaining old saved history. A reload, retry, cancellation, language change or ordinary revision is not this action. Unconfirmed new-trip requests do not discard the current plan.

### S09 — Map, weather and nearby views

**Components:** C01, C03, C12, C07, C14; C05 only for explicit additional discovery. **Stories:** US-26, US-27, US-28, US-29.

Leaflet/OSM displays the viewed variant or accepted plan, with separate lodging/activity/dining markers and honest coordinate certainty. Known public places may be resolved through bounded Nominatim lookups; keep raw traveler location and private inputs out of those requests. Reuse cached coordinates; whole-app provider limits apply across team laptops.

Open-Meteo weather displays source/time and supported dates with Celsius/Fahrenheit; unavailable/out-of-horizon means unavailable. It does not change the plan.

With page-open permission, nearby movement filters/reorders existing candidates within an adjustable radius initially ten miles. No new discovery occurs automatically and no location history is saved. Offer manual location input with the same privacy boundary. An explicit more-results action may spend remaining shared discovery attempts; inclusion in the accepted itinerary still uses S07.

No route optimization, guaranteed journey time, live transport disruption or background tracking is introduced. If coordinates/maps fail, readable itinerary/source locations remain.

### S10 — Export HTML or calendar file

**Components:** C03, C07, C13; C01 delivers the download. **Stories:** US-32, US-33, US-34.

Build an explicit sanitized projection from one owner-authorized accepted version. Remove private profile/feedback, credentials, account/session authority and unsafe embedded content. Static HTML can reuse the website's visual style with permitted embedded assets; it contains readable itinerary/cost/uncertainty/source information and no active scripts. Interactive chat, editing and live map behavior are not embedded in the snapshot.

Calendar export uses .ics with destination time-zone context, useful details and source links. Each accepted change can produce a new download; previously imported calendars are not synchronized. Exact event identity/time-zone encoding and duplicate-import/client behavior remain DEF-13.

The organizer sends files outside the app. Recipients receive no edit permissions or app account access. App deletion revokes app-controlled access/data; downloaded/sent copies cannot be remotely erased. No public share-link server or calendar OAuth is introduced.

### S11 — Favorites, feedback, history and recap

**Components:** C11, C02, C14; C03 when context affects a trip. **Stories:** US-36, US-37, US-38, US-39.

Save selected owner-specific favorites, stars and free-text post-trip feedback separately from anonymous metrics. Use only relevant history as correctable context and confirm inferred preferences; no model-weight training or automatic trip change. History retains original provenance with current-availability caveats.

Monthly/yearly recaps derive from available saved history, show honest empty periods and label any synthetic demonstration history. Exact period/time-zone/count rules remain DEF-13; fictional historical travel is not claimed as real evaluation data.

### S12 — Team evaluation and KPI export

**Components:** C03, C09, C05, C14. **Stories:** US-15, US-16, US-08.

A deliberate local team evaluation action uses the ten synthetic inputs, actual observed ratings and the final accepted itinerary once. Unselected variants and replaced activities are excluded from final activity metrics; latest stars apply, and all actual revision requests remain accounted for under DEF-14. Keep failures separate and empty denominators N/A.

C09 requests bounded safe link-load checks and projects only the approved anonymous fields. No name, email, account/session ID, destination/date/budget, source text/URL, free feedback or raw chat/audio/location enters ratings.jsonl. Do not persist a crosswalk from anonymous itinerary IDs back to traveler profiles. Exact crash-safe publication/finalization and revision-event rules remain DEF-14; they must preserve final-once metrics without adding an identifying log.

The source-coverage target is link availability, not factual correctness. No ratings/KPIs are produced by this design package.

### S13 — Delete account or clean up the demo

**Components:** C10, C08, C14, with C09 evaluation cleanup and C11/C03 owner views invalidated. **Stories:** US-40, US-17.

Authenticate the account owner and obtain the required deletion confirmation; revoke access and remove retained owner profiles/trips/citations/feedback/favorites/ratings/receipts. Reject cross-owner requests and late/stale commits from deleted accounts. Invalidate temporary sessions/proposals; cached browser references cannot resurrect records.

After the final demo, the team deletes all demo application data and the anonymous ratings file using a later reviewed procedure. Include relevant app-owned database/journal/export/cache files and configuration secrets as appropriate; do not wipe unrelated teammate work. Cleanup checks report actual results. Downloaded copies outside app control are explicitly outside remote revocation.

### S14 — Recovery, concurrency and honest failures

**Components:** C01, C03, C08, C10, C14 and affected adapters. **Stories:** US-12, US-13; applies to every mutation.

On reload/restart, reauthenticate as required and load authoritative saved trip/evidence/quota; temporary memory never restores itself from browser claims. Repeated identical request IDs cannot duplicate changes or outbound attempts; conflicting payloads/stale versions cannot overwrite newer accepted content. Pending operations must recheck account/trip/version before commit.

Model calls retain 120 seconds; search/rate calls retain 30 seconds; generation/update retains 300 seconds and twelve model calls including retries. One automatic retry for ordinary model/discovery failures remains inside remaining bounds; failed discovery attempts consume allowance. Cancellation stops further scheduled work and preserves spent quota. Bounded baseline retry behavior does not create a loop.

New email, verification, geocoding, weather, voice and link-fetch limits must be settled at DEF-08/09/10/11/15 before their code. If the expanded workload proves infeasible, return concrete changes for team review rather than silently relaxing limits or omitting features.

## Detailed design boundary

These flows assign all approved product outcomes to concrete responsibilities and interfaces. Functional Design will resolve exact pricing/occupancy, changed-trip invalidation, event/revision accounting, scoring weights and export/recap algorithms. NFR stages resolve authentication, provider limits, storage protection, dependency versions and real feasibility. No unresolved detail is permission to guess during Code Generation.

## December 15, 2026 · Optional inference pilot

Only the designated backend may send allowlisted synthetic payloads to the Responses API. Tavily remains independent. Preserve admission and ownership before dispatch and validate before preview.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../../construction/U01/nfr-design/8091-planning-refactor.md) · Implementation pending.

Use one conversation service across intake, questions, preview and saved revisions. Existing endpoints can translate transport formats but cannot choose intent. Use shared authorized geographic and cost projections before selection and after save. No new external service or deployment.
