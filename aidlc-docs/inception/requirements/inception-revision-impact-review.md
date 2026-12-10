# Inception Revision — Meeting Notes and Impact Review

- Recorded at: 2026-12-08T15:56:03Z
- Status: Proposed changes received; release scope and conflicting policies await team answers. This is an impact review, not revised requirements approval.
- Source: [Complete meeting notes](inception-revision-meeting-notes.md).
- Next input: [Decision questions RC2–RC13](inception-revision-decision-questions.md).
- Construction remains on hold.

## 1. What the notes establish

The team has supplied a concrete proposed expansion of the Cultural Travel Planner. Treat the notes as requested product changes to analyze through the workflow. Do not infer that every item must ship for the final demo or that the team has approved revised requirements, design, providers or implementation.

Two directions directly develop the instructor's feedback:

- The interview adapts to existing preferences and prior answers, extracts several facts from one response, skips known information, resolves conflicts and trade-offs, separates lasting preferences from trip-specific choices, and asks the traveler to correct a summary before generation.
- Retrieval uses specific neighborhood and local-language queries, discovery sources followed by verification sources, evidence freshness and several ranking criteria.

The proposed profile survey and adaptive interview can serve different purposes: a profile supplies reusable starting information; a trip conversation adapts it to the current situation. The detailed requirements must define what is required, what may be skipped, how inferred preferences are confirmed, and how profile changes affect an existing trip. No inference should silently become a confirmed hard requirement; this is a recommendation for team review.

## 2. Proposal inventory

IDs below are references for prioritization, not approved requirements or units. Each row summarizes the supplied notes; the original text remains available in full.

| ID | Proposed capability | Important details from the notes |
| --- | --- | --- |
| P01 | Adaptive conversational interview | Explicit/implicit preferences, ambiguity, conflicting preferences, strict versus flexible constraints, several facts per answer, skip known information, correctable summary. |
| P02 | Voice interaction | User chooses typing or voice within the chat box; spoken replies versus dictation is not specified. |
| P03 | Account and profile survey | Name, email/username/password and email verification, birthday, gender options, diet, accessibility, up to five interests, dislikes and a perfect-day description. Chat or settings can edit preferences. |
| P04 | Persistent personalization | Distinguish permanent and current-trip preferences; use previous trips, saved activities, ratings and feedback to reduce questions and improve recommendations. |
| P05 | Longer group trips and trip constraints | Up to ten days, arrival/departure, party size/type, existing reservations, must-see places, transport preferences, pace and free time. |
| P06 | Broader budgets and cost sharing | Activity, lodging and food budgets; entered cost for already reserved lodging; spending tier, party totals and splits among friends. |
| P07 | Lodging-aware planning | Plan around booked lodging or recommend hotels; compare itineraries based on different hotel options and geographic radius. |
| P08 | Deliberate discovery and verification | Targeted neighborhood/local-language searches; Google Maps/Places, Reddit, TikTok/Instagram, newspapers, lifestyle publications, Eventbrite/Meetup, official venues, municipalities, tourism boards and independent blogs. |
| P09 | Scoring and information freshness | A 0–100 score using interest fit, local authenticity, budget, geography, source reliability, review quality and uniqueness; freshness appropriate to the claim. Weather and transport disruptions appear in the suggested-verification table, not a defined monitoring feature. |
| P10 | Social photos and videos | Retrieve/scrape media of places from TikTok/Instagram. Exact access, reuse and fallback behavior are unspecified. |
| P11 | Interactive map and geographic preferences | Symbols for lodging/activity types, distance from lodging and transport preferences. Route optimization is not explicitly requested. |
| P12 | Near-me feed | Local posts/media based on current position, default ten-mile radius, adjustable radius and updates as the traveler moves. |
| P13 | Dynamic itinerary changes | Tweaks, changed preferences, and switching an activity with one on the calendar; automation, locks and confirmation behavior are unspecified. |
| P14 | Booking checklist and shared trips | Links to book items, completion checklist, sharing and adding to the itinerary. Whether friends edit or the app transacts is unspecified. |
| P15 | Calendar connection/export | Google Calendar and an export option; one-time export, ongoing updates and two-way synchronization are not distinguished. |
| P16 | Experience ratings and feedback | Per-item reviews, favorites, five-star ratings and open-ended post-trip questions that inform future personalization. |
| P17 | Monthly/yearly recap | A travel wrapped feature, requiring an agreed history window and a truthful demo when little history exists. |
| P18 | Presentation preferences | Change currency, language and Celsius/Fahrenheit. Supported languages, currency display policy and the source/purpose of temperature data are unspecified. |

