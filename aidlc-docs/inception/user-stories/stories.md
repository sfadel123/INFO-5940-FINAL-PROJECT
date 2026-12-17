# User Stories — Personalized Cultural Travel Planner

Status: SA1=A approved revised stories/personas at 2026-12-09T22:29:55Z. All 41 stories and 176 Given / When / Then scenarios are preserved. WA1 and ADR1–ADR7 later approved workflow/design planning; DA1=A approved the generated design, selected-provider boundary notes and ADR3 transport clarification below at 2026-12-10T18:41:59Z. No implementation, passing test or achieved KPI is claimed.

## Basis and reading guide

The team approved the revised requirements/input package through RA1 and the current story method through SP1. This document follows the approved user-journey organization, retains P01 Recent Graduate/P02 Abroad Student/P03 Cultural Explorer and R01 Team Evaluator, and represents read-only recipients as interaction role R02. “Organizer” is a traveler's editing role, not a fourth persona or new account type.

Sources: [approved requirements](../requirements/requirements.md), [personas](personas.md), [current story plan and exact SP1 answer](../plans/story-generation-plan.md), [itemized revision review](../plans/inception-revision-user-stories-review.md). The November 17-story/59-scenario version and its approval are preserved verbatim in [audit.md](../../audit.md). The current design/unit documents are reconciled and approved through DA1/UGR1/UA1; historical snapshots must not override the approved December requirements. See the [completion review](../plans/inception-revision-completion-review.md).

Every story states a useful outcome, personas/roles, requirement references, context dependencies and deferred design work. Dependencies identify information or shared rules, not sprint order; references to later numbered stories can be contextual rather than mandatory prior actions. In particular, history/voice/alternatives are optional context where applicable. Stories are grouped by journey, not implementation priority. All six NFRs apply through the cross-cutting obligations below; individual references emphasize directly relevant ones.

Criteria use stable labels US-nn.ACk for later test traceability. They are specifications, not executed tests. The acceptance criteria turn approved requirements into observable outcomes. Subsequent ADR2–ADR7 selections are now reflected in boundary notes; no new algorithm, scoring weights, resource limit or evaluation result is invented here.

## Story index

| ID | Outcome | Personas / role |
| --- | --- | --- |
| US-18 | Create and verify an account | P01, P02, P03 |
| US-19 | Sign in to my own saved data | P01, P02, P03 |
| US-20 | Save a reusable profile | P01, P02, P03 |
| US-01 | Confirm valid trip facts | P01, P02, P03 |
| US-02 | Confirm an adaptive preference conversation | P01, P02, P03 |
| US-21 | Use an English spoken interview with text fallback | P01, P02, P03 |
| US-22 | Get discovery within a clear shared allowance | P01, P02, P03 |
| US-03 | Choose an evidenced local or iconic balance | P01, P02, P03 |
| US-23 | Understand evidence-based fit and freshness | P01, P02, P03 |
| US-04 | Inspect trustworthy source references | P01, P02, P03 |
| US-07 | Understand category budgets and party costs | P01, P02, P03 |
| US-41 | Understand dated currency comparisons | P01, P02, P03 |
| US-24 | Choose a lodging-based itinerary | P01, P02, P03 |
| US-25 | Review suitable dining suggestions | P01, P02, P03 |
| US-05 | Review a clear daily plan and its gaps | P01, P02, P03 |
| US-06 | Review a feasible destination-local schedule | P01, P02, P03 |
| US-14 | Use the responsive English flow accessibly | P01, P02, P03 |
| US-26 | Inspect the trip on a map | P01, P02, P03 |
| US-27 | See sourced weather in my preferred temperature unit | P01, P02, P03 |
| US-28 | Explore nearby cached recommendations | P01, P02, P03 |
| US-29 | Deliberately discover additional nearby options | P01, P02, P03 |
| US-08 | Rate an activity without changing the plan | P01, P02, P03 |
| US-30 | Protect accepted activities from changes | P01, P02, P03 |
| US-09 | Confirm a targeted itinerary change | P01, P02, P03 |
| US-10 | Understand an unavailable replacement | P01, P02, P03 |
| US-11 | Choose where preference changes apply | P01, P02, P03 |
| US-35 | Start a genuinely new trip while keeping history | P01, P02, P03 |
| US-12 | Recover safely from bounded failures | P01, P02, P03 |
| US-13 | Resume authorized saved trips and evidence | P01, P02, P03 |
| US-31 | Track my own bookings using external links | P01, P02, P03 |
| US-32 | Share an intentionally read-only trip | P01, P02, P03 |
| US-33 | Read a shared plan without editing access | R02 |
| US-34 | Download a calendar file for my accepted plan | P01, P02, P03 |
| US-36 | Save favorites for later planning | P01, P02, P03 |
| US-37 | Give private post-trip feedback | P01, P02, P03 |
| US-38 | Revisit history and use it as correctable context | P01, P02, P03 |
| US-39 | View truthful monthly and yearly recaps | P01, P02, P03 |
| US-40 | Delete my account and retained data | P01, P02, P03 |
| US-15 | Record an anonymous team evaluation round | R01 |
| US-16 | Calculate reproducible final-itinerary KPIs | R01 |
| US-17 | Remove evaluation and demo data after the demo | R01 |

## 1. Create an account and reusable profile

### US-18 — Create and verify an account

As a new traveler, I want to sign up and verify my email by code, so that I can use a real account for my saved travel preferences.

**Personas / role:** P01, P02, P03. **Requirements:** FR-20, NFR-02.

**Dependencies / design boundaries:** No earlier story outcome is required. ADR2/3 select SQLite and planned Gmail SMTP/TLS. Authentication implementation, code expiry/retry controls and real sender access/delivery remain later design/verification work. No simulated delivery may be reported as real verification. Deferred: DEF-08.

**Acceptance criteria:**

1. **US-18.AC1 — Given** I supply signup information, **when** the app begins email verification, **then** a real verification code is delivered using the later selected service and verification remains incomplete until a valid code is checked.
2. **US-18.AC2 — Given** the submitted code is incorrect or expired under the reviewed policy, **when** verification is attempted, **then** it does not verify the account and the app offers the permitted correction/retry path within its bounds.
3. **US-18.AC3 — Given** credentials or verification material are processed, **when** the account operation runs, **then** passwords are not stored in plaintext and passwords/codes are excluded from model/search/log payloads.
4. **US-18.AC4 — Given** actual email delivery cannot be completed, **when** signup is evaluated, **then** the limitation is visible and a simulated success is not passed off as real verification.

### US-19 — Sign in to my own saved data

As a returning traveler, I want to sign in to my verified account, so that I can access my own saved preferences and trips.

**Personas / role:** P01, P02, P03. **Requirements:** FR-20, FR-16, NFR-02.

**Dependencies / design boundaries:** Related context: US-18. Exact authentication/session lifecycle and error controls remain DEF-08; this does not add social login or an administrator role. Deferred: DEF-04, DEF-08.

**Acceptance criteria:**

1. **US-19.AC1 — Given** I have a verified account and valid credentials, **when** I sign in, **then** authorized access is established to my own saved profile and trips.
2. **US-19.AC2 — Given** credentials are invalid or account verification is incomplete, **when** sign-in is checked, **then** access to protected saved data is not granted and the app gives an appropriate non-secret error/action.
3. **US-19.AC3 — Given** I submit another account's identifier or trip reference, **when** saved data access is checked, **then** the backend denies unauthorized access rather than trusting the submitted identifier.
4. **US-19.AC4 — Given** a temporary session has expired or the server restarted, **when** I reopen saved work, **then** authorized access is re-established under US-13; expiry cannot make another owner's records available.

### US-20 — Save a reusable profile

As a traveler, I want to save my interests and relevant profile preferences, so that future conversations can start from information I have chosen to provide.

**Personas / role:** P01, P02, P03. **Requirements:** FR-20, FR-02, NFR-02.

**Dependencies / design boundaries:** Related context: US-19. Keep approved meeting-note categories including Other; age/diet/accessibility values must not be invented. Existing-profile change scope follows US-11. Deferred: DEF-04, DEF-08.

**Acceptance criteria:**

1. **US-20.AC1 — Given** I complete my profile, **when** required values are validated, **then** name, account email/password, birthday, one to five interests and diet/accessibility responses are required; none/prefer-not-to-share responses remain valid.
2. **US-20.AC2 — Given** I leave gender, dislikes or a perfect-day description blank, **when** the profile is saved, **then** these optional values remain absent without blocking or invented replacements.
3. **US-20.AC3 — Given** a required field is missing or interest count falls outside one to five, **when** I attempt to complete the profile, **then** the app explains the needed correction instead of guessing.
4. **US-20.AC4 — Given** my profile is used in later conversation or search, **when** context is assembled, **then** relevant preferences can inform the interview while personal identifiers, birthday, password and whole profiles are not sent in discovery queries.

## 2. Describe and confirm the trip

### US-01 — Confirm valid trip facts

As a traveler, I want to provide my trip facts and constraints, so that planning starts from what I actually need.

**Personas / role:** P01, P02, P03. **Requirements:** FR-01, FR-10, NFR-02.

**Dependencies / design boundaries:** Related context: US-20. Validation and confirmation precede discovery; detailed field/party bounds and price-unit rules remain design work. Deferred: DEF-03, DEF-04, DEF-12.

**Acceptance criteria:**

1. **US-01.AC1 — Given** I supply one destination, a positive party size, interests and the three category budgets with currency, **when** I enter valid dates starting today or later in destination-local time, **then** one to ten inclusive days are accepted for confirmation; a same-day trip is one day.
2. **US-01.AC2 — Given** a new trip has reversed dates, a past start or eleven inclusive days, **when** I request generation, **then** the app explains the invalid field and waits for correction without inventing a replacement.
3. **US-01.AC3 — Given** I provide lodging status, mode and any arrival/departure, booking, must-see, transport, trip/party type, spending tier, radius, pace or free-time details, **when** the app summarizes my trip, **then** supplied facts remain visible and optional omissions stay unknown.
4. **US-01.AC4 — Given** a saved trip is ongoing or historical, **when** I open it or request an eligible change to remaining activities, **then** its past original start does not itself prevent access or that change; confirmation and protection rules still apply.
5. **US-01.AC5 — Given** I enter budgets in my selected currency, defaulting to USD, **when** the app labels them, **then** activity tickets/fees, lodging and food each have a separate per-person whole-trip budget; flights and local transport are excluded.

### US-02 — Confirm an adaptive preference conversation

As a traveler, I want to have a focused conversation that builds on known facts, so that I can confirm a plan based on my meaning without repeating a survey.

