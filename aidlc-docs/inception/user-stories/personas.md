# Traveler Personas and Interaction Roles

Status: Revised personas/stories and review package approved through SA1=A at 2026-12-09T22:29:55Z. The three traveler personas are retained; historical versions and approvals remain in audit.md.

## Basis and limits

These are illustrative planning archetypes grounded in the vision and actual S1/SC1/SP1 decisions, not researched biographies or findings from interviews. No names, ages, incomes, relationship details or research results are invented. Persona scenarios are not the ten evaluation fixtures and do not demonstrate that the product works.

P01 Recent Graduate, P02 Abroad Student and P03 Cultural Explorer remain the complete traveler persona set. SC1 removed Fiancees; group planning does not restore it as a fourth persona. All three can organize solo or group trips. “Organizer” describes a traveler's editing responsibility, not a new demographic persona or account type.

R01 Team Evaluator remains a project role. R02 Read-only Trip Recipient represents the approved sharing interaction; it is not an extra traveler persona, administrator, account tier or friend-editing feature.

Sources: [approved requirements](../requirements/requirements.md), [vision](../../../vision.md), [current approved plan and SP1](../plans/story-generation-plan.md), [historical SC1](../plans/story-planning-clarification-questions.md). The [revision review](../plans/inception-revision-user-stories-review.md) explains changes and records the artifact approval.

## P01 — Recent Graduate

**Source audience:** Recent Graduates in the vision, retained by S1/SC1 and explicitly retained by SP1.

**Goal:** Find cultural experiences that fit interests and available spending, and understand the costs of a solo or group plan.

**Current difficulties:** Generic lists can favor promoted attractions. Incomplete prices, room/night quotes or mixed currencies can make a plan look cheaper than the supported evidence shows. A group total can obscure each traveler's share.

**Relevant needs:** Confirm separate per-person, whole-trip activity, lodging and food budgets; see category totals and arithmetic party splits; compare sourced hotel alternatives without combining their costs; inspect unverified prices and currency estimates; confirm changes without losing accepted choices.

**Illustrative scenario:** The traveler describes a group trip and interests in one reply, compares hotel-based plans and their category costs, accepts one, then requests a less expensive activity and reviews the proposed difference. This is an illustrative journey, not an evaluation result.

**Constraints:** One destination, one to ten inclusive days and a positive party size. Flights/local transport are outside the three category budgets. Unknown prices are not free, and partial verified totals cannot prove complete affordability. Only the organizer edits; splitting displayed costs does not transfer money.

**Success signals for later review:** The traveler can explain the category and party totals, recognize incomplete evidence, and accept a targeted change while unaffected and protected items stay intact.

## P02 — Abroad Student

**Source audience:** Abroad Students in the vision, retained by S1/SC1/SP1.

**Goal:** Explore the destination through interest-matched experiences and repeat visits, including sourced classes or events that may offer chances to meet locals.

**Current difficulties:** Tourist lists can miss neighborhood experiences; an event page may lack an occurrence during the trip. Re-entering preferences wastes effort, and moving around the city can make cached nearby suggestions less relevant.

**Relevant needs:** Reuse a verified account/profile and relevant saved history, correct inferred preferences, view sourced event dates and feasible local-time schedules, filter nearby candidates while the page is open and retain manual-location/typing fallbacks.

**Illustrative scenario:** The student starts from saved interests, confirms a short trip, checks a local class's dates and later uses the near-me list. Movement reorders existing candidates; discovering new ones requires a deliberate request within the shared allowance.

**Constraints:** Living abroad does not remove the ten-day trip limit or create background tracking. Saved ongoing/historical trips remain usable. Meeting people is a motivation, not a promised outcome or a social-network feature.

**Success signals for later review:** The conversation avoids asking again for known facts, uncertainty stays visible, and the student can resume saved work without a quota reset or loss of source ownership.

## P03 — Cultural Explorer

**Source audience:** The team's custom S1 label, retained by SC1/SP1; incorporates the vision's hobby, local-culture and pop-up motivations.

**Goal:** Discover experiences that connect personal interests with a chosen balance of local and iconic attractions.

**Current difficulties:** Broad interests can yield generic lists. Absence from a popular list alone does not prove locality, and a persuasive score or translated description may hide weak evidence.

**Relevant needs:** Describe a perfect day, correct inferred pace or interests, select Hidden gems/Mixed/Iconic, inspect original source links with English explanations, distinguish evidence from estimates, save favorites and give ratings/post-trip feedback for future personalization.

**Illustrative scenario:** The traveler chooses Hidden gems, clarifies an interest in pottery, reviews a sourced class and its local evidence, then favorites a useful activity and explicitly requests a swap for another. Rating or favoriting alone does not change the plan.