The profile's complete lists and every example are preserved in the source snapshot; they are not reduced to this inventory for later requirements work.

## 3. Conflicts with the approved baseline

| Area | Approved baseline | Proposed change / decision needed |
| --- | --- | --- |
| Identity and storage | No accounts/database; server-memory sessions expire/restart; no persistent traveler profiles | Accounts, verified email, profile/history, favorites and learning require a new persistence/access/retention design. Distinguish reusable profile data from expiring source evidence. |
| Trip and budget scope | One traveler, one city, up to five days, whole-trip activity tickets/fees only | Ten-day parties, food/lodging budgets and splits change FR-01/10, US-01/07 and cost/schedule validation. Whole-party versus per-person totals remain unclear. |
| Interview | Up to three additional interest-clarification turns after required fields | Richer adaptive interviews need required/optional fields, conflict handling and a reviewed stopping rule. A skipped required field cannot be silently invented. |
| Recommendation style | At most one top-ten baseline attraction; all others meet cited local criteria | Iconic, hidden-gem and mixed modes may conflict with that hard limit and the existing 70% local-discovery target. |
| Search resources | Tavily; shared min(2 * days, 10) activity attempts, five results each, separate cached baseline | More sources, ten-day trips, verification and near-me refreshes require clear provider roles, bounds, cache/retry semantics and account/cost review. Ten days does not silently raise the existing cap. |
| Media and sources | Social/browser scraping excluded; session-owned evidence required | Media extraction and new providers need an explicit acquisition approach. Discovery leads must still be verified for important claims; a score or social post does not establish date, price or accessibility. |
| Changes and locks | Update only thumbs-down activities; preserve neutral/locked items/preferences; changed preferences require a confirmed new trip | Dynamic changes, profile edits, booked items and calendar replacements need explicit protection and confirmation rules. |
| Geography and device use | Desktop Chrome/Safari; no mobile testing or route optimization; fixed scheduling buffer | Moving near-me feed, maps, lodging radius and transport preferences need a target device/context, permission-denied behavior and clear distinction between distance ranking and route feasibility. |
| External actions | No calendar integration, direct booking/payments or group trips | Calendar writes, sharing/editing, booking links and cost splitting need separate action boundaries. Notes do not clearly request payment processing. |
| Feedback and evaluation | Thumbs plus optional preset reasons; no free text; anonymous ratings file deleted after demo | Five stars, free text and persistent learning require revised product-data handling, KPI definitions and cleanup; historical answers cannot be rewritten. |
| Currency/language/weather | English UI, selected budget currency but USD comparison, pinned ECB rates; no weather feature | Changing display preferences needs supported-language/currency decisions; Fahrenheit/Celsius alone does not define a weather integration. |
| Delivery and architecture | One local modular application, nine components, no implemented planner | The expansion affects most boundaries. It requires revisiting design, units and test scope; additional deployable services or units are not automatically necessary. |

The five-day versus ten-day change is explicit in the notes. We need not ask the team to restate it; its final-demo priority is covered by RC2. Existing safeguards against fabricated activities, unsupported dates and cross-user evidence remain a baseline for review, not a claim that their old session design already supports accounts.

## 4. Affected documents and stages

| Documents / stage | Revision impact after scope clarification |
| --- | --- |
| vision.md, README.md, tech-env.md | Reconcile audience, MVP/future scope, channels, trip/budget rules, storage, integrations, feedback, evaluation, deployment and dependency exclusions. |
| requirements.md | Revisit FR-01–19 and NFR-01–06 where retained features change behavior; add explicit account/profile/media/calendar/location requirements if selected. Preserve old decision traceability. |
| stories.md and personas.md | Revisit current US-01–17, add stories for retained capabilities and consider party organizer/member roles. Do not invent new personas or collaborator permissions. |
| execution-plan.md | Reassess scope, stage depth, external dependencies and verification sequence against the final assignment and December 16 deadline. |
| Application Design | Revisit C01–C09 responsibilities, method contracts, services, dependencies, evidence ownership, persistence and evaluation. Potential new responsibilities include identity, speech, maps/calendar and persistent profiles; no component decomposition is selected yet. |
| Units artifacts | Re-evaluate U01 boundary, module/dependency matrices, story allocation and coverage after the revised design. Do not assume the existing nine modules fit unchanged or that the solution must become microservices. |
| Construction outlook | Define relevant functional/NFR/infrastructure work and tests after the revised Inception gates. No code-generation plan or implementation is authorized now. |