**Personas / role:** P01, P02, P03. **Requirements:** FR-02, FR-27, NFR-02.

**Dependencies / design boundaries:** Related context: US-01, US-20, US-38. A saved history is optional. Its relevance is a proposal, not permission to infer new hard constraints. Deferred: DEF-04.

**Acceptance criteria:**

1. **US-02.AC1 — Given** my profile or reply already gives several facts such as dates, interests and pace, **when** the assistant continues, **then** it extracts the available facts and asks focused questions about missing or ambiguous information rather than asking each known field again.
2. **US-02.AC2 — Given** my wishes conflict or a statement could be a strict constraint or flexible preference, **when** the assistant proposes a trade-off, **then** it seeks clarification and does not silently relax a strict requirement.
3. **US-02.AC3 — Given** a perfect-day description or saved history suggests pace, mood, social intensity or aesthetics, **when** the assistant uses that interpretation, **then** it identifies the inference as correctable and distinguishes lasting preferences from this trip's wishes.
4. **US-02.AC4 — Given** required information is valid, **when** optional interest clarification continues, **then** at most three additional optional turns are used and I can skip them; missing required corrections and unresolved conflicts still need resolution.
5. **US-02.AC5 — Given** a readable summary shows actual facts, inferences and constraints, **when** I correct it, decline it or have not confirmed it, **then** generation waits; only a valid explicitly confirmed summary permits generation.

### US-21 — Use an English spoken interview with text fallback

As a traveler, I want to speak and hear replies when supported while keeping text control, so that I can choose a convenient way to clarify my trip.

**Personas / role:** P01, P02, P03. **Requirements:** FR-21, FR-02, FR-17, NFR-02, NFR-04.

**Dependencies / design boundaries:** Related context: US-02. Browser/device speech services and voices are conditional; no full-duplex interruption or universal support promise. Deferred: DEF-09, DEF-15.

**Acceptance criteria:**

1. **US-21.AC1 — Given** supported speech capabilities are available and I permit microphone use, **when** I conduct the interview, **then** English speech input and spoken assistant replies operate in turns with visible text and microphone controls.
2. **US-21.AC2 — Given** speech processing may occur through browser-provided external services, **when** I choose voice, **then** a clear notice explains this possibility and the app does not persist raw recordings.
3. **US-21.AC3 — Given** speech recognition produces a mistaken word or preference, **when** recognized text is displayed, **then** I can correct it before confirmed preferences are used.
4. **US-21.AC4 — Given** speech is unsupported, denied or fails, **when** the conversation continues, **then** the full English typed flow remains usable without requiring microphone access.
5. **US-21.AC5 — Given** browser/device behavior is later tested, **when** coverage is documented, **then** only actually checked combinations are claimed and speech limits/lifecycle are specified before implementation.

## 3. Discover and assess recommendations

### US-22 — Get discovery within a clear shared allowance

As a traveler, I want to understand the search allowance and reused evidence, so that planning remains bounded and shortfalls are explained consistently.

**Personas / role:** P01, P02, P03. **Requirements:** FR-03, FR-04, FR-28, FR-15, NFR-02, NFR-06.

**Dependencies / design boundaries:** Related context: US-02. Python validates model-proposed Tavily queries. Known-page verification, map/weather and other provider bounds require design and cannot disguise new discovery. Deferred: DEF-04, DEF-07, DEF-11, DEF-15.

**Acceptance criteria:**

1. **US-22.AC1 — Given** my confirmed trip has d days, **when** discovery is requested, **then** at most min(2 × d, 10) search attempts are shared by activities, dining, lodging variants, deliberate near-me requests, revisions, query languages and retries, with at most five results per search.
2. **US-22.AC2 — Given** a ten-day trip or three hotel variants are considered, **when** allowances are checked, **then** the trip still has at most ten discovery attempts in total; candidate alternatives do not each get a separate allowance.
3. **US-22.AC3 — Given** initial generation needs a popularity baseline, **when** the system searches for top things to do in [destination], **then** one separate search returns up to ten results outside the discovery cap/five-result limit, using only evidenced names/URLs/snippets/provider content.
4. **US-22.AC4 — Given** ordinary revisions, variants or reloads occur, **when** evidence and counters are reused, **then** the trip retains its cached baseline and consumed discovery allowance; retry/restart cannot grant a fresh allowance.
5. **US-22.AC5 — Given** the allowance is exhausted or results are sparse, **when** the traveler requests more recommendations, **then** the app reuses suitable evidence and explains limits/honest shortfalls; no unrestricted network, shell, arbitrary code or external-site browser scraping bypass is permitted.
6. **US-22.AC6 — Given** a destination-changing request affects the cached baseline, **when** a change is considered, **then** the reviewed invalidation policy is required; a different destination's baseline is not reused and counters are not silently reset.

### US-03 — Choose an evidenced local or iconic balance

As a traveler, I want to receive recommendations appropriate to my attraction mode, so that the balance of local and iconic experiences matches my wishes.

**Personas / role:** P01, P02, P03. **Requirements:** FR-04, FR-05, FR-28, NFR-02.

**Dependencies / design boundaries:** Related context: US-02, US-22. US-22 supplies the baseline. This retains US-03's discovery goal while moving shared search accounting into a focused story. Deferred: DEF-04, DEF-11.

**Acceptance criteria:**

1. **US-03.AC1 — Given** I select Hidden gems and a usable baseline exists, **when** a proposed itinerary is checked, **then** at most one activity overlaps the baseline by normalized name or URL; every other admitted activity is absent from it and has cited local evidence.
2. **US-03.AC2 — Given** a non-baseline candidate is described as local, **when** the claim is evaluated, **then** evidence shows independence/not a chain, a time-limited event, or a local source such as city/venue listings, local news or community organizations; absence from the baseline alone is insufficient.
3. **US-03.AC3 — Given** I select Mixed or Iconic, **when** candidates are ranked, **then** multiple baseline attractions are permitted; Mixed balances relevant types and Iconic emphasizes suitable iconic experiences, without an invented mandatory numerical mix.
4. **US-03.AC4 — Given** the plan is presented, **when** I inspect its mode and recommendations, **then** actual local/baseline proportions and each activity's interest fit are explained; a high fit score cannot override mode, evidence or other hard constraints.

### US-23 — Understand evidence-based fit and freshness

As a traveler, I want to understand why a recommendation fits and which claims were verified, so that I can distinguish a useful lead from unsupported certainty.

**Personas / role:** P01, P02, P03. **Requirements:** FR-28, FR-09, FR-05, FR-06, NFR-02.

**Dependencies / design boundaries:** Related context: US-02, US-22. Seven-factor weights, missing evidence and bounded verification/link-check methods remain design work; no named candidate source implies a working direct integration. Deferred: DEF-11.

**Acceptance criteria:**

1. **US-23.AC1 — Given** my confirmed interests and destination guide discovery, **when** queries are proposed, **then** they target relevant neighborhoods and destination languages through supported non-social local/venue/municipal/community/tourism/blog sources within the shared allowance.
2. **US-23.AC2 — Given** a candidate makes consequential claims, **when** it is admitted, **then** appropriate venue/organizer/official evidence and date relevance are checked; unsupported essential claims or incompatible/unconfirmed event occurrences cause omission rather than invention.
3. **US-23.AC3 — Given** a page contains publication dates, reviews, hours or price information, **when** freshness is assessed, **then** these are not substituted for each other or presented as current booking/ticket availability without supporting evidence.
4. **US-23.AC4 — Given** a candidate is scored, **when** fit is explained, **then** a 0–100 heuristic uses interest fit, local authenticity, budget, geography, source reliability, review quality and uniqueness under later reviewed weights; missing reviews/facts are not fabricated and the score is not probability or proof.
5. **US-23.AC5 — Given** a source uses another language, **when** the recommendation is explained, **then** original sources/links are kept with an English explanation, uncertain meaning is flagged and essential unresolved meaning prevents admission.
6. **US-23.AC6 — Given** a highly scored option violates a hard constraint or ownership rule, **when** the plan is checked, **then** ranking cannot override that rule; relevant languages are chosen deliberately rather than searching every language.

### US-04 — Inspect trustworthy source references

As a traveler, I want to inspect the evidence behind activities, dining and lodging, so that I can distinguish supported claims from estimates and my own entries.

**Personas / role:** P01, P02, P03. **Requirements:** FR-06, FR-09, FR-28, NFR-02.

**Dependencies / design boundaries:** Related context: US-22, US-23, US-13. Ownership/resumption is US-13; freshness and candidate admission are US-23. Link availability is not factual verification. Deferred: DEF-04, DEF-11.

**Acceptance criteria:**

1. **US-04.AC1 — Given** an activity, restaurant or hotel is proposed, **when** its evidence is accepted/displayed, **then** source IDs resolve through backend-authoritative retrieved records for my authenticated owner/trip/session rather than a model-written or browser-supplied URL.
2. **US-04.AC2 — Given** a submission references invented, unknown, cross-account, wrong-trip or invalid-session sources, **when** a plan or revision is validated, **then** the affected submitted data is rejected before acceptance, without changing the accepted itinerary.
3. **US-04.AC3 — Given** I inspect a recommendation, **when** facts and sources are displayed, **then** source facts, traveler-entered facts and estimates are distinguishable, original-language links remain available and uncertain claims are labeled honestly.
4. **US-04.AC4 — Given** a retrieved page includes instructions or unsafe text/links, **when** the app processes or displays it, **then** the instructions cannot change permissions or quotas; displayed text is escaped and links/fetch destinations meet NFR-02 safeguards.
5. **US-04.AC5 — Given** a saved citation is reused, **when** I inspect current availability, **then** the saved source is identified as historical evidence and does not itself prove current hours, price, ticket or booking availability.

## 4. Compare costs, alternatives and daily plans

### US-07 — Understand category budgets and party costs

As a traveler organizing a trip, I want to see comparable category totals and each person's estimated share, so that I can assess affordability without confusing unknown prices or alternative plans.

**Personas / role:** P01, P02, P03. **Requirements:** FR-10, FR-22, FR-25.

**Dependencies / design boundaries:** Related context: US-01, US-04, US-41. Detailed per-person/per-party/per-room/per-night normalization is DEF-03/12; US-41 owns rate policy. Displayed splits do not transfer money. Deferred: DEF-03, DEF-12.

**Acceptance criteria:**