**Constraints:** Hidden gems allows at most one baseline overlap; the other activities need local evidence. Mixed/Iconic use qualitative ranking and actual reported proportions rather than a fixed numerical mix. Dated events must occur during the trip; essential unsupported claims cannot be invented to fill the plan.

**Success signals for later review:** The recommendations reflect confirmed preferences, explain locality and fit honestly, show fewer results when needed, and preserve confirmed choices during revisions.

## R01 — Team Evaluator (project role)

**Source:** FR-18/19 and the retained S1 choice; not a fourth traveler persona or an app administration feature.

**Goal:** Evaluate the actual product consistently while keeping anonymous metrics separate from private product data.

**Current difficulties:** Candidate hotel variants, replaced activities and repeated ratings can inflate counts. Applying the Hidden-gems target to all modes misstates results. Link loading does not prove factual accuracy.

**Relevant needs:** Use ten synthetic inputs across New York City/London/Paris (4/3/3), obtain actual team ratings, count final accepted itineraries once, retain revision attempts, report failures/N/A and mode-specific locality, and delete evaluation/demo data after the final demo.

**Constraints:** The revised fixture content and precise revision-event definition remain DEF-01/14. Only the FR-18 anonymous allowlist is exported; private free-text feedback, account/session identifiers and traveler details stay out. The role needs no new dashboard, special product account type or live-user telemetry. Team members may use the normal account/traveler flow when exercising test inputs.

**Success signals for later review:** Counts are reproducible from permitted records, all uncertainty/failures are visible, and no rating, passing test, achieved KPI or working integration is fabricated.

## R02 — Read-only Trip Recipient (interaction role)

**Source:** FR-25 and the representation approved in SP1; not a new demographic persona or authentication design.

**Goal:** Understand the organizer's shared travel plan and relevant estimated costs.

**Current difficulties:** A shared itinerary can be mistaken for editing access or expose unrelated private information.

**Relevant needs:** Read the intentionally shared view/export, distinguish source-backed suggestions from traveler-reported booking status, and see useful trip/cost information without private profile, feedback, credentials or account data.

**Constraints:** Cannot edit the organizer's itinerary or access other private data. No friend account requirement, public hosting, sharing mechanism or revocation policy is chosen here; DEF-08/13 must resolve safe delivery/access details before implementation.

**Success signals for later review:** The allowed shared content is readable; editing or private-data requests cannot gain authority through shared references.

## Shared traveler boundaries

All three personas can use the same English responsive local-browser product, complete typed flow and optional turn-taking speech where supported. Retain desktop Chrome/Safari checks and responsive layout checks, documenting actual coverage. Browser speech may use external processing with notice and microphone controls; there is no universal-browser or full-duplex promise.

Real verified accounts retain selected profiles, confirmed trips/citations, favorites, ratings and feedback until deletion. Temporary sessions expire after two idle hours excluding active operations and clear on restart; durable ownership, provenance and consumed quota persist. Raw audio, complete chat transcripts and location history are not retained as product data.

The assistant proposes and explains; the traveler confirms preferences and itinerary changes. Stars do not lock or replace activities. Explicit locks and booked/completed protection are separate; unaffected content stays unchanged. Current-versus-future preference scope and genuine new-trip creation are deliberate choices.

Maps, nearby lists and weather inform the traveler without changing the accepted itinerary automatically. Social-media scraping, direct reservations/payments, friend editing, calendar account synchronization, route optimization, multi-city trips, background tracking and public deployment remain excluded.

## Persona-to-story mapping

All three traveler personas can use US-01–US-14, US-18–US-32 and US-34–US-41. US-33 describes the recipient interaction; a traveler can also receive someone else's plan. R01's evaluation/cleanup outcomes are US-15–US-17. Emphasis below is motivational, not an access restriction.

| Persona / role | Particularly relevant stories | Value emphasized |
| --- | --- | --- |
| P01 Recent Graduate | US-01, US-07, US-09, US-10, US-24, US-25, US-31, US-32, US-41 | Category and party costs, honest hotel comparisons, controlled changes and uncertainty |
| P02 Abroad Student | US-02, US-06, US-13, US-18, US-20, US-28, US-29, US-35, US-38 | Reusable preferences, sourced events, nearby exploration and saved trips |
| P03 Cultural Explorer | US-02, US-03, US-04, US-08, US-23, US-30, US-36, US-37, US-39 | Evidenced cultural fit, mode choice, protected choices and history-based personalization |
| R01 Team Evaluator | US-15, US-16, US-17 | Anonymous actual evaluation, correct metrics and final cleanup |
| R02 Read-only Trip Recipient | US-33 | Understand an intentionally shared plan without editing/private-data access |

See [stories.md](stories.md) for every story, acceptance criterion, requirement/deferred-decision mapping and historical lineage. Persona and role identifiers are consistent across both documents.