All affected requirements/stories/design contracts will be loaded in full before revising those artifacts. The current dependency and story-map review identifies impact, not a completed revised architecture.

## 5. Completeness assessment

| Area | Clear direction | Still needed |
| --- | --- | --- |
| Functional | Interview, profile, broader trip planning, discovery, map/calendar/media, feedback/history proposals | MVP versus future scope; precise transitions, edit rights and action boundaries. |
| Non-functional | Existing local model/application baseline; new identity, media, speech and location needs | Device/platform target; storage/retention; access controls; latency/resource budgets; provider accounts/cost constraints. |
| User scenarios | Before-trip planning, during-trip near-me/switching, after-trip feedback and recap | Skipped required information, denied permissions, failed services, unavailable listings, fixed bookings, conflicting group choices and stale history. |
| Business context | Instructor feedback and final class-project deliverables | Relative priorities and team-agreed versus tentative features; no feasibility or delivery guarantee for the entire list. |
| Technical context | Existing Python/Ollama/Tavily/ECB design; named candidate sources | Real supported access, provider credentials/configuration, geography and language handling, persistent source provenance, calendar direction. |
| Quality attributes | Original test/accessibility/reliability commitments | Expanded test scenarios, anonymous evaluation with new ratings/modes, data cleanup and a reproducible demonstration. |

This warrants substantive revisions to Requirements and User Stories, then review of Workflow Planning, Application Design and Units. Initial requirements depth stays Standard pending scope selection; no destructive restart or new approval is inferred.

## 6. Limited external-access findings

Read-only documentation checks inform the questions; they do not prove account eligibility or a working integration.

- TikTok's Display API documents creator-profile/video display with user/video permissions. This does not by itself establish a general destination-wide search or scraping service; that is an inference from the documented scope. [TikTok Display API](https://developers.tiktok.com/docs/en/display-api-overview)
- TikTok documents embedded playback for known video URLs; its current Embed Videos page directs new integrations toward Embed Player. An embedding route is an option to evaluate, not evidence that arbitrary video discovery or media download/reuse is available. [TikTok embedding documentation](https://developers.tiktok.com/docs/en/embed-videos)
- Writing Google Calendar events requires an authorized user and write access to the chosen calendar. Exporting a file and connecting an account therefore have different application requirements. No user account was connected or calendar accessed here. [Google Calendar event creation](https://developers.google.com/workspace/calendar/api/guides/create-events)
- Browser geolocation requests user permission and exposes both a current-position operation and updates as position changes. A moving feed still needs a device/context and denied-location fallback decision; browser documentation is not a working mobile/background-location guarantee. [MDN Geolocation API](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation_API)

Instagram access, Google Places entitlement/costs, Reddit/Eventbrite/Meetup access, lodging availability, speech providers and live weather/transport data remain unverified. No service substitution, paid signup, credentials, provider calls, scraped media or new dependency has been introduced.

## 7. Recommendation and decision boundary

Recommended for team consideration: choose a coherent final-demo journey before making every proposal mandatory. Prioritize the adaptive conversation and evidence-backed discovery that address the instructor feedback, then explicitly select supporting capabilities. This recommendation is not a team decision, a guarantee of feasibility or approval to discard any proposal.

The twelve questions RC2–RC13 cover release priorities and the most consequential conflicts. Depending on selected scope, targeted details may still be needed before drafting final requirements: profile field optionality and deletion, permitted languages, voice data handling, hotel-option count, score weights/missing-evidence treatment, search/verification bounds, arrival/departure scheduling, party limits, unknown-price behavior, recap windows and permissions. Do not fabricate those details or proceed past the requirements-answer gate with unresolved material ambiguity.

## 8. Records, extension status and validation boundary

The complete attachment and source hash, actual chat inputs/responses, issued review/questions and subsequent team answers belong in audit.md as visible literal text. Update the revision plan and aidlc-state.md in this interaction.

Security/Resiliency extensions remain disabled under the recorded choices; enforcement is skipped. Project-specific privacy, access, evidence and failure requirements still require revision when scope changes. Existing partial PBT stays enabled; PBT-01–10 implementation/test checks are N/A for this review, with individual rationale retained in the revision plan. No extension opt-in is invented.

Only proposal/intake/review/question and tracking documents are changed now. Approved product documents, original Inception answers, rules and example code are preserved. No application tests, model setup, commit, push, Construction or external-account actions are performed.