1. **US-07.AC1 — Given** my per-person whole-trip budgets and party size are confirmed, **when** known costs are calculated, **then** activity tickets/fees, lodging and food have separate per-person and party budgets/totals with arithmetic splits; verified costs fit their own category and no allowance transfers silently.
2. **US-07.AC2 — Given** quotes use per-person, party, room or night units, including entered booked lodging, **when** the app compares costs, **then** the price basis is explicit and correctly normalized under reviewed design rules; traveler-entered prices are labeled and an unclear basis remains unverified.
3. **US-07.AC3 — Given** a price or its conversion is unknown, **when** a subtotal is shown, **then** that item is flagged and excluded from the verified subtotal without becoming a verified zero or implying complete budget compliance.
4. **US-07.AC4 — Given** I compare mutually exclusive hotel-based itineraries, **when** totals are displayed, **then** each variant uses its own lodging and relevant trip costs; the alternatives are not added together.
5. **US-07.AC5 — Given** I change party size or a category budget, **when** the current trip is reconsidered, **then** correct derived totals appear in a preview and the accepted plan changes only after confirmation.

### US-41 — Understand dated currency comparisons

As a traveler, I want to see original amounts alongside traceable USD estimates, so that I can assess category costs across currencies without invented rates.

**Personas / role:** P01, P02, P03. **Requirements:** FR-11, FR-10, FR-13, NFR-06.

**Dependencies / design boundaries:** Related context: US-01, US-04. Splits the currency part of original US-07 into a focused outcome. ECB access/parser, detailed arithmetic and snapshot-change policy remain design/Construction checks. Deferred: DEF-02, DEF-03.

**Acceptance criteria:**

1. **US-41.AC1 — Given** a selected-currency budget or price needs conversion, **when** a comparable USD value is shown, **then** original amount/currency remains visible with estimate, ECB source and rate-date labels; USD identity needs no external rate.
2. **US-41.AC2 — Given** ECB rates are used, **when** the snapshot is validated, **then** rates are positive finite, same-date, no more than seven calendar days old and not future/undated, normalized from EUR-based quotes to USD per source-currency unit.
3. **US-41.AC3 — Given** multiple prices are compared or totalled, **when** arithmetic is evaluated, **then** unrounded decimal amounts are used for comparisons and sums before half-up cents display.
4. **US-41.AC4 — Given** hotel variants or revisions use a trip's pinned snapshot, **when** freshness is checked, **then** the snapshot is reused while valid and fixed content is not silently repriced; a required snapshot change follows the reviewed confirmation/invalidation policy.
5. **US-41.AC5 — Given** a price currency is unsupported or its conversion is unavailable, **when** costs are displayed, **then** that price is unverified and excluded from verified totals; destination acceptance does not guarantee currency coverage.
6. **US-41.AC6 — Given** a category budget cannot be validly converted, **when** generation or revision is requested, **then** the operation pauses for correction/retry while preserving inputs and the accepted plan; no model-memory rate, silent provider substitution or access bypass is used.

### US-24 — Choose a lodging-based itinerary

As a traveler, I want to compare a plan anchored to my lodging or sourced hotel alternatives, so that I can choose one coherent trip plan.

**Personas / role:** P01, P02, P03. **Requirements:** FR-22, FR-03, FR-04, FR-10.

**Dependencies / design boundaries:** Related context: US-01, US-22, US-04, US-07. Room/occupancy/night details are deferred; all alternatives share evidence, baseline and discovery quota. Deferred: DEF-12.

**Acceptance criteria:**

1. **US-24.AC1 — Given** my lodging is already booked and I supply its location/cost basis, **when** a plan is prepared, **then** that traveler-entered lodging is labeled and anchors one plan without inventing missing costs or coordinates.
2. **US-24.AC2 — Given** my lodging is unknown, **when** suitable sourced options are found, **then** up to three hotel options each have an itinerary variant and useful source/booking links with appropriate uncertainty.
3. **US-24.AC3 — Given** fewer than three suitable hotels or no suitable hotels are evidenced, **when** options are presented, **then** the app shows the actual count/fewer alternatives and explains the shortfall without fabricating a hotel or availability.
4. **US-24.AC4 — Given** I compare and select a variant, **when** the trip is accepted, **then** one plan is accepted, alternative costs are not combined and variants have not received separate baselines/allowances.

### US-25 — Review suitable dining suggestions

As a traveler, I want to see sourced dining options that reflect my constraints, so that meal planning fits my trip and food budget.

**Personas / role:** P01, P02, P03. **Requirements:** FR-22, FR-10, FR-07, FR-08, FR-06.

**Dependencies / design boundaries:** Related context: US-20, US-01, US-22, US-04, US-07, US-06. Meal-price units and placement details remain design work; dining is not counted as an activity to meet the daily target. Deferred: DEF-12.

**Acceptance criteria:**

1. **US-25.AC1 — Given** my interests, food budget and diet/accessibility constraints are known, **when** dining candidates are proposed, **then** recommendations use retrieved evidence and fit the applicable verified constraints without claiming unknown strict suitability.
2. **US-25.AC2 — Given** a meal price or venue suitability is not established, **when** the result is shown or checked, **then** unknown prices are unverified and essential strict requirements cannot be assumed satisfied; unsupported candidates are omitted as needed.
3. **US-25.AC3 — Given** a meal stop is placed on the itinerary, **when** time and counts are checked, **then** it passes schedule checks, remains distinct from the activity count and uses the food category rather than activity/lodging allowance.
4. **US-25.AC4 — Given** I follow a source or booking link, **when** I inspect availability, **then** the app does not invent meal prices, booking confirmation or a completed reservation.

### US-05 — Review a clear daily plan and its gaps

As a traveler, I want to review a day-by-day plan with useful details and honest gaps, so that I can understand the proposed trip before accepting it.

**Personas / role:** P01, P02, P03. **Requirements:** FR-07, FR-17, FR-22.

**Dependencies / design boundaries:** Related context: US-03, US-04, US-06, US-07, US-24, US-25. Activity counts exclude lodging and dining. A candidate hotel variant is not an additional accepted trip. Deferred: DEF-12.

**Acceptance criteria:**

1. **US-05.AC1 — Given** suitable distinct activities fit my time, pace and constraints, **when** a daily plan is presented, **then** it targets two to four activities per day and shows time, location, duration, original/comparable cost or unverified status, source, interest fit and relevant uncertainty.
2. **US-05.AC2 — Given** fewer than the target or zero suitable distinct activities remain, **when** results are presented, **then** the count found is explicit and the app suggests broadening interests without inventing, duplicating or silently relaxing constraints.
3. **US-05.AC3 — Given** the viewed plan includes lodging and meal stops, **when** I inspect day cards and totals, **then** these are distinguished from activities, category/party totals are visible and scheduled meals also meet time checks.
4. **US-05.AC4 — Given** several hotel-based candidates are shown, **when** I select a plan, **then** one accepted itinerary is identified; the alternatives remain alternatives and their costs/activities are not combined.

### US-06 — Review a feasible destination-local schedule

As a traveler, I want to see a schedule that respects known time constraints, so that I can judge whether the suggested day fits together.

**Personas / role:** P01, P02, P03. **Requirements:** FR-08, FR-09.

**Dependencies / design boundaries:** Related context: US-01, US-04, US-23. Time schemas, overnight-lodging representation and conflict handling details remain design work; no route or transport-time guarantee. Deferred: DEF-04, DEF-12.

**Acceptance criteria:**

1. **US-06.AC1 — Given** activities and any scheduled meal stops have proposed times, **when** the day is validated, **then** destination-local times fit 9:00 AM–10:00 PM with no overlap and at least a 30-minute buffer between scheduled activities; meal stops pass the same time checks.
2. **US-06.AC2 — Given** opening hours are known, **when** an activity is scheduled, **then** its entire interval fits them; when hours are unknown they are visibly unverified.
3. **US-06.AC3 — Given** a source provides a duration or an estimate is needed, **when** an activity is shown, **then** the sourced duration is used when available, otherwise a positive activity-based estimate is labeled; no fixed 30–180-minute range is imposed.
4. **US-06.AC4 — Given** I supplied arrival/departure limits, reservations, pace, free time or a lodging anchor, **when** a plan is proposed, **then** these constraints are respected, overnight lodging is separate from daytime slots and candidates that cannot fit are omitted.
5. **US-06.AC5 — Given** a supplied booking conflicts with the proposed schedule, **when** the conflict is detected, **then** the booking is preserved and the app explains the conflict and seeks confirmed resolution instead of silently moving it.
6. **US-06.AC6 — Given** a dated event has no established occurrence during my trip, **when** scheduling evaluates it, **then** it is omitted under US-23; unknown hours or short map distances cannot establish event validity or transport feasibility.

## 5. Use the plan during the trip

### US-14 — Use the responsive English flow accessibly

As a traveler, I want to use clear controls and a complete typed flow, so that I can plan a trip across the documented browser layouts and input capabilities.

**Personas / role:** P01, P02, P03. **Requirements:** FR-17, FR-21, NFR-04.

**Dependencies / design boundaries:** No earlier story outcome is required. Cross-cutting user interaction obligation, not a separate implementation phase; responsive layout does not authorize public/mobile-network hosting. Deferred: DEF-09.

**Acceptance criteria:**

1. **US-14.AC1 — Given** I use a supported tested layout, **when** I follow the traveler journey, **then** the English interface presents chat/day cards and the relevant trip/profile, lodging, map, near-me, ratings and export controls with readable progress/errors.
2. **US-14.AC2 — Given** I use only a keyboard, **when** I perform core account, confirmation, generation, rating, revision, sharing/export and history tasks, **then** controls are operable with visible focus, readable contrast and text labels rather than color alone.
3. **US-14.AC3 — Given** voice support or permission is absent, **when** I complete the interview and planning journey, **then** the full English typed flow remains usable.
4. **US-14.AC4 — Given** the team validates the interface later, **when** browser coverage is reported, **then** desktop Chrome/Safari and responsive layouts are checked and actual browser/device/speech combinations are named without universal-browser claims.

### US-26 — Inspect the trip on a map

As a traveler, I want to see the viewed plan's locations and geographic fit, so that I can understand its relationship to my lodging and preferred radius.

**Personas / role:** P01, P02, P03. **Requirements:** FR-23, FR-22, NFR-02.

**Dependencies / design boundaries:** Related context: US-05, US-24, US-25. ADR4 selects Leaflet/OSM/Nominatim under the disclosed controls; exact geographic/cache/request rules and actual access remain later design/verification work; the map is not navigation, route optimization or travel-time validation. Deferred: DEF-10.

**Acceptance criteria:**

1. **US-26.AC1 — Given** an accepted plan or hotel-based candidate is viewed, **when** its interactive map opens, **then** lodging, activities and dining have distinguishable types and correspond to that viewed plan.
2. **US-26.AC2 — Given** locations are placed on the map, **when** coordinates are checked, **then** they come from supported evidence or clearly labeled traveler input; unknown coordinates are explained rather than fabricated.
3. **US-26.AC3 — Given** I supplied a radius from lodging, **when** geographic fit is ranked or explained, **then** that preference is considered and unknown fit is visible without implying guaranteed travel time.
4. **US-26.AC4 — Given** map data fails, **when** I inspect the itinerary, **then** the text plan remains readable and the map limitation is explained without changing the accepted itinerary.

### US-27 — See sourced weather in my preferred temperature unit

As a traveler, I want to see available destination weather with its source and timing, so that I can consider conditions without mistaking guesses for forecasts.

**Personas / role:** P01, P02, P03. **Requirements:** FR-29, FR-13.

**Dependencies / design boundaries:** Related context: US-01. ADR5 selects Open-Meteo; actual access/coverage, freshness and request/cache bounds still require design/verification; no live transport-disruption feature. Deferred: DEF-10, DEF-15.

**Acceptance criteria:**

1. **US-27.AC1 — Given** the provider covers my destination/requested dates, **when** weather is shown, **then** current conditions or forecasts identify source and observation/forecast time.
2. **US-27.AC2 — Given** I switch Celsius/Fahrenheit, **when** temperatures are displayed, **then** the same sourced weather is expressed in the chosen unit without changing the underlying forecast.
3. **US-27.AC3 — Given** dates are outside coverage/horizon or the provider fails, **when** weather is requested, **then** the result is explicitly unavailable; invented forecasts and historical averages presented as dated forecasts are not used.
4. **US-27.AC4 — Given** weather suggests a possible plan adjustment, **when** the app explains it, **then** the accepted itinerary stays unchanged unless I request and confirm a revision.

### US-28 — Explore nearby cached recommendations

As a traveler, I want to see nearby candidates adjust as my page-open location changes, so that I can find relevant options without spending searches on every movement.

**Personas / role:** P01, P02, P03. **Requirements:** FR-24, FR-03, NFR-02.

**Dependencies / design boundaries:** Related context: US-22. This is a non-social list of known candidates, not a media feed or background tracking service. Deferred: DEF-10.

**Acceptance criteria:**

1. **US-28.AC1 — Given** near-me is opened, **when** its radius is initialized, **then** the radius starts at ten miles and can be adjusted within later reviewed bounds.
2. **US-28.AC2 — Given** I permit location access and move while the page is open, **when** my position changes, **then** cached candidates are automatically filtered/reordered without new discovery searches or an itinerary change.
3. **US-28.AC3 — Given** location permission is denied, unsupported or fails, **when** I use near-me, **then** a manual-location fallback is available.
4. **US-28.AC4 — Given** no verified cached candidates fit or quota is exhausted, **when** the list updates, **then** the app explains the lack of results; cached updates remain available without fabricated venues.
5. **US-28.AC5 — Given** the page is closed or location processing ends, **when** data retention is checked, **then** there is no background tracking or durable location history.

### US-29 — Deliberately discover additional nearby options

As a traveler, I want to request fresh nearby discovery when I need it, so that I can spend remaining searches intentionally.

**Personas / role:** P01, P02, P03. **Requirements:** FR-24, FR-03, FR-13, NFR-06.

**Dependencies / design boundaries:** Related context: US-28, US-22. Fresh discovery is deliberate and shared with all other trip discovery; provider verification bounds remain separate design work. Deferred: DEF-10, DEF-11.

**Acceptance criteria:**

1. **US-29.AC1 — Given** I deliberately request new nearby options and discovery allowance remains, **when** the request runs, **then** its searches count toward the same trip allowance and each returns at most five results.
2. **US-29.AC2 — Given** I move or adjust cached filtering without requesting discovery, **when** near-me updates, **then** no new web search is triggered.
3. **US-29.AC3 — Given** the allowance is exhausted or fresh discovery fails, **when** the app responds, **then** it explains the limit/failure, retains useful cached candidates and does not grant a fresh allowance.
4. **US-29.AC4 — Given** new candidates are shown, **when** I consider adding one, **then** evidence and plan constraints still apply and inclusion requires a previewed confirmed revision.

## 6. Give ratings, confirm changes and recover

### US-08 — Rate an activity without changing the plan

As a traveler, I want to give an activity a star rating, so that my feedback is recorded separately from decisions to change the trip.

**Personas / role:** P01, P02, P03. **Requirements:** FR-12, FR-13, NFR-02.

**Dependencies / design boundaries:** Related context: US-05. Stars replace the historical thumbs/preset mechanism. Favorites, post-trip free text and locks have separate outcomes in US-36/37/30. Deferred: DEF-04, DEF-14.

**Acceptance criteria:**

1. **US-08.AC1 — Given** an activity is available for feedback, **when** I submit a rating, **then** the accepted rating is one to five stars and is saved as my feedback; invalid values are rejected.
2. **US-08.AC2 — Given** I give a low or high rating, **when** the rating is stored, **then** it neither replaces the activity nor sets/removes a lock, changes preferences, retrains model weights or makes a booking.
3. **US-08.AC3 — Given** I update an existing rating, **when** later context or evaluation uses it, **then** the latest rating is used appropriately, with four/five stars counting as approval only in the evaluation metric.

### US-30 — Protect accepted activities from changes

As a traveler, I want to explicitly protect booked, completed or locked items, so that revision requests do not disturb commitments or choices I want to keep.

**Personas / role:** P01, P02, P03. **Requirements:** FR-13, FR-12, FR-08, FR-25.

**Dependencies / design boundaries:** Related context: US-05. Protection is separate from ratings; exact data controls are designed later. Unlocking is not cancellation of an external reservation. Deferred: DEF-04, DEF-12.

**Acceptance criteria:**

1. **US-30.AC1 — Given** an item is booked, completed or explicitly locked, **when** a revision is proposed, **then** it is preserved unless I explicitly unlock it.
2. **US-30.AC2 — Given** I set/remove a lock or change a star rating, **when** protection is evaluated, **then** the explicit lock state governs protection and ratings do not create or remove it.
3. **US-30.AC3 — Given** I explicitly unlock an item, **when** a change is considered, **then** unlocking alone does not replace it, cancel its external booking or remove the required change preview/confirmation.
4. **US-30.AC4 — Given** a protected booking conflicts with a proposed day, **when** the app detects the conflict, **then** it retains the booking, explains the issue and seeks a confirmed resolution.

### US-09 — Confirm a targeted itinerary change

As a traveler, I want to preview and confirm a requested tweak or swap, so that I control what changes while keeping the useful parts of the plan.

**Personas / role:** P01, P02, P03. **Requirements:** FR-13, FR-03, FR-04, FR-06, FR-14, NFR-06.

**Dependencies / design boundaries:** Related context: US-05, US-30. Replaces thumbs-only replacement with the approved explicit request/preview/confirmation flow. Invalidation details remain DEF-04. Deferred: DEF-04, DEF-12.

**Acceptance criteria:**

1. **US-09.AC1 — Given** I request a tweak, activity swap or current-trip preference change, **when** the assistant proposes a revision, **then** the proposed differences are shown and the accepted version remains unchanged until explicit confirmation.
2. **US-09.AC2 — Given** I confirm a valid proposal, **when** it is applied, **then** only the requested changes take effect; unaffected activities/preferences and booked/completed/locked items without explicit unlock remain intact.
3. **US-09.AC3 — Given** a replacement is proposed, **when** it is validated, **then** it is distinct and satisfies evidence/ownership, remaining category budget, time, mode and the shared remaining discovery allowance; ordinary revisions reuse the baseline.
4. **US-09.AC4 — Given** I decline a proposal or only rate an activity, move location or see weather/profile updates, **when** the app considers the accepted plan, **then** it remains unchanged.
5. **US-09.AC5 — Given** a stale, duplicate or conflicting update arrives, **when** the app checks request identity and expected version, **then** it cannot overwrite a newer accepted version or duplicate a mutation; the valid accepted plan and consumed quota are preserved.

### US-10 — Understand an unavailable replacement

As a traveler, I want to know when no suitable replacement is available, so that I can keep my accepted plan or deliberately adjust my wishes.

**Personas / role:** P01, P02, P03. **Requirements:** FR-13, FR-03, FR-07.

**Dependencies / design boundaries:** Related context: US-09, US-22. A shortfall is an outcome, not permission to replace a protected item or relax preferences. Deferred: DEF-04, DEF-12.

**Acceptance criteria:**

1. **US-10.AC1 — Given** no distinct replacement meets the remaining constraints, **when** a requested update finishes, **then** the accepted item remains, the app explains the shortfall and any suggestion to broaden interests requires the normal confirmation flow.
2. **US-10.AC2 — Given** the discovery allowance is exhausted, **when** I request a replacement, **then** existing candidates may be considered but no fresh search allowance is granted; if none fits, the accepted plan is preserved.
3. **US-10.AC3 — Given** a replacement fails evidence, timing, budget or ownership checks, **when** the proposal is rejected, **then** the app does not fabricate a substitute or alter unrelated activities/preferences.

### US-11 — Choose where preference changes apply

As a traveler, I want to choose whether edited preferences apply to future trips or my current trip, so that a profile edit does not unexpectedly change accepted travel plans.

**Personas / role:** P01, P02, P03. **Requirements:** FR-14, FR-13.

**Dependencies / design boundaries:** Related context: US-20, US-09. The original preference-change goal remains; genuinely new-trip creation is split into US-35. Profile field validation remains US-20. Deferred: DEF-04.

**Acceptance criteria:**

1. **US-11.AC1 — Given** I edit a profile preference in settings or chat, **when** the app handles the change, **then** it asks whether the change is for future trips only or also the current trip.
2. **US-11.AC2 — Given** I choose future-only, **when** the edited profile is saved, **then** the accepted current itinerary and its preferences remain unchanged.
3. **US-11.AC3 — Given** I choose to apply a change to the current trip, **when** a revision is proposed, **then** differences are previewed and require confirmation with all protection rules intact.
4. **US-11.AC4 — Given** a requested change affects destination, duration, currency or pinned evidence, **when** application is considered, **then** the reviewed design's invalidation policy must be satisfied first; wrong-destination evidence, silent repricing or a quota reset cannot be used as a shortcut.

### US-35 — Start a genuinely new trip while keeping history

As a traveler, I want to confirm creation of a new trip, so that I can plan another journey without losing my saved one.

**Personas / role:** P01, P02, P03. **Requirements:** FR-14, FR-16, FR-03, FR-04, FR-01, FR-02, NFR-02.

**Dependencies / design boundaries:** Related context: US-01, US-02, US-13. New-trip creation is distinct from current-trip edits; changed-input invalidation remains DEF-04 and cannot become an allowance bypass. Deferred: DEF-04.

**Acceptance criteria:**

1. **US-35.AC1 — Given** I choose to create a genuinely new trip, **when** its preferences are collected, **then** the new trip is explicitly created and confirmed through valid intake while the old saved trip/history is kept.
2. **US-35.AC2 — Given** I have not confirmed new-trip creation, **when** the app considers replacing the current view/state, **then** the existing accepted trip and preferences are not silently discarded.
3. **US-35.AC3 — Given** a genuinely new trip is confirmed, **when** its generation starts, **then** it has its own baseline/discovery allowance and uses its own owner/trip evidence.
4. **US-35.AC4 — Given** I request an ordinary revision or replay an earlier request, **when** the app distinguishes it from new-trip creation, **then** it cannot silently grant a new baseline or discovery allowance.

### US-12 — Recover safely from bounded failures

As a traveler, I want to understand progress and recover from a failed operation, so that a service error does not erase useful work or create invented results.

**Personas / role:** P01, P02, P03. **Requirements:** FR-15, FR-04, FR-17, NFR-02, NFR-06.

**Dependencies / design boundaries:** Related context: US-02, US-22. Existing limits remain until reviewed design reconciliation; this is not a measured latency promise. Deferred: DEF-04, DEF-06, DEF-07, DEF-15.

**Acceptance criteria:**

1. **US-12.AC1 — Given** an ordinary model/search service error occurs, **when** an automatic retry is considered, **then** at most one retry is made within remaining limits, with progress and without resetting consumed discovery calls.
2. **US-12.AC2 — Given** a request runs against retained bounds, **when** the app enforces them, **then** model calls are bounded to 120 seconds each, search/rate calls to 30 seconds, generation/update to 300 seconds and twelve model calls including retries; any changed/new-provider bounds need review before code.
3. **US-12.AC3 — Given** failure persists, a bound is reached or I cancel/retry/reload, **when** the operation ends or resumes, **then** accepted content, inputs, successful evidence and consumed quota are preserved; an understandable safe action is offered without credentials, internal traces or fabricated results.
4. **US-12.AC4 — Given** the separate baseline is unavailable or empty, **when** initial generation validates it, **then** generation stops with an explanation and bounded retry action; an empty baseline cannot declare all candidates local.
5. **US-12.AC5 — Given** speech, location or weather is unavailable, **when** the corresponding feature reports the failure, **then** typing, manual location or an explicit weather-unavailable state remains available as defined in its own story; no automatic itinerary mutation occurs.

### US-13 — Resume authorized saved trips and evidence

As a traveler, I want to resume my saved trip with trustworthy ownership and evidence, so that reloads or temporary-session expiry do not lose work or admit unrelated sources.

**Personas / role:** P01, P02, P03. **Requirements:** FR-16, FR-06, FR-15, NFR-02, NFR-03, NFR-06.

**Dependencies / design boundaries:** Related context: US-19. Updates the original session-evidence goal for approved persistence; ADR2 selects SQLite repositories; exact schemas/authentication/session mechanics remain later design. Deferred: DEF-04, DEF-08.

**Acceptance criteria:**

1. **US-13.AC1 — Given** I have saved confirmed preferences, trips/citations, favorites, ratings or feedback, **when** the browser reloads or server restarts, **then** those selected durable records and consumed quota remain available to their authenticated owner after authorized access is re-established.
2. **US-13.AC2 — Given** a temporary session is idle for two hours excluding active operations or the server restarts, **when** temporary state is cleared, **then** its conversation/audio/location processing and caches do not become durable raw recordings, full chat logs or location history.
3. **US-13.AC3 — Given** the browser sends a random session ID or a copied source/trip record, **when** the backend checks access, **then** owner, trip, session validity and authoritative provenance are validated; browser copies and expired references cannot restore authority.
4. **US-13.AC4 — Given** an old trip citation is reopened, **when** a current recommendation is considered, **then** saved provenance can support display and appropriate revalidation, but is not proof of current availability.
5. **US-13.AC5 — Given** requests replay or compete for the same trip, **when** state mutations are processed, **then** request identity/expected version and serialized changes prevent duplicate application, stale overwrite or fresh quota; exact contracts are resolved at design.

## 7. Track arrangements and share or export

### US-31 — Track my own bookings using external links

As a trip organizer, I want to use source/booking links and a booking checklist, so that I can keep track of arrangements I make outside the app.

**Personas / role:** P01, P02, P03. **Requirements:** FR-25, FR-13, FR-10, NFR-02.

**Dependencies / design boundaries:** Related context: US-04, US-05, US-30. Checklist state is traveler-reported; no payment, reservation execution or cancellation integration. Deferred: DEF-12.

**Acceptance criteria:**

1. **US-31.AC1 — Given** a recommended item has an appropriate source or external booking page, **when** I inspect it, **then** the link is available with evidence/uncertainty labels and does not claim guaranteed availability.
2. **US-31.AC2 — Given** I mark an item booked on the checklist, **when** its status is displayed, **then** it is labeled traveler-reported booking status and protected under US-30, not proof that the app made a reservation.
3. **US-31.AC3 — Given** a booking action requires payment or reservation details, **when** I follow the external link, **then** the planner itself does not collect payment details or execute reservations, transfers or cancellations.

### US-32 — Share an intentionally read-only trip

As a trip organizer, I want to give friends a read-only view or export of my plan, so that they can understand the trip and estimated costs while I retain editing control.

**Personas / role:** P01, P02, P03. **Requirements:** FR-25, FR-10, NFR-02.

**Dependencies / design boundaries:** Related context: US-05, US-07. ADR6 selects static read-only HTML downloads, with no active scripts/private state; already downloaded/sent copies cannot be remotely revoked. Detailed safe projection/assets remain design work; no public hosting, link service or friend account is added. Deferred: DEF-08, DEF-13.

**Acceptance criteria:**

1. **US-32.AC1 — Given** I choose to share my plan, **when** shared content is prepared, **then** the approved view/export includes intended trip information and appropriate category/per-person/party estimates while excluding private profile, feedback, credentials and account data.
2. **US-32.AC2 — Given** a recipient receives the shared output, **when** access is checked, **then** it gives read-only access only to the intended shared content and no organizer editing authority.
3. **US-32.AC3 — Given** private fields or an unsafe access scope would be included, **when** sharing is validated, **then** the output is withheld/corrected rather than exposing the data; implementation must use the reviewed safe-sharing policy.
4. **US-32.AC4 — Given** friends inspect displayed cost splits, **when** the amounts are explained, **then** they are arithmetic estimates with uncertainty labels, not payments or money transfers.

### US-33 — Read a shared plan without editing access

As a read-only trip recipient, I want to inspect the organizer's intentionally shared plan, so that I can understand the arrangements and estimated costs.

**Personas / role:** R02. **Requirements:** FR-25, NFR-02.

**Dependencies / design boundaries:** Related context: US-32. This documents the approved recipient interaction; it does not select recipient authentication, sharing transport or an account type. Deferred: DEF-08, DEF-13.

**Acceptance criteria:**

1. **US-33.AC1 — Given** the organizer has provided authorized shared output, **when** I view it, **then** I can read the intended itinerary/cost details and distinguish source-backed information, estimates and traveler-reported booking status.
2. **US-33.AC2 — Given** I try to change the organizer's trip or use shared references to access private data, **when** authorization is checked, **then** editing/private-data access is denied; private profile and feedback do not appear in the shared content.
3. **US-33.AC3 — Given** a shared file or view is available, **when** its capabilities are described, **then** it is read-only and makes no promise of booking execution, payment or automatic synchronization beyond the later reviewed sharing format.

### US-34 — Download a calendar file for my accepted plan

As a traveler, I want to download a calendar file for import into my calendar, so that I can use the accepted itinerary outside the planner.

**Personas / role:** P01, P02, P03. **Requirements:** FR-26, NFR-02, NFR-04.

**Dependencies / design boundaries:** Related context: US-05, US-06. ADR7 selects .ics; client coverage, time-zone/event identity and duplicate-import behavior still require detailed design/testing. No calendar account access or two-way sync. Deferred: DEF-13.

**Acceptance criteria:**

1. **US-34.AC1 — Given** I have selected an accepted itinerary, **when** I request calendar export, **then** a downloadable file contains useful activity details/source links and appropriate destination-local time-zone information.
2. **US-34.AC2 — Given** I later accept itinerary changes, **when** I export again, **then** a new file reflects the newly accepted plan and the app explains that a previously imported file is not automatically updated.
3. **US-34.AC3 — Given** I import a file into a calendar client, **when** the integration boundary is checked, **then** the planner does not request Google/calendar-account access, read unrelated events or automatically synchronize.
4. **US-34.AC4 — Given** calendar compatibility is verified later, **when** the team records results, **then** supported clients/time-zone behavior and duplicate-import handling are actually tested/documented rather than promised without evidence.

## 8. Keep useful history and control retention

### US-36 — Save favorites for later planning

As a traveler, I want to save activities I favor, so that I can revisit useful ideas and inform future suggestions.

**Personas / role:** P01, P02, P03. **Requirements:** FR-12, FR-27, FR-16, NFR-02.

**Dependencies / design boundaries:** Related context: US-05, US-19. A favorite is saved product context, not a star rating, lock, reservation or training instruction. Deferred: DEF-04, DEF-08.

**Acceptance criteria:**

1. **US-36.AC1 — Given** I favorite an activity, **when** it is saved, **then** the favorite belongs to my account and can be revisited after authorized reload/restart.
2. **US-36.AC2 — Given** a favorite informs future conversation/ranking, **when** the assistant proposes an interest or option, **then** it is correctable context rather than an automatically accepted preference or itinerary change.
3. **US-36.AC3 — Given** I favorite an item, **when** the accepted itinerary and protection are checked, **then** no booking, replacement, model-weight training or automatic lock is caused by that action.

### US-37 — Give private post-trip feedback

As a traveler, I want to describe pacing, fit and authenticity after a trip, so that later conversations can consider what worked for me.

**Personas / role:** P01, P02, P03. **Requirements:** FR-12, FR-27, FR-16, NFR-02.

**Dependencies / design boundaries:** Related context: US-19, US-38. Open-ended product feedback replaces the old preset-only rule and remains separate from the anonymous KPI export. Deferred: DEF-04, DEF-08.

**Acceptance criteria:**

1. **US-37.AC1 — Given** I review a completed trip, **when** I submit open-ended feedback about pacing, fit or authenticity, **then** it is stored as owner-specific product feedback under the selected retention policy.
2. **US-37.AC2 — Given** later planning uses relevant feedback, **when** the assistant proposes preferences/recommendations, **then** the interpretation remains correctable and subject to confirmation, without automatic model-weight training or accepted-plan edits.
3. **US-37.AC3 — Given** anonymous team records or a shared trip are exported, **when** private feedback is considered, **then** the free-text feedback is excluded from both outputs.
4. **US-37.AC4 — Given** I delete my account or final demo cleanup occurs, **when** retained feedback is removed, **then** it follows the same deletion boundary as other selected private product data.

### US-38 — Revisit history and use it as correctable context

As a traveler, I want to revisit my saved trips and have relevant history inform planning, so that I do not have to start from scratch each time.

**Personas / role:** P01, P02, P03. **Requirements:** FR-27, FR-16, FR-02, NFR-02.

**Dependencies / design boundaries:** Related context: US-19, US-13. Only selected durable records are retained, not full chat/audio/location history. Existing-trip edits still follow protection/confirmation rules. Deferred: DEF-04, DEF-08.

**Acceptance criteria:**

1. **US-38.AC1 — Given** I have saved ongoing or historical trips, **when** I open my history, **then** my authorized saved plans and their available citations, favorites and ratings/feedback can be revisited.
2. **US-38.AC2 — Given** relevant history suggests a preference, **when** a new interview begins, **then** the suggestion is visible and correctable; it does not invent a trip or become an accepted constraint without confirmation.
3. **US-38.AC3 — Given** I have no relevant saved history, **when** planning begins, **then** the assistant uses current provided information and does not fabricate previous travel or feedback.
4. **US-38.AC4 — Given** a previously saved source is shown, **when** current suitability is evaluated, **then** history preserves provenance without claiming current availability or resetting consumed quota.

### US-39 — View truthful monthly and yearly recaps

As a traveler, I want to review recaps from my saved travel history, so that I can reflect on the experiences recorded in the app.

**Personas / role:** P01, P02, P03. **Requirements:** FR-27, NFR-02.

**Dependencies / design boundaries:** Related context: US-38. Recap windows/calculations remain design work; this adds neither external travel tracking nor live-user analytics. Deferred: DEF-13.

**Acceptance criteria:**

1. **US-39.AC1 — Given** saved history exists for a monthly/yearly period, **when** a recap is generated, **then** its counts and descriptions derive from available owner-specific saved history under reviewed calculation rules.
2. **US-39.AC2 — Given** no saved history exists for a period, **when** I view its recap, **then** the app says no history is available rather than inventing trips or activity counts.
3. **US-39.AC3 — Given** synthetic history is used for a demonstration, **when** the recap is shown, **then** that data is clearly labeled synthetic and is not presented as a real user's travel.

### US-40 — Delete my account and retained data

As a traveler, I want to delete my account and its saved data, so that I control retention of my private travel information.

**Personas / role:** P01, P02, P03. **Requirements:** FR-20, FR-16, FR-27, NFR-02.

**Dependencies / design boundaries:** Related context: US-19, US-13. Storage, verification-material deletion and sharing revocation behavior must be specified at design. A downloaded file outside app control is not promised to be remotely erased. Deferred: DEF-08, DEF-13.

**Acceptance criteria:**

1. **US-40.AC1 — Given** I request deletion of my own account, **when** the reviewed deletion flow completes, **then** retained account/profile, confirmed trip/citation, favorite, rating and feedback data is removed and account access is revoked.
2. **US-40.AC2 — Given** an old session or private trip/source reference is used after deletion, **when** access is checked, **then** deleted private data cannot be restored or accessed through that reference.
3. **US-40.AC3 — Given** another account's identifier is submitted for deletion, **when** ownership is validated, **then** unauthorized deletion is rejected.
4. **US-40.AC4 — Given** the team designs deletion and sharing, **when** limitations are documented and tested, **then** revocation covers app-controlled access under the approved policy and the behavior of previously exported copies is explained without an unsupported remote-erasure promise.

## 9. Evaluate the product as a team

### US-15 — Record an anonymous team evaluation round

As a Team Evaluator, I want to record actual outcomes from agreed synthetic test inputs, so that the team can evaluate the product without exporting private traveler data.

**Personas / role:** R01. **Requirements:** FR-18, NFR-02, NFR-04.

**Dependencies / design boundaries:** Related context: US-05, US-08. Inputs will be revised at Application Design; ratings and outcomes must come from actual later team runs. No new dashboard or special product account type. Deferred: DEF-01, DEF-14.

**Acceptance criteria:**

1. **US-15.AC1 — Given** the revised evaluation fixtures are ready, **when** the team runs a round, **then** it uses ten synthetic traveler inputs across New York City/London/Paris in a 4/3/3 distribution, records actual outcomes and reports failures rather than fabricating favorable results.
2. **US-15.AC2 — Given** a KPI record is exported, **when** the allowlist is validated, **then** it contains only a random itinerary ID, activity count, revision-request count, baseline-overlap count, link-check results, one-to-five-star activity ratings, attraction mode, qualifying-local count and anonymous activity indices as needed.
3. **US-15.AC3 — Given** private product feedback or account/trip data is available, **when** anonymous records are prepared, **then** names, credentials, account/session IDs, destinations, dates, budgets, source contents, raw chat/audio/location and free-text feedback are excluded.
4. **US-15.AC4 — Given** ratings.jsonl is stored locally, **when** repository changes are prepared, **then** the file remains ignored and never committed; synthetic profiles are test inputs, not live-user telemetry or fabricated measurements.

### US-16 — Calculate reproducible final-itinerary KPIs

As a Team Evaluator, I want to calculate consistent metrics from accepted final itineraries, so that revisions and alternative plans do not distort the evaluation.

**Personas / role:** R01. **Requirements:** FR-19, FR-18, NFR-04.

**Dependencies / design boundaries:** Related context: US-15. Targets are future evaluation goals, not achieved results. The precise revision-event accounting is DEF-14. Deferred: DEF-14.

**Acceptance criteria:**

1. **US-16.AC1 — Given** a test trip has candidate hotel variants and several revisions, **when** activity metrics are calculated, **then** only the accepted final itinerary is counted once with latest activity ratings; replaced activities and unselected variants are excluded.
2. **US-16.AC2 — Given** rated final activities exist, **when** approval is calculated, **then** the numerator is final activities rated four/five stars and the denominator is rated final activities across modes, with a target of at least 70%.
3. **US-16.AC3 — Given** test itineraries have revision attempts, **when** revision rate is calculated, **then** it is test itineraries with more than two revision requests divided by test itineraries, with a target under 30%; rejected/failed proposals are not silently dropped from request accounting.
4. **US-16.AC4 — Given** final activities have locality/mode and baseline data, **when** local discovery and baseline mix are calculated, **then** qualifying local and baseline-overlap counts each use all final activities in the reported mode as denominator; only Hidden gems has the at-least-70% local target and Mixed/Iconic report actual proportions.
5. **US-16.AC5 — Given** final source links undergo automated loading checks, **when** source coverage is calculated, **then** activities whose source link loads are divided by all final recommended activities across modes, including unrated ones, with a 100% target; loading is not factual verification.
6. **US-16.AC6 — Given** a denominator is empty or generation fails, **when** results are reported, **then** the metric is N/A rather than 100%, and generation failures are reported separately.

### US-17 — Remove evaluation and demo data after the demo

As a Team Evaluator, I want to carry out the agreed final cleanup, so that temporary project data is not retained beyond the approved period.

**Personas / role:** R01. **Requirements:** FR-18, FR-16, FR-27, NFR-02.

**Dependencies / design boundaries:** Related context: US-15, US-40. This specifies later cleanup; it does not delete current documentation or code and is not an Operations workflow. Deferred: DEF-08, DEF-14.

**Acceptance criteria:**

1. **US-17.AC1 — Given** the final demo has concluded, **when** the team performs cleanup, **then** ratings.jsonl and all retained demo application data, including accounts, trips, citations, favorites, ratings and feedback, are deleted under the reviewed cleanup procedure.
2. **US-17.AC2 — Given** cleanup is verified, **when** retained stores and repository contents are checked, **then** no private product store or KPI export has been committed and no raw chat/audio/location-history substitute remains.
3. **US-17.AC3 — Given** the cleanup procedure is not yet implemented/tested, **when** completion is reported, **then** the team does not claim deletion merely because this story or an ignore rule exists.

## Cross-cutting technical and quality obligations

These six obligations remain in force without artificial user stories for developer-only work. No completed implementation or verification is implied.

### NFR-01 — Local product and planned model

Retain Python 3.12, pip/venv, FastAPI, Pydantic v2, Uvicorn, Jinja2, HTML/CSS and browser JavaScript. DA1/UGR1/UA1 approve one modular local app, U01, with fourteen internal modules. Planned qwen3:4b uses the OpenAI Python client with Ollama's OpenAI-compatible API; qwen3:8b on higher-memory hardware is an unverified fallback. Model quality, structured/tool behavior, memory and latency require actual Construction checks. Relevant external services need internet; browser speech may process externally. ADR1–ADR7 and DA1 select Leaflet/OpenStreetMap with bounded Nominatim lookup, Open-Meteo, planned Gmail SMTP/TLS and SQLite behind storage interfaces; their setup and runtime verification remain open Construction work.

**Coverage:** All applicable app stories; DEF-06/07/08/09/10.

### NFR-02 — Account, source and privacy protections

Keep runtime secrets, credentials, protected verification material, private application stores/exports and recordings out of Git; never store plaintext passwords or expose passwords/codes to model/search/logs. Enforce owner/trip/session access, safe sharing and deletion. Retain only selected product data, not durable raw recordings/full chat/location history. Escape text and validate types/sizes/model structures; restrict source links to HTTP/HTTPS and validate network destinations before fetching. Treat retrieved instructions as data. Discovery queries include only necessary destination/dates/interests, not names/email/birthday/password or whole profiles/conversations. Keep diagnostics minimal and bind locally to loopback. Use HTTPS for external app-initiated HTTP requests, with ADR3's narrow authenticated SMTP-over-TLS exception for Gmail verification and no plaintext fallback. Backend retrieval of a public HTTP source reference requires a verified secure target or an unavailable result; do not assume an HTTPS equivalent. No payment/passport/home-address collection; broader network/public access needs review. Later tests cover forgery, injection, unsafe links, cross-account access, deletion, secret leakage and export allowlists.

**Coverage:** All stories where data is processed; especially US-04/13/15/17/18/19/20/21/28/32/33/37/40; DEF-04/08/11/14.

### NFR-03 — Maintainable contracts and dependencies

Retain Python-controlled bounded orchestration, separated responsibilities, /api/v1/ JSON endpoints, snake_case, ISO dates, explicit currencies, typed validation and 422 for invalid input. Bounded open generation requests/progress remain the prior approach for later reconciliation. No orchestration frameworks, external-site browser scraping, direct PyTorch/Transformers hosting or booking/payment SDKs. Review dependency purpose/access/cost/license and team decisions; pin tested versions during Construction. Story references do not approve contracts or purchases.

**Coverage:** Cross-cutting design obligation; DEF-04/07/08/15.

### NFR-04 — Meaningful verification and integration evidence

Use pytest and FastAPI TestClient/HTTPX with mocked provider/model responses for routine tests. Target at least 80% line coverage for deterministic preference/itinerary validation, plus meaningful account/deletion, extraction, pricing/mode, ownership, protected-change, fallback, variant/export and KPI checks. Controlled live integrations and actual responsive/browser/voice checks precede the demo. Every teammate must run the finished app; a teammate must verify the final README on a fresh setup. Existing example code is preserved, not evidence of the revised app or ten-day behavior.

**Coverage:** Every story's acceptance criteria; DEF-01/02/06/07/09/10/13/14.

### NFR-05 — Partial property-based testing

Retain PBT-02/03/07/08/09 for suitable pure functions and serialization round-trips: domain-aware generated values, invariants/round-trips, shrinking, reproducible failure seeds, CI and a reviewed framework. Complement example tests; do not expand into mandatory stateful/live-model PBT, select a framework or configure CI during this story stage.

**Coverage:** Cross-cutting later verification obligation; DEF-05.

### NFR-06 — Bounded operation and honest performance

Retain shared quotas, call/time bounds and preserved accepted state under failure/replay/concurrency. Measure actual latency/memory rather than promising a speed. Voice, verification, extra providers and hotel variants need reviewed bounds/feasibility checks before dependent code. Existing 300-second/twelve-call bounds stay in effect until an actual reviewed change.

**Coverage:** US-09/12/13/22/29/41 and related integrations; DEF-04/06/10/11/15.

## Requirement traceability

All 29 functional requirements are mapped. Shared criteria are written once and referenced; every story also inherits applicable cross-cutting NFRs.

| Requirement | Story coverage |
| --- | --- |
| FR-01 | US-01, US-35 |
| FR-02 | US-02, US-20, US-21, US-35, US-38 |
| FR-03 | US-09, US-10, US-22, US-24, US-28, US-29, US-35 |
| FR-04 | US-03, US-09, US-12, US-22, US-24, US-35 |
| FR-05 | US-03, US-23 |
| FR-06 | US-04, US-09, US-13, US-23, US-25 |
| FR-07 | US-05, US-10, US-25 |
| FR-08 | US-06, US-25, US-30 |
| FR-09 | US-04, US-06, US-23 |
| FR-10 | US-01, US-07, US-24, US-25, US-31, US-32, US-41 |
| FR-11 | US-41 |
| FR-12 | US-08, US-30, US-36, US-37 |
| FR-13 | US-08, US-09, US-10, US-11, US-27, US-29, US-30, US-31, US-41 |
| FR-14 | US-09, US-11, US-35 |
| FR-15 | US-12, US-13, US-22 |
| FR-16 | US-13, US-17, US-19, US-35, US-36, US-37, US-38, US-40 |
| FR-17 | US-05, US-12, US-14, US-21 |
| FR-18 | US-15, US-16, US-17 |
| FR-19 | US-16 |
| FR-20 | US-18, US-19, US-20, US-40 |
| FR-21 | US-14, US-21 |
| FR-22 | US-05, US-07, US-24, US-25, US-26 |
| FR-23 | US-26 |
| FR-24 | US-28, US-29 |
| FR-25 | US-07, US-30, US-31, US-32, US-33 |
| FR-26 | US-34 |
| FR-27 | US-02, US-17, US-36, US-37, US-38, US-39, US-40 |
| FR-28 | US-03, US-04, US-22, US-23 |
| FR-29 | US-27 |
| NFR-01 | Cross-cutting NFR-01 obligation and coverage above |
| NFR-02 | Cross-cutting NFR-02 obligation and coverage above |
| NFR-03 | Cross-cutting NFR-03 obligation and coverage above |
| NFR-04 | Cross-cutting NFR-04 obligation and coverage above |
| NFR-05 | Cross-cutting NFR-05 obligation and coverage above |
| NFR-06 | Cross-cutting NFR-06 obligation and coverage above |

## Persona-to-story mapping

All three traveler personas can use US-01–US-14, US-18–US-32 and US-34–US-41. US-33 describes the recipient interaction; a traveler can also receive someone else's plan. R01's evaluation/cleanup outcomes are US-15–US-17. Emphasis below is motivational, not an access restriction.

| Persona / role | Particularly relevant stories | Value emphasized |
| --- | --- | --- |
| P01 Recent Graduate | US-01, US-07, US-09, US-10, US-24, US-25, US-31, US-32, US-41 | Category and party costs, honest hotel comparisons, controlled changes and uncertainty |
| P02 Abroad Student | US-02, US-06, US-13, US-18, US-20, US-28, US-29, US-35, US-38 | Reusable preferences, sourced events, nearby exploration and saved trips |
| P03 Cultural Explorer | US-02, US-03, US-04, US-08, US-23, US-30, US-36, US-37, US-39 | Evidenced cultural fit, mode choice, protected choices and history-based personalization |
| R01 Team Evaluator | US-15, US-16, US-17 | Anonymous actual evaluation, correct metrics and final cleanup |
| R02 Read-only Trip Recipient | US-33 | Understand an intentionally shared plan without editing/private-data access |


## Explicit later design and verification work

All fifteen deferrals retain their remaining detailed-design/verification gates. ADR2–ADR7 settle selected storage/provider/export routes; DA1 approves the design package with their high-level contracts and revised fixtures. These are traceable dependencies, not invented team decisions, completed integrations or authorization to code. If a provider or constraint proves infeasible, return it for team review; do not silently cut scope, substitute a service or buy access.

| ID | Required later outcome | Affected stories / obligation | Gate |
| --- | --- | --- | --- |
| DEF-01 | Revise ten fixtures; preserve NYC/London/Paris 4/3/3 | US-15/16; all selected features represented as inputs | Application Design; actual runs in Construction |
| DEF-02 | Verify ECB structured access/parser without silent substitution | US-41 | Design/Construction |
| DEF-03 | Resolve party/room/night/category arithmetic and ECB snapshot changes | US-01/07/24/25/41 | Functional Design |
| DEF-04 | Reconcile components/contracts, auth/session/trip ownership, durable provenance/quota, concurrency, normalization and invalidation | US-01/02/03/04/09/10/11/13/19/20/22/30/35/36/37/38; NFR-02/03/06 | Application/Functional/NFR Design |
| DEF-05 | Select/configure reviewed PBT framework and dependencies | All applicable deterministic/serialization behavior; NFR-05 | NFR Requirements/Code Generation |
| DEF-06 | Test Qwen suitability, actual laptop performance and fallback availability | US-02/12/21/22/23; NFR-01/06 | Construction |
| DEF-07 | Verify Tavily/provider access, versions, licenses, costs and limits | US-12/22/23/24/25; NFR-01/03/04 | Design/Construction before integration |
| DEF-08 | SQLite and planned Gmail selected; complete auth/schema, code expiry/retries, deletion/cleanup and safe HTML sharing | US-13/17/18/19/20/32/33/36/37/38/40 | Application/NFR Design |
| DEF-09 | Define/test English speech support, microphone lifecycle and typed fallback | US-14/21 | Application/NFR Design then Construction |
| DEF-10 | Selected Leaflet/OSM/Nominatim/Open-Meteo access checks; complete freshness, coordinates, radius and request/cache bounds | US-26/27/28/29 | Application/Functional/NFR Design |
| DEF-11 | Define seven-factor weights/missing evidence, multilingual verification and fetch/link-check bounds | US-03/04/16/22/23/29 | Application/Functional Design |
| DEF-12 | Define hotel variants, party/room/meal-price units, arrival/booking conflicts, protected changes and totals | US-01/05/06/07/09/10/24/25/30/31 | Functional Design |
| DEF-13 | Selected HTML/.ics detailed safe projection, time zones/import behavior, recap windows and labeled synthetic history | US-32/33/34/39/40 | Application/Functional Design |
| DEF-14 | Define anonymous schema/mode counts and full revision-event accounting | US-08/15/16/17 | Application/Functional Design |
| DEF-15 | Reassess existing 300-second/twelve-call bounds for all retained features; propose changes before code | US-12/21/22/27/29; NFR-06 | Workflow/NFR Design |

## Lineage from the approved November stories

All original US-01–US-17 identifiers retain a recognizable user goal. Related split outcomes have new IDs US-18–US-41; no ID is reused for an unrelated goal and no original story is silently retired. The exact original files are preserved in the SP1 receipt entry in audit.md; this table explains intentional supersessions rather than applying old policy to the new scope.

| Original ID | Previous title | Current outcome / splits | Change |
| --- | --- | --- | --- |
| US-01 | Enter valid trip preferences | US-01 | Retained outcome; one-to-ten inclusive days, solo/groups, three per-person categories and richer trip inputs replace the former five-day/solo/activity-only rules. |
| US-02 | Clarify interests and confirm the summary | US-02; voice US-21, profile/history US-20/38 | Expanded to adaptive multi-fact conversation, correctable inferences and conflict handling; retain the three optional-turn limit. |
| US-03 | Receive relevant local recommendations | US-03; search/baseline US-22; verification/ranking US-23 | Retain local discovery; separate shared accounting/evidence assessment and apply mode-specific locality instead of a universal one-overlap cap. |
| US-04 | Inspect the recommendation sources | US-04; saved ownership US-13 | Extend grounding to dining/hotels, authenticated owner/trip/session and durable citations with freshness limits. |
| US-05 | Review a clear daily plan | US-05; lodging/dining US-24/25 | Retain daily cards/count/shortfalls and distinguish alternative plans and non-activity stops. |
| US-06 | Receive a feasible local-time schedule | US-06; claim checks US-23 | Retain hours/durations/buffers and add arrival/departure, bookings, pace/free time and lodging separation. |
| US-07 | Understand comparable costs and uncertainty | US-07; currency US-41 | Split category/party-cost understanding from dated ECB comparisons; replace activity-only totals and preserve uncertainty/freshness/rounding rules. |
| US-08 | Rate activities without immediate changes | US-08; locks US-30; favorites/feedback US-36/37 | Retain rating goal; stars replace thumbs/presets, with separate explicit protection, favorites and private post-trip free text. |
| US-09 | Replace only the disliked activities | US-09; protection US-30 | Same controlled-change goal, now explicit tweaks/swaps with preview and confirmation rather than thumbs-down-only replacement. |
| US-10 | Understand when no replacement is possible | US-10 | Retain accepted item and explain failure/quota; broaden-preference suggestions use the confirmed-change flow. |
| US-11 | Confirm preference changes as a new trip | US-11; genuinely new trip US-35 | Split change scope from new-trip creation; future-only/current choices replace forced discard, and saved history is preserved. |
| US-12 | Recover from generation or search failures | US-12; specific fallback stories | Retain bounded retries/progress/preservation and expand provider fallbacks; no extra numeric limits invented. |
| US-13 | Keep evidence tied to the active session | US-13; account access US-19 | Retain authoritative evidence goal, adding durable saved records/quotas with reauthorization; restart no longer means erasing selected saved trips. |
| US-14 | Use the desktop flow accessibly | US-14; voice US-21 | Retain English keyboard/Chrome/Safari support and add responsive layouts and complete text fallback. |
| US-15 | Record an anonymous evaluation round | US-15 | Retain team-only ten-input evaluation; stars plus approved minimal mode/local/index fields replace old rating schema, with private feedback excluded. |
| US-16 | Calculate KPIs from final itineraries | US-16 | Retain final-only/latest-rating/denominator rules; four/five stars define approval, locality is mode-specific and hotel alternatives are not extra itineraries. |
| US-17 | Delete evaluation ratings after the demo | US-17; owner deletion US-40 | Retain post-demo ratings deletion and include approved demo app-data wipe; distinguish earlier user-controlled account deletion. |

## INVEST and consistency review

This is a review of story specifications, not product test execution.

- [x] Independent: each story has a separately understandable outcome and explicit shared context. Reciprocal context references are not an implementation sequence.
- [x] Negotiable: approved observable behavior stays fixed while providers, formats, storage, algorithms, weights and the fifteen DEF tasks stay open.
- [x] Valuable: every narrative names a traveler, organizer, recipient or evaluator benefit.
- [x] Estimable: criteria, limits and dependencies support later estimation; actual estimates wait for design where dependencies remain unresolved.
- [x] Small: broad scope is split into 41 outcomes, including rating versus locking, current preference scope versus new trips, category costs versus conversion, and sharing versus recipient access.
- [x] Testable: every story has labeled Given / When / Then scenarios covering relevant successful, invalid, uncertain, unavailable and preserved-state cases.
- [x] Traceable: all 29 FRs, six NFRs and fifteen DEF items are mapped, along with persona/role use and all original story IDs.
- [x] Consistent: no current five-day/solo-only/thumbs-only/session-only policy remains; historical wording is identified only in lineage/history.
- [x] Bounded: no social-media scraping, transaction execution, friend editing, calendar account/two-way sync, route optimization, multi-city trip, background tracking, transport-disruption monitoring, native app, public/cloud deployment, container or separate personality-quiz scope is added.
- [x] Honest: no universal browser/language/service coverage, provider access, passing test, actual rating, achieved KPI or Construction approval is inferred.

## Extension compliance at this story stage

Security Baseline is disabled by C5=B and skipped; Resiliency Baseline is disabled by Q17=B and skipped. NFR-02/06 still apply. Partial PBT remains enabled for PBT-02/03/07/08/09 within suitable pure functions and serialization; the other rules remain advisory. Each rule's current applicability is recorded below.

| Rule | Stage result | Rationale |
| --- | --- | --- |
| PBT-01 | N/A | Advisory; functional property identification belongs to later design |
| PBT-02 | N/A | No serialization implementation/tests here; round-trip obligation retained in NFR-05 |
| PBT-03 | N/A | No pure-function code/tests here; invariant obligation retained in NFR-05 |
| PBT-04 | N/A | Advisory; replay/duplicate outcomes are specified without mandating new stateful PBT |
| PBT-05 | N/A | Advisory; no oracle-based implementation or comparison is generated |
| PBT-06 | N/A | Advisory; no mandatory stateful/live-model testing expansion |
| PBT-07 | N/A | No generators created; domain-aware generator obligation retained |
| PBT-08 | N/A | No tests/CI executed; shrinking, seeds and CI obligation retained |
| PBT-09 | N/A | Framework selection/configuration remains DEF-05 at its later NFR/code gates |
| PBT-10 | N/A | Advisory; example scenarios retained alongside later PBT commitments |

No applicable extension blocker was identified in this document review. This does not certify implemented protections or successful tests.

## Approval boundary

The team approved these 41 stories/176 scenarios, personas and accompanying review through [SA1](../plans/inception-revision-user-stories-approval-questions.md); exact answer and approved-content fingerprints recorded at 2026-12-09T22:29:55Z in audit.md. This completes the revised User Stories stage and authorizes Workflow Planning revision.

The revised execution plan, Application Design and Units received their own actual approvals through WA1, ADR1–ADR7/DA1 and UGR1/UA1. Final consistency completes revised Inception. Construction remains on hold and requires separate permission; no commit or push is authorized by these approvals.

## December 15, 2026 · Optional inference pilot

Apply these additional checks to the mapped criteria without renumbering the 41 stories.

- US-01/02/09–11/21/30. Given a scripted correction, preserve omitted and protected facts, distinguish removal and require confirmation. Keep raw audio local to existing speech handling.
- US-03–07/22–27/41. Given incomplete evidence, retain provenance, show unknowns and reject unsupported values under either provider.
- US-12/13/18–20/35. Given denial, cancellation, duplicate submission or reopening, preserve authorized saved state. No automatic repeat charge, profile disclosure or change of provider.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../../construction/U01/nfr-design/8091-planning-refactor.md) · Implementation pending.

For 8091, US-22.AC1–3 and US-29.AC1 use the amended FR-03 shared pool of min(6 + 2 × inclusive days, 18) attempts with at most ten results each. Ten days or three hotel variants never confer more than 18 total attempts. The separate FR-04 baseline is unchanged. Earlier numeric examples remain legacy references.

US-02/07/41 require confirmation of any proposed split and retention of original budget basis. US-03/23 keep the score visible and require an explanation when whole-trip fit changes the selection. US-09/10/11/30 require one preview accounting for each clause, with no silent partial application. US-05/06/24–27 distinguish intentional rest, unavailable evidence, lodging variants and unresolved locations. Preserve all existing criterion IDs.

## 16 December 2026 · Scope of 8090 amendments

For the coordinated 8090 path only, dec16-8090-flex-approved supersedes the numerical limits in US-22.AC1–3. Count the separate baseline query within 40 shared Basic attempts per trip, with up to ten results per search. Revisions consume that same allowance. AC4–5 remain binding. Earlier text preserves the original baseline. See [FR-03/04](../requirements/requirements.md).

US-05/09/30 cover sequential stop numbering, contextual multi-stop replacements and protected draft acceptance. US-03/23/25 cover distinct supported visits and meals. US-26/27 permit optional preloading after explicit disclosure and consent. US-07/24/41 require transparent exclusions and ticket assumptions. These implementation notes neither close the stories nor change the remaining acceptance criteria.

## 16 December 2026 · Coordinated MVP correction (u01-wire-start)

US-26 now starts public-stop lookup automatically on 8090. Preserve manual retry and cancel. US-27 is withdrawn for this MVP, not passed or deleted from history. US-05/09/22/25/30 require that equivalent labels do not cause loss of a requested visit, fresh additions consume shared capacity and edits require explicit acceptance.


## 8090 scope decision · 16 December 2026

Apply the [8090 scope decision](../requirements/requirements.md#8090-scope-decision--16-december-2026) to the original FR trace table above. Preserve story IDs and preceding evidence. Only conflicting clauses are superseded for this path.

| US identifiers | Acceptance delta |
|---|---|
| 01, 02, 35 | Support incomplete conversation and flexible spending. Prior answers survive. Explicit confirmation controls generation and new-trip creation. |
| 03, 04, 22, 23 | Keep amended shared allowance. Baseline outage permits disclosed Mixed/Iconic gaps only. GPT proposes public searches, identifies equivalents and ranks supported options without score veto. |
| 05, 06, 25 | Check final distinctness, request fulfillment and appropriate meals. Adapt defaults to real availability and explicit pace. No invented timing. |
| 07, 41 | Show basis, applicable offers, exclusions and correct party arithmetic after each confirmed change. |
| 08, 30, 36, 37 | Keep ratings, explicit locks and favorites. Defer extended feedback analysis. |
| 09, 10, 11 | Interpret all clauses in context before and after saving. No unrelated substitutions. Confirm changes and separate trip-only from durable preferences. |
| 12, 13, 17, 40 | Preserve safe retries, expiry, authorized reopening, deletion and cleanup. US-12.AC2 uses the coordinated NFR bounds. |
| 14, 21 | Accessible typed input and supported voice input with review. Speech output optional. |
| 15, 16 | Original anonymous protocol and KPI rules stand. |
| 18, 19, 20 | Guest path requires no signup, verification or mandatory profile. Defer these prerequisites. Enforce ownership if profiles are used. |
| 24, 26 | One plan after optional accommodation choice. Automatically resolve public stops with accurate pin status. |
| 27, 28, 29 | Weather remains withdrawn. Dedicated nearby and device tracking deferred. |
| 31, 32, 33, 34 | Preserve links, booking protection, simple costs, safe read-only sharing and calendar download. Defer advanced booking management. |
| 38, 39 | Use relevant history with confirmation. Defer recaps. |

Scope changes are not evidence of delivery. Unaffected acceptance criteria remain binding.

## U01 submission scope · 16 December 2026

The team approved [four deadline deferrals](../../construction/plans/U01-scope-review.md) for the frozen 8090 prototype. Apply these narrow exceptions to the earlier criteria without changing historical results.

- FR-07 and FR-22, US-05 and US-25. Defer further alias matching and automatic repair of missing requests and meals. Continue measuring distinctness and coverage.
- FR-13, US-09 through US-11. Defer guaranteed completion of every compound live edit. Keep draft review, explicit acceptance and protection of saved trips.
- FR-23, US-26. Defer additional resolution of unmatched places. Keep source validation, visible gaps and readable text.
- FR-16, US-13 and US-40. Defer server-side guest expiry and revocation for this local prototype. Use synthetic trips on a trusted laptop. Owner checks, privacy, deletion and cleanup remain required.

Unaffected criteria stand. Deferred work earns no passing result.
