# U01 Implementation verification at 2026-12-13T23:29:43Z

This is pre-approval evidence for the current Step 8 implementation. Formal Build and Test has not started.

### Approval trail

The [audit](../../../audit.md) records each decision below. Dates and times are UTC. The code-plan approval authorizes implementation only.

| Decision | Recording time | User direction |
| --- | --- | --- |
| Functional Design | 2026-12-10 20:10:48 | Continue to Next Stage |
| NFR Requirements | 2026-12-10 20:28:38 | Next stage |
| NFR Design | 2026-12-12 01:01:53 | Approve NFR Design and continue to Infrastructure Design |
| Infrastructure Design | 2026-12-12 01:04:33 | Approve infrastructure design and proceed to Code Generation |
| Code Generation plan | 2026-12-12 01:08:13 | Approve the U01 Code Generation Plan |

### Automated evidence

Python 3.12.16 on the reference Mac ran the copied source and tests with cached dependencies. The equivalent command in an activated environment is `python -m pytest -q --tb=short --hypothesis-seed=5940 --cov=travel_planner --cov-report=term-missing`. All 76 tests passed in 8.48 seconds. Starlette warned about the deprecated HTTPX TestClient integration. Overall coverage was 81% (2,406 of 2,967 statements). Preferences and validation together covered 152 of 182 statements (83.5%). Preferences alone reported 72%, evidence validation 68%, plan validation 88% and schedule validation 90%. Review the exact NFR denominator before closing coverage. The run used the existing environment and does not establish a fresh install, CI, live provider reliability or team ratings.

### Live evidence and gaps

- A four-day Paris preview on port 8023 matched the Louvre, scheduled eight experiences and eight meals, and estimated USD 193.14–196.38 per person for priced stops. Five stops lacked prices. All 16 stops displayed unverified hours. This is a schedule proposal with incomplete evidence. Generation took several minutes including a retry.
- Earlier checks recorded live map markers and forecast coverage, three calendar events inserted into a dedicated test calendar, and a manual citation check. Automated link verification encountered DNS failure.
- A user confirmed dictation worked. Typed assent still repeats the Rome review prompt. A full account workflow and the ten-case evaluation are outstanding. See the [run sheet](team-evaluation-run-sheet.md) and [environment record](environment-verification.md).
- Confirm story-by-story coverage, privacy cleanup, PBT and performance obligations, clean installation and team review before seeking code approval. Preserve any failures when preparing the later formal build summary.

Related evidence covers [business logic](business-logic-summary.md), [API](api-summary.md), [persistence](repository-summary.md) and [browser behavior](frontend-summary.md).

## 8091 R1–R3 offline handoff

16 December 2026 · U01 Code Generation · Step 8.13, steps 1–13. [Decision](../../plans/U01-8091-review.md) and [sequence](../../plans/U01-code-generation-plan.md#interactive-refactor). Local working files only. Historical trials retain their original denominators and outcomes.

### Implementation and boundaries

- R1 routes agent prose through TravelerTurn for intake, clarification, questions and revisions. The browser sends the full message, focused visit and working version. Only explicit controls confirm and discard. Active facts, needs, scope, strength, frequency, party components and proposed allocation replace old chat as planning input. The model proposes location and zone, with local IANA and territory validation. The application refuses inconsistent counts and preserves unrelated facts. A model-proposed split requires confirmation. Draft data stays separate from accepted evidence. Owner, version, report, command receipt and server-held token bind the revision. The initial preview remains available until acceptance. Earlier snapshots without the new traveler state remain readable but require a new trip for agent edits.
- R2 separates structural feasibility from request and day coverage. Scores use existing weights. Unsupported factors remain unknown. Scores never decide inclusion. Evidence links bind need, source and feature to a candidate. Meals cannot stand in for cultural visits. Rest dates require an active traveler instruction. Safety checks retain exclusions, group constraints, dates, buffers, price ceilings and protected visits. Partial drafts list gaps. A retained draft with interrupted review stays partial.
- R3 isolates the old keyword edit router, single-target classifier, count-driven search prompts and tool-free review. The agent proposes query, selection, arrangement, change set and review. The independent baseline, source checks, quotas, time and expenditure admission remain server owned. The registry separates sources, named branches, published sessions and proposed occurrences. Optional facts can be omitted. Batch results identify individual failures. Scope checks deny unauthorized geography. The existing model transport, financial checks, storage schema and validation helpers are reused where their contracts suffice. No second implementation of those helpers was added.
- The approved pin remains GPT-5.4 mini for this path. No running application was relaunched. No model default changes. Qwen stays available for recovery. No commit, publication, merge, financial change, credential use or live dispatch.

### Browser evidence

Used the actual Trotters HTML, JavaScript and FastAPI application on temporary loopback port 18763 with temporary SQLite and isolated structured replies and research records from tests/integration/test_preview_workflow.py. Startup used the test socket guard, a self-only content policy, no account endpoint, no exchange feed and a visible offline label. The temporary server is stopped. No external provider, tile, mail or weather access. Fixture names and answers below are fictional. They demonstrate integration only.

The traveler described three adults in York on 12 June 2030 with booked lodging, printmaking, pancakes and USD 120 each excluding accommodation. “Actually just two adults” updated the visible summary to two. The scripted split was 70 activities, 50 food and zero lodging. The fixture supplied the zone. No traveler-supplied zone, coordinates or establishments.

| Time | Initial preview | Compound preview and saved v2 | Saved v3 after move and reload |
| --- | --- | --- | --- |
| 10:00 | Willow Print Studio | Unchanged | Unchanged |
| 12:00 | Harbor Pancake House | Unchanged | Unchanged |
| 14:00 | Empty | Indigo Exhibition Hall | Moved to 15:00 |
| 18:00 | Cedar Pancake Kitchen | Amber Table | Amber Table |

All visits lasted 60 minutes. The original showed Partial itinerary with one activity. “I don't want every meal to be pancakes. Keep lunch, replace dinner and add a gallery.” produced a visible removal, two additions and a once-only wish. Amber Table survived a 7.5/100 score versus a 37.5/100 registered food option. Four unknown prices remained unknown. Ready described request coverage, never confirmed affordability or map precision.

1. POST /sample/interview twice, then /sample/interview/preview. Baseline, research, submit_candidates, proposal and review produced three stops. Seven of eight discovery attempts remained.
2. POST /sample/trips/{id}/draft before first save. One interpretation, targeted research, batch, proposal and review. One run accepted this draft directly and reopened it. In the final combined run, discard restored the original, then /accept saved v1. Reload restored three stops.
3. Repeat the compound edit from v1. The same scoped change appeared. The prior discarded search still counted. Five attempts remained after three searches plus the separate baseline. The original card labels its historical balance at preview time. /save-draft accepted v2. Reload via /sample/saved showed all four stops. The question “Why printmaking?” returned an answer without a draft or schedule change.
4. Preview a gallery move, discard to 14:00, repeat and explicitly save. Refresh reopened v3 at 15:00 with the other three visits intact. A separate protected-booking guard test rejected removal. The browser lunch was preserved by scope, not presented as an actual reservation.

### Failures and checks

Final offline run with Python 3.12 and pytest --hypothesis-seed=5940 passed 405 tests in 13.23 seconds. One Starlette TestClient deprecation warning remains. The isolated tests include a strict request construction check before the mocked response boundary. Real transport and reasoning were not exercised.

During implementation, corrected a snapshot variable error, a lost link on frequency change, original preview loss on first-save revision, candidate arrays incorrectly narrowed to venue ID strings, and a stale discard notification. An early browser mouse action did not reach the server. Keyboard activation and a later mouse build both succeeded. Both restore notifications were rechecked. No ordinary rehearsal limit bound. A three-turn override hit planning turn limit first and preserved the checked draft with an incomplete review warning. Duplicate call IDs, an unoffered geography call and a malformed schedule were repaired in a separate isolated run, including a review-stage research call. A malformed batch sibling did not erase valid candidates.

Operator variables TROTTERS_AGENT_TURNS, TOOLS, REPAIRS and SECONDS (each prefixed TROTTERS_AGENT_) can reduce the respective 11, 32, 3 and 180 defaults. One model turn remains available for edit interpretation within twelve. Existing stricter transport, credit, ledger and admission bounds still apply. Verified trip-wide discovery ceilings of 8, 14 and 18 for one, four and ten days plus an independent baseline. No quota change grants spend. No real cost, timing, search quality or reliability can be inferred.

### Residual risks and next decision

Natural interpretation, truthful fit explanations, multilingual branch and session disambiguation, model response sizes, long-trip completion and quality of independent research remain unproven. The source check establishes a cited phrase, not semantic entailment. Ambiguous listings still use conservative identity checks. Published session parsing covers supported formats only. Old records are not migrated. A question uses current supplied context. Research for an addition is available through planning. Discard does not publish the draft's new evidence, so repeating it can spend another permit. A lower score is flagged, but a specific tradeoff explanation depends on model output.

R4 is needed for consented location recovery, point roles, travel feasibility, maps and weather. R5 is needed for cohort pricing, discount and fee eligibility, FX comparisons, estimates, lodging variants and totals. R6 and R7 retain compatibility and acceptance evidence obligations. After separate approval, verify one natural live journey with booked lodging and a compound edit before any broader exercise. Preserve the original metrics, remaining acceptance requirements and financial gates. No Step 8.14, provider promotion, formal acceptance or Build and Test.

## Continuous editing rehearsal

16 December 2026 · Targeted refinements within Step 8.13 R1–R3. No live calls or spend. Existing agent launcher and guest processes were left alone. The temporary offline application on loopback 18763 was shut down. The test harness supplied scripted model turns, search records, zone and rates. Network guard and self-only browser policy remained active. No production fixtures were added.

**Diagnosis.** The original York fixture explicitly chose both pancake restaurants and supplied a later substitution. It remains a recovery regression. Earlier agent intake allowed frequency but gave limited guidance, and the prior review checked the exact once marker without a contextual comparison. The old summary displayed every structured field. The initial preview already allowed drafts. Earlier saves exercised persistence. Accept and save was the only named acceptance action and discarding chained edits could undo more than intended.

**Changes.** The model supplies ordered traveler-facing need phrases and interprets importance, scope and cadence. The card composes those phrases with the validated dates, party, spending basis, allocation, lodging and binding constraints. This avoids trusting a second narrative for numeric facts. Full detail remains available. Unresolved clarifications stay visible. The reviewer receives matched evidence by need, scope and frequency and may research or register further options. A repeated one-time request stays partial and gets an extra repair prompt if capacity permits. No automated re-ranking. Applying a proposal keeps its server-issued token in the active working copy. Discard returns to the prior applied version, undo steps back and Save trip alone accepts a durable itinerary. Existing owner, expiry, version, booking and report checks still apply.

**Independent scripted case.** Two adults requested pottery, photography and a taste of apple pie in Bath on 12 June 2030, £120 each excluding a booked stay. Expanded details retained the underlying classifications. The fixture proposed two pie stops. The real assessment flagged the duplicate one-time request. The scripted reviewer used that finding to request another search and submit an alternative before presentation. The first browser itinerary included only one pie stop. All names below are fictional.

| Local time | First presentation | First saved version after reload |
| --- | --- | --- |
| 10:00 | Meadow Clay Works | Meadow Clay Works |
| 12:00 | Orchard Kitchen | Orchard Kitchen |
| 14:00 | Elm Photo Rooms | Replaced by Canal Glass Studio at 14:30 |
| 16:00 | Free | Juniper Gardens |
| 18:00 | Stonebridge Supper Club | The Green Courtyard |

The browser applied a compound replacement and addition, applied a 30-minute move, asked for the current afternoon schedule and received 14:30 and 16:00, then applied a researched plant-based dinner replacement. The first save happened after all three changes. The integration test checked the saved list was empty after every intermediate turn, the first accepted version was 1 and the reopened plan matched. It retained the once-only preference and removed photography. Five simulated searches included one baseline and four discovery attempts. No limit bound. A second browser run verified discard retained the earlier applied edit and undo restored the original preview. Local screenshot evidence resides in .runtime/r13-review under the working checkout.

A missing scope in an earlier rest-day test fixture was corrected. The final Python 3.12 suite passed 412 tests with seed 5940 and one existing Starlette deprecation warning. The offline test does not measure natural-language intelligence, similarity judgments, real research quality or price and map coverage. Active drafts are temporary, expire after one hour and do not survive refresh as saved trips. The meal schema still supports lunch and dinner only. The new evaluation criteria require separate live approval.

## Focused live Paris interaction · 16 December 2026

One separately authorized browser journey on the refactored agent path. Verified promotional coverage through January 13, 2027, authenticated launch preflight, no outstanding holds, updated asset revision 43 and the agent mode marker before submitting. This run is separate from both the scripted rehearsals and the original comparative study.

Private Paris test details withheld. The request included multiple interests, meals and a lodging exclusion. The first reply asked about budget strictness. After clarification the application asked for the destination again. Restating the trip returned a request for party_size and category amounts. A request for a suggested split and then explicit counts and amounts both returned the same group size and pace validation error. The confirmation never appeared. Stopped without retrying generation. No first itinerary, diversity assessment, edit or save result exists.

Five settled interview calls, 5,891 input and 980 output tokens, zero cached tokens and zero ledger retries. Increment USD 0.00882825. No Tavily search. Remaining shared interactive allowance USD 2.473653, 39 local search permits. Estimated cumulative project use USD 1.3202211 under the existing dedicated-project accounting. No cap or unresolved charge bound.

FactChange accepts arbitrary short strings. apply_turn requires exact string booleans and digit-only counts within bounds, then raises before intake saves any part of the affected turn. Isolated probes reproduced both errors with illustrative strings. The exact rejected live values are unavailable because responses are not logged. Recommend enforcing types in the model contract, preserving valid independent facts and providing field-specific correction feedback. No implementation change or wider evaluation authorized.

## 8091 contract correction and decision ownership

16 December 2026 · U01 Code Generation · R1–R3 local changes only

### Incident and review

The five-call Paris failure above remains the live result. The first visible symptom was a strictness question. No search or expenditure limit bound. Neither the model's exact rejected values nor which cohort or pace field triggered the combined error was captured. An ambiguous model interpretation, a bad representation and incomplete extraction could all have contributed. The old code demonstrably permitted a reply that its own validator would reject. No evidence supports attributing this to provider capability, cost or Tavily.

The independent review identified competing interpreters, premature termination, evidence loss, detached geographic and price checks, and inadequate repair visibility. D01–D07 and steps 1–13 isolated the classic chat branch, put GPT in charge of tool choice and visit proposals, introduced scoped active needs, branch verification, partial coverage, advisory scoring, review and draft acceptance. The extraction boundary still gave C04 generic strings. C02 interpreted them as counts and flags and raised before C03 stored the draft. Errors were concatenated into chat. A subsequent reply could therefore arrive without any previously supplied facts from the failed turn. No progress check distinguished that from missing traveler input. This violated the intended separation even though the legacy router was bypassed. Correcting the boundary requires no new planner.

The previous 405 and later 412 checks included scripted responses tailored to the parser, tests of the route and happy-path display, and separate proposal properties. They did not sample the extraction schema and follow its outputs into the projection or inject one bad value among multiple good ones. Passing those checks never established live language understanding.

### Active contract register

Read paths relative to src/travel_planner. The interactive mode flag selects web/routes.py interview and application/working.py revise_agent before classic extraction or keyword routing. application/conversation.py supplies today, current facts and need IDs, pending topic, latest text, focus and, for edits, protected IDs and current stops. Internal feedback is transient. The previous broad extraction schema, scalar edit intent, optional prompt counter and legacy fallback do not drive this path.

| Boundary and earlier mismatch | Current model and backend agreement | Failure handling and ownership |
| --- | --- | --- |
| Intent, reply and question. Free prose could drive repeat clarifications | TravelerTurn requires update, clarify, answer or revise and a short reply. Intake excludes revise and visit operations. question_for labels a missing topic, conflict or revision. Facts are a typed object. Null means unchanged, clear is explicit. | GPT interprets all clauses. Python checks answer immutability, known topics and progress. No compulsory optional interview. A valid conflict still needs a resolution. |
| Destination, zone, start, end, arrival and departure. Arbitrary strings failed late | One place, bounded IANA name, ISO calendar days, local HH:MM. GPT resolves place and time zone, including single-day end. Python can use a unique territory zone and checks calendar validity, interval, local start and zone consistency. | Destination change invalidates stale zone. Dates move together. GPT can clarify a real place conflict. Technical zone failures receive internal feedback. City-to-zone accuracy in multi-zone countries remains a live check. |
| Party size, adults, children and description. Numeric strings were fragile and composition was lost | Strict 1–12 party, 0–12 cohorts, optional non-identifying description. Both cohorts determine total. Partial counts cannot exceed total. | Reject inconsistent group together. Discard stale cohort detail when an explicitly changed total invalidates it. Unrelated preferences survive. GPT handles relationships and ages. |
| Mode, stay, pace and style. Missing defaults and numeric pace conflated with requirements | Enum mode defaults to mixed. Stay booked, needed, excluded or unresolved. Optional spending style enum. Free pace separate from nullable explicit 1–4 daily count. | Unresolved lodging remains material. Invalid supplied mode requires repair. Do not invent a count, strictness answer or predetermined style. |
| Budget units, amount, split, strictness, approximation | One three-letter currency, USD default. Person or group whole-trip basis. Overall and three category amounts use decimal strings up to 1 billion and six fraction digits. Separate nullable native booleans for hard and approximate. | GPT normalizes locale and proposes categories. Python checks totals, invalidates obsolete splits, keeps original basis/amounts and displays both scales for confirmation. Per-person caps divide group amounts down to six fractional places to avoid increasing a ceiling. Tiny residuals remain unallocated. No transfer or assumed free price. |
| Preference identity, strength and recurrence were underspecified | Active replacement ID or null, field, value or withdrawal, scope, wish/required/exclude/tentative, nullable once/general/ongoing/recurring/example, free cadence and positive optional quantity. A rest date must be ISO within trip. | Distinct replacements only. Independent needs survive. Frequency, quantity and scope reach review. Coverage counts are advisory and cannot prove a scoped semantic match. |
| Search and passage. A reserved baseline purpose was offered then denied | Query, language tag, activity/meal/lodging/followup, integer page. Visible source ID and nonnegative offset. Require a tool while no eligible venues exist. | Python owns cached baseline, privacy and shared permits. GPT directs localized follow-ups. Cached excerpts can be read further within the retrieved material. |
| Single and batch nominations. An unused interests list competed with need links. Malformed optional fields could reject identity | One to five candidates, each with category, reason, listings and evidence links. Listing has source, name, optional passage, aliases, address, meeting, hours, price excerpt and included meal. Link uses current need, visible source and exact feature. | Python binds identity and checks destination, branch, essential claims and corroboration. Report malformed optional attributes, unsupported links and per-candidate failures independently. No executable URL or price assertion from GPT. |
| Inspection, cost, currency and geography. Source, offer and venue references were easy to confuse | Inspection fields are enumerated. The legacy offers parameter takes distinct venue IDs. Quote input is a verbatim qualified source span. Currency and rates come from trusted records. Geography takes venue IDs, trip date and walking/driving/transit mode. | Scope to registered IDs. Geography requires consent. Unknown costs stay unknown. Current geographic output supports approximate points and direct distances, with estimated walking time only. No route guarantee. |
| Schedule, validation and quality review | Candidate is an eligible venue ID, day a trip day, start local HH:MM, integer minutes 5–720, meal Lunch, Dinner or the string None. Nonempty full visits list. Only final review may return null visits to retain a draft. | Feedback includes field paths or feasibility issues. GPT selects, schedules, reviews coverage and repairs. Python rejects hard violations, never silently substitutes a stop. Incomplete review retains the last valid projection with a warning. |
| Conversational and compound edits | Same typed turn plus move/remove/replace/add/keep, current event ID or null for add, and requested effect. Questions cannot mutate. | GPT specifies the diff. Validate the operation set before planning, preserve valid operations on internal correction, guard unchanged and protected items, keep clarification context scoped to owner, trip, version and draft. No partial commit. Acceptance and saving remain explicit. |

### Decision register and requirements

- **Mandatory product rules** include FR-01/02 and U01 business rule 1. Require one destination, 1–10 inclusive valid local days, party, interests, lodging decision, resolved mode, currency and whole-trip category budgets. Keep supplied timing and constraints. FR-10 and D06 permit a proposed split with confirmation. A total, explicit daily count, explicit mode, explicit strictness, technical zone and independently calculated split are not mandatory traveler inputs. Zero optional follow-ups is within the maximum of three. No change to these requirements is needed.
- **Product and factual safeguards** include D04 and FR-03/04 shared bounded searches and separate baseline, FR-05 hidden-gems overlap and local evidence only in that mode, FR-06–09 source scope, identity, date, availability, essential dietary/access claims, duplicates, hours, time windows, buffer and positive duration. FR-07 targets two to four activities and requires honest shortfalls. FR-10/11 cover stated limits, category checks, unknown prices and conversion. D03 scores remain advisory. D05 keeps 09:00–22:00 and 30-minute gaps. D07 excludes routing.
- **Security and privacy** cover operator scope, contact filtering, no executable model URLs, consent, ownership, draft expiration, replay and version checks, protected visits, explicit acceptance and save. FR-13/14 guard revisions and destination changes. No model controls a write or a provider.
- **Financial and operational safeguards** retain the dedicated ledger, single-flight reservation, settlement and unresolved holds, USD 30 overall and existing sublimits. No financial code or balance was changed. D04 supersedes the earlier discovery formula here. Shared cap is min(6 + 2 × days, 18), up to ten results per attempt. The active planning maximum is 11 responses, 32 calls, three repairs and 180 seconds, subject to lower operator settings. An edit using a second interpretation allows at most ten planning responses and subtracts one repair. The two interpretations share a 30-second deadline. No retry of uncertain dispatch. The existing 2,000-token interview/edit output ceiling remains a live risk for large requests.
- **Structural and discretionary choices** include closed schemas, field lengths, list bounds, reference domains, date and money normalization, one internal correction, progress stop and explicit partial status. No English phrase converter was added. The existing five interest and five activity-request projection bounds, 60 visits, 5–720 minute visit schema and daily maximum of four are implementation bounds, not proof that every other traveler request is invalid. Review them separately if they bind. The deterministic confirmation renderer displays validated facts. GPT supplies the semantic content.
- **Legacy and residual risks** include source segmentation, generic-name checks, textual locality and opening-hours heuristics, exact price and feature spans, English-oriented included-meal evidence, and the internal offers parameter name. These can still undercount coverage. Classic fuzzy topic matches and name substrings no longer veto 8091 recommendations. Exact excluded identities and topics remain blocked. GPT must evaluate broader semantic exclusions. The system cannot prove that every clause was understood or that each claimed link establishes fit. Full geographic resolution, variants, detailed offers and lodging remain outside this change. Historic trips and unsupported previous formats still need separate compatibility verification.

### Recovery and diagnostics

application/turn_validation.py derives errors from the same Pydantic types used to produce the wire schema. Decode independent fields and items, stage coherent groups against a copy and send one corrective turn for a completed but unusable reply. Supply latest text, active facts and sanitized issue paths, types and corrective requirements. A stale conflicting allocation cannot advance merely by omission. Preserve confirmed state separately. Suppress repeated pending topics or identical questions, reject requests for already satisfied fields, and allow a distinct material clarification. A model can still mislabel a conflict or omit an entire intent without producing a structural error. No keyword parser can reliably detect this.

On exhausted intake recovery retain the valid staged state and withhold confirmation. A failed amendment keeps the working and accepted itinerary untouched. A transport or admission failure is never redispatched by this recovery path. The existing private agent-tools log receives stage, known schema paths, expected and received types or conflict classes, retained field names and counts, disposition, feedback status, clarification origin and first observed limit. Tool and proposal errors record sanitized paths and status. No raw values, prompt, provider payload or credential is added to diagnostics. A transport failure can still conflate admission and provider failures. Feedback means a corrective request returned, not proof the model followed it.

### Offline evidence and next gate

Python 3.12, pytest with Hypothesis seed 5940. 433 passed with the existing Starlette TestClient deprecation warning. The first malformed-mode test caught premature defaulting and the implementation was corrected. The saved-trip negative test initially used the wrong save endpoint for an initial preview and was changed to use accept, as the frontend does. JavaScriptCore parsed the summary and the script body in an async wrapper for module-level await. No browser server, provider, restart or expenditure.

- The private test retains the exact Paris request. The published test uses a sanitized fixture. A scripted typed reply reached compact confirmation in one request with galleries, local experiences, crowd avoidance, one crêpe opportunity, both meals, two adults, EUR 150 approximately per person and booked lodging excluded. An injected malformed daily count exercised one repair without repeating traveler input. A later party correction retained the other requirements.
- Spanish group input with a decimal comma, strict group total and omitted split reached confirmation after a scripted proposal. Tests also covered answered questions, repeated clarification, uncertain dispatch, contradictory cohorts, stale splits, optional invalid price, atomic failed compound change, existing successive unsaved changes and saved reopen.
- tests/property/test_agent_contracts.py samples actual schema bounds and enums, optional flags, multilingual needs, units and cohort combinations through projection. It checks shape failures, round trips and dynamic tool domains. This is in-process wiring evidence. No browser rendering, provider schema admission, independent interpretation, venue discovery, diversity or price/map result is claimed.

After separate approval, recheck credits and authenticated capacity and restart only 8091. Use the unchanged Paris message once without extra inputs. Inspect confirmation and first binding limit before generating. Stop on technical failure or repetition. If accurate, confirm, inspect first-plan diversity, supported galleries, local fit, meal variety and costs, then test a compound unsaved edit, a question and explicit save/reopen. Record evidence separately. Only then consider a contrasting language and group case within approved scope.

## 8091 conversational simplification

16 December 2026 · Construction U01, R1–R3 corrective handoff

The original Paris failure remains above. The subsequent independent London interaction supplied a duration and budget style. Two settled intake calls cost USD 0.00589875. Both retained four needs, reported missing amounts and lodging status, and ran out of internal repair attempts. Date fields were present without traveler-supplied calendar dates. The actual values and model replies were not recorded. No research or itinerary resulted.

**Change.** Ordinary 8091 intake uses the existing non-storing Responses transport with plain text or one optional strict update_trip call. A chat answer needs no intent, question label, visit changes or trip specification. A partial update carries the reply and deltas. Null timing keeps existing timing. Undated duration or flexibility clears old dates. A calendar interval is a separate choice. GPT owns interpretation, references, follow-ups, corrections and when to request review. Current facts and scoped needs persist in the draft. Unrecorded prose references expire after up to three recent exchanges or the next structured update. That window stays out of itinerary storage and diagnostic logs.

**Boundaries.** Python checks changed fields, retains independent facts, and checks readiness on requested preparation. Missing traveler details keep the chat open. The existing bounded correction remains for defective structured data or an omitted model allocation on preparation. An incomplete draft cannot start research. Only explicit confirmation of a current valid summary enters the existing preview pipeline. Separate edit checks still protect commitments. The overall source now has distinct chat and edit paths. Simplification is in ordinary turn behavior, not a claim of fewer total lines. No new traveler requirement, integration, provider, permission or financial change.

**Offline evidence.** In-process FastAPI tests exercised the real guest routes with isolated responses. The London regression retained an undated three-day trip with four interests, open timing, booked lodging, a plain answer and a corrected party count before review. No internal repair or search was used on the ordinary turns. Paris reached the compact review. Reopening flexible dates after review invalidated readiness. A separate split Bath request entered simulated baseline, discovery and planning only after confirmation, then continued through review repair, compound changes, first save and reopen. The tests checked tool schema closure and the prose request body. One fixture initially assumed every call forced a JSON text format. Corrected the fixture to inspect the actual optional tool contract. Final suite passed 434 checks with seed 5940 and the existing Starlette warning.

No live calls, browser rehearsal or server restart. Offline fixtures prove wiring only. GPT may still choose the wrong timing variant, fail to record a decision, repeat a question or request preparation prematurely. No independent model understanding, live API schema acceptance or real research quality was demonstrated. After separate approval verify balances and authenticated access, restart only 8091 and leave the empty frontend to the traveler. Keep Paris for a later separate regression. No R4–R7 or formal advancement.

## 16 December 2026 · Evidence reconciliation

The [interactive comparison](interactive-comparison.md) distinguishes later user-led previews from the controlled study and the R1–R3 offline rehearsal. See [transport findings](8091-transport.md) for the subsequent Rome failure and its separately approved resolution. The private accounting checkpoint and the isolated review archive each recorded 448 passing offline checks. Neither establishes live correctness, a fresh installation or formal acceptance. The historical exact regression wording is private. Public test copies use sanitized inputs.


## 16 December 2026 · 8090 local stabilization verification

Scope under audit event dec16-p1-p2-approved. The active working tree started at 4d1f8de. Publication uses a separate sanitized checkout. Remote frontend/trotters-mvp-public, its local publication checkout and PR 1 matched 41b338cd7aa8719531329dddb08777456483020b before and after implementation. PR 1 open, draft and unmerged. Earlier 7f74c1b publication records describe a prior checkpoint. No claim that the remote includes this increment.

P1 first passed 452 offline checks after narrowing a filter that rejected a legitimate listing. Replaying existing scheduled nominations against saved evidence collapsed the repeated restaurant variants and excluded the invalid review label. The absent class was not recovered from those nominations. Independent injected evidence exercised directed follow-up for a missing workshop and replacement of a meal among six distinct meals. No historical evaluation was recomputed as live success.

P2 initially lost a qualified starting-price quote. Preserved it for display without exact settlement. Corrected interruption counts to include only entries reached. Offline pytest with seed 5940 and isolated home passed 456 checks, one TestClient deprecation warning. See tests/integration/test_coordinated_mvp.py for source identity and branches, preference correction, protected repair, 42-stop review input and three meal replacements, 15 eligible public places across four batches including cached misses and interruption, pricing conditions, unavailable conversion and sourced duration precedence.

Actual guest frontend, disposable SQLite and injected providers on loopback with external traffic blocked. Bristol fixture confirmed two adults and a requested workshop. Three days of four distinct stops each included the workshop and four different restaurants. Open meals remained. Day headings omitted expenditure. One consent action processed all 12 distinct locations, 11 simulated matches, one unresolved and zero pending. Budget showed USD 48 partial with five stops priced. Saved and refreshed into all three days. Map consent reset. The rehearsal preceded final copy, control identifiers and retry-state cleanup. Browser editing, mobile, live tiles and real provider performance were not established by this exercise.

The review uses up to 12 findings, compacting evidence and reducing optional alternatives on large inputs. The existing output and financial limits still apply. Follow-up is bounded by remaining permits and time. Shared scheduling, display and evidence utilities also serve comparison paths. Live retrieval, actual response quality, latency, map precision and price applicability require separate verification. Restart only the coordinated launcher without --agent after authorization.

## 16 December 2026 · Coordinated selection follow-up

Scope is C1–C4 for all coordinated trips. Kept the single selection and review workflow, Python scheduling, source and financial checks and user-controlled saves. Discovery now uses confirmed interests, more of each available snippet, and a reserved follow-up opportunity when permits remain. GPT selects from bounded research targets. Selection order operates within explicit requests, review preferences and feasibility. The coordinator retains before/after counts and selected research keys in the preview. Earlier day-review evidence is retained in this record, not inferred from later drafts.

Read-only historical evidence replay on the corrected nomination gate admitted zero stops from no nominations. Supplying the seven historical names as hypothetical inputs admitted six and rejected the out-of-town heading. A separate nomination with a matching guide subject admitted an identifiable landmark without attaching general prices or hours. These are controlled checks, not recovered original GPT outputs or an improved live itinerary.

The first offline repair test exposed a discarded workshop when a meal swap lost coverage. Changed the repair comparison and retried. Final isolated pytest with seed 5940 passed 458 tests with one TestClient deprecation warning. Independent cases in tests/integration/test_coordinated_mvp.py exercised a previously fulfilled workshop plus an empty day, review-directed photography research, an omitted listing through save and edit, conflicting locality, and verbatim address evidence. The actual guest frontend on a disposable loopback instance with external traffic blocked and injected providers showed eight activities and four distinct restaurants across three days. The requested workshop appeared. The nine-activity goal was missed by one. A single consent action processed 12 simulated locations, 11 matched, one unresolved. Save and refresh restored the trip. The isolated instance was shut down.

No independent web research, live GPT reasoning, real map precision or latency established. Edit alternatives use stored evidence, with no new live search workflow. Historical trips lack a retrospectively verified shortlist. Ordinary launch still requires independent live approval and a restart. No new provider, default switch, Git publication or subsequent gate.

## 16 December 2026 · 8090 S1–S5 offline check

The user reported improved conversation but insufficient dining variety, incomplete prices and map misses. Retain the earlier observations. Reused existing search, nomination, review and edit operations. Increased coordinated nomination and review output allowances to 3200 and 1200 tokens respectively, within unchanged monetary controls. Preserve bounded selection and service safeguards. No new agent or provider.

462 offline tests passed with seed 5940, one Starlette test client deprecation warning. Frontend script parsed with async syntax. Covered full versus excluded meals and partial days, translated city recognition, exact numbered street fallback and rejection of mismatching numbers, conflicting ticket evidence and read-only question or shortlist handling. A city outage now stops before the first venue. Earlier test assumptions about a fixed translated city and venue count were updated. The saved pricing replay increased coverage from one to four stops. Standard admission assumptions remain separate from verified spend.

No new live result. Verify GPT variety, exact venue coverage, latency and price applicability on a fresh trip. Breakfast is flexible, new chat suggestions draw on the stored shortlist, and ambiguous map results remain unresolved. No evidence for formal acceptance.

16 December 2026 · Interactive research renewal verified locally. 467 offline tests passed with one test-client deprecation warning. Tested renewal through 100 attempts, stale snapshot rejection, exhausted and zero balances, 401/429/503 handling, strict initial failure and recovery at final review with a visible notice. Frontend syntax checked. No new live verification, publication or stage change.

## 16 December 2026 · 8090 diagnostic verification

474 offline tests passed with seed 5940 and one Starlette deprecation warning. Isolated HTTP responses covered count rejection, schema rejection, timeout, absent usage, overrun and structured decoding. Browser route tests checked safe error visibility. A disposable copy of the reviewed ledger retained the full reservation and rejected duplicate reconciliation. This rehearsal did not modify the live ledger or establish actual billing.

Subsequent operator execution verified by read-only inspection of the actual ledger. Exactly one matching uncertainty entry retained the full reviewed amount. Zero pending reservations. No reset, receipt fabrication or adjustment of the USD 30 ceiling. Exact provider charge remains unknown.

## 16 December 2026 · 8090 flexible discovery

Under dec16-8090-flex-approved, the existing coordinated search function records all attempts, including the baseline, against 40. Identical queries after case and whitespace normalization are skipped. Ten results per call, one review, a separate ceiling of 40 venue selection calls, the existing deadline, free Basic capacity and the project monetary checks remain. Review can request targeted public addresses and prices for existing stops. The same nomination and evidence checks apply. No destination rules or new agent.

475 offline tests passed with seed 5940 and one Starlette deprecation warning. The coordinated stream fixture exceeded 12 selections, exercised public location and price queries and matched persistent attempts to search calls. The test consumed the remaining permits directly through the repository and verified refusal of attempt 41. Earlier interruption and financial recovery regressions passed. These checks do not establish live reasoning, latency, pricing or map coverage.

## 16 December 2026 · Quality follow-up and retrospective reconciliation

The implementation approval and short P1/P2 plan preceded the quality edits. The detailed functional, UI and resource records and this file inventory followed them. The team asked for reconciliation after a read-only rubric review. This records a process deviation, not a historical design approval. The earlier missed gate pushes and unverified resets remain unresolved.

- P1. The first full run had two failures. The old browser assertion prohibited visible numbers. The fresh-research fixture revealed reuse of old choices even with explicit fresh intent. The implementation restricted that selection to new evidence. After correcting the fixture to use the actual save-draft route, 22 targeted tests passed. An injected provider proposed two replacements, followed by explicit save. The code checks protected targets, version, ownership, draft expiry and changed visit reports. Mixed operations, live interpretation and retrieval remain open.
- P2. The confirmation handler was parsed and exercised offline with simulated controls. Both unchecked and checked paths yielded the expected permission at render and cleared the checkbox. This was not a live browser or external geocoder check. An adult-rate example with an existing computed amount now counts as an estimate. Party calculations retain decimal precision until display.
- Review. A changed schedule after research can receive one extra bounded review without another discovery round. Existing selection and spending checks remain in force. Where two scoped offers are incompatible, the application must not invent a payable price. The model compares source evidence during nomination. There is no general automatic resolution of conflicting rates.
- Retained evidence replay. The repeated institution collapsed to one candidate with its street address. Its separate exhibition tested as overlapping. Recalculating the unchanged trip still included only two stops, one listed and one estimated. The partial total was unchanged. No claim of more prices, more meals or better map coverage is supported by that replay.
- Recheck following design alignment. In an isolated home without provider credentials, Python 3.12 ran the full suite with pytest -q --hypothesis-seed=5940. 479 passed in 19.58 seconds with one Starlette TestClient deprecation warning. No fresh provider calls or service restart. This is interim Code Generation evidence only.

Before requesting generated-code acceptance, obtain separate permission for a user-led live check, verify coverage and protection behavior and complete outstanding U01 work including Step 9 traceability. Run formal Build and Test only after its prerequisites. Operations is outside course scope.

Public checkout recheck before publication. The same 479 tests passed in 17.31 seconds with the same warning, using the existing isolated preview dependencies. Added lines matched the working checkout, new document links resolved, and the reviewed delta excluded runtime files. A fresh installation remains unverified.

## 16 December 2026 · u01-wire-start · coordinated 8090

### Evidence correction and decision

The previous 479-test result stands as a historical count. The plural replacement test injected decoded Python objects. Its success covered scheduling and storage, not the editing response contract. The traveler did not select that mock boundary. A subsequent user-led Lisbon trip took 77.44 seconds, used 14 authenticated searches, retained 106 sources and returned 4 stops from 45 nominations and 6 eligible candidates. Both market entries were marked for removal. A restaurant was repeated under a district suffix. Neither requested experience was fulfilled. Cooking-related sources existed but rejected nominations and raw edit content were not retained. No claim that every rejection is understood.

Before correction, both true and false failed at structured decoding after simulated monetary settlement. The live failure stage was consistent with that defect. The actual response is unknown. The decoder now recognizes JSON booleans separately from integers. Malformed stand-ins still fail safely. Technical details stay in local diagnostics.

### Offline evidence and limits

- The tests in tests/integration/test_8090_wire.py use the shared HTTP fixture in test_8091_transport.py. Production constructors, request admission, count and response bodies, schema decoding, usage settlement, authenticated search code, scheduler, protected guest routes and SQLite execute with disposable records. Fixture credentials and a test-only substitute for the TTY/private-ledger check isolate the operator. HTTP results, venue checks, exchange feed and map responses are controlled. No claim of real provider compatibility or successful intelligence follows from scripted replies.
- A read-only comparison of retained Lisbon labels matched both restaurant and market pairs after correction. Reconstructed tests cover reversed aliases, independently numbered branches, preservation of requested visits during review and a class with explicit operator evidence and no price. These are component checks, not regeneration of the lost nominations.
- Historical regression index. Paris preference interpretation and frequency use test_streaming.py and test_validation.py. London clarification uses test_preview_workflow.py. Rome intake, duplicate and financial checks use test_advisor.py, test_coordinated_mvp.py and test_8091_transport.py. Tromsø uses test_conversation_integrity.py and the exhibition and plural replacement checks. Prague ticket accounting uses test_coordinated_mvp.py and original-currency checks in test_phase3.py. Lisbon failures have focused wire and identity checks. These partial reproductions do not establish live success for any destination.
- Full isolated run with Python 3.12 and pytest -q --hypothesis-seed=5940 passed 489 tests in 17.27 seconds with one Starlette TestClient deprecation warning. This is interim Code Generation evidence.
- Browser rehearsal on isolated port 8187 used the current frontend and fixture-only session. A two-adult workshop request produced a confirmation without the checkbox and 13 stops. Empty responses yielded unresolved locations. With a simulated name match, Loom Studio changed to On map before opening Map. Fresh discovery for a sculpture gallery used the requested topic. Harbor Gallery appeared in an unsaved proposal, then at stop 4 of 14 after explicit acceptance, saving and reload. The repeatable launcher was checked again using production adapter constructors. External map tiles were blocked. The test proves state transitions, not actual map accuracy.
- Live gates remain open. Verify natural requests, explicit interest coverage, restaurant variety, prices and party totals, distinct locations, timing and compound edits with real services only after renewed approval. Formal Build and Test, generated-code acceptance and remaining product requirements are pending.

Public checkout rerun with the same isolated dependencies and seed passed 489 tests in 17.63 seconds with one warning. This was not a fresh installation.


## 8090 scope decision · 16 December 2026

Module 48 traveler observation before this amendment. Stored generation figures showed 139.19 seconds, 22 authenticated search attempts, 21 model selections, 76 nominations, 16 eligible candidates, nine entries and six meal gaps. Group undercount, same-place repeats, missing requested experience and unrelated addition failed the intended journey. Prior isolated replay reproduced the undercount even with the correct proposed total. The actual model count and individual rejection causes were not recoverable. A successful HTTP response did not establish product success. No rerun or new implementation claimed. The earlier review's open search-policy question is resolved by dec16-8090-flex-approved.

## 8090 module 49 · P1–P3 offline implementation

Under dec16-8090-authority-build, checked the December 16 requirements and story amendments. No further scope change. The numbered plan identifies the affected responsibilities. Existing research, establishment, experience, outlook and geography helpers were reused where their contracts sufficed. Shared proposal validation and frontend module versioning also required changes.

- P1 applies model-supplied deltas, public search suggestions and edit operations. Python retains date and currency arithmetic, explicit confirmation, version and ownership checks, protected commitments and save boundaries. Through the HTTP adapter a three-day request stayed undated until a start was supplied. A supplied total of three with two companions survived. Ambiguity blocked confirmation. Revising to four changed a 420 group daily limit from 140 to 105 per person and replaced the prior interest.
- P2 prioritizes nominated order, public terms for confirmed topics, cited operator evidence, translated duplicates and distinct branches. Meal periods, duration estimates and session times inform feasibility. Existing search and spending limits remain. Quality still depends on source coverage, semantic judgments and scheduler constraints.
- P3 provides screening counts to review, rechecks changed proposals when resources permit and audits the accepted schedule for possible repeats, open meals, missing requests, empty days and outstanding concerns. Counts group unverified and combined candidates. First limit covers observed search, selection and time stops in generation. It is not a complete per-candidate trace. Addition ranking now requires supporting text. A fabricated lesson quote was rejected. Semantic relevance still requires live testing.

Isolated browser on 8187 used temporary storage, simulated HTTP responses through production decoding and blocked outbound calls. Two travelers, three days, workshop present, 4/5/4 stops. Map showed verified-only disclosure. The route check resolved one simulated match. Budget correctly excluded all 13 unpriced stops. From Budget, proposed two removals, discarded, requested simulated fresh research, applied a gallery addition and saw 14 exclusions before saving. Refresh and explicit reopening preserved both original visits and the gallery, 5/5/4. No verified real prices or map coverage inferred.

Initial fixture errors involved a retraction encoded as a set, duplicate punctuation in a quote and a follow-up review assuming more searches. Corrected those fixtures. After rehearsal, tightened question readiness, breakfast handling and limit reporting and added the invented-quote check. Final offline run with python3.12 -m pytest -q --tb=short --hypothesis-seed=5940 passed 493 with one Starlette TestClient deprecation warning. Browser rehearsal predates those final narrow changes. No live inference or provider research, no financial change. Previous failures stand. Pending user-led live verification, remaining U01 requirements, formal code approval and Build and Test.

## December 16 · Focused 8090 diagnostic cycle

Module 49 failed the date conversation. No raw output exists to attribute that incident. Independently reproduced an early return that discarded valid updates on questions. Module 50 removed that return, separated start, end and duration in the response schema, retained valid partial updates and replaced routine Python follow-ups with the model reply. Local diagnostic fields cover before, supplied, validated, changed, rejection codes, derived end, reply origin, elapsed time and readiness. They do not establish semantic correctness or capture every model choice. Earlier dispatch identifiers remain local.

Module 50 live Paris regression. GPT asked only for duration. The second turn produced a three-day confirmation for three people. The model supplied a start and duration and the application computed the end. A mixed question and lodging update was answered and the next summary retained booked accommodation. No field validation rejections across four calls. The summary repeated related themes and hid an advisor note. Zero public search plans were returned so generic queries ran. The browser connection timed out during generation. The stored server result took 295.02 seconds, with 18 authenticated searches, 17 selection calls and two reviews. The four intake calls and generation together used 98,028 input and 15,844 output tokens, USD 0.1385982 estimated with no outstanding reservation. No claim of provider invoice reconciliation.

Partial outcome. 74 nominations yielded 23 eligible candidates. The aggregate difference includes consolidation. Twelve stops included nine visits and three similar dining recommendations across two brands, two same-name listings with different addresses. A landmark appeared but both formal requests remained unmatched. Two meal gaps and five unresolved review concerns persisted. No binding limit was recorded. Neither map coverage nor pricing quality was verified by this observation.

Corrections for module 51 retain model notes, deduplicate exact summary labels, request explicit public terms, avoid splitting coordinated interests, preserve diet while diversifying follow-up food searches, flag repeated names to review, and replace all-words matching for nominated experiences with an explicit model fit and local citation. A real excerpt can still be misinterpreted. Existing constraints, feasibility checks and financial enforcement remain. During development the offline suite caught a shared schema mutation and empty-array handling. A concurrent regression run also exceeded a property test's 200 ms deadline (250.96 ms). No deadline was relaxed.

Module 51 passed 497 offline checks with the original deadline and one Starlette deprecation warning. Live retest pending restart at this checkpoint. The test count is not a quality rating.

### Module 51 · focused live follow-up, December 16

One actual 8090 browser generation after restart. Five GPT intake turns. The initial model update contained facts but no reply. Date and duration were present after two turns, with a redundant question and hidden confirmation. A subsequent summary request still did not expose the confirmation until the fifth turn. Python discarded earlier model search terms on an unchanged destination. The generation trace showed zero proposed topics and default queries. This verifies an override on this run. Earlier failures lack comparable traces.

Generation took 164.236 seconds. Five intake requests, 17 venue selection calls and two reviews totaled 105,718 input and 16,338 output tokens. Ledger estimate USD 0.14434230 including intake. 18 authenticated searches. No open reservations. This is application accounting, not an invoice.

Partial result. 75 nominations, 21 eligible after processing and consolidation, 14 stops across three days (5/5/4). One landmark appeared twice with differing street order. All three scheduled meals were crêperies, three meal gaps remained and two requests were marked unmatched despite a visible landmark. Eight review concerns remained. The final review proposed changes but the batch was deferred. Its precise failing condition was not recorded. No first binding operational limit reported. The map displayed 5/14 and an interruption. Only one stop contributed to the partial USD 9.63 estimate. No save or edit tested. The source of meal attrition, map interruption and incomplete price coverage remains unresolved.

Module 52 requires a single advisor reply, surfaces confirmation with complete facts while preserving manual consent, retains applicable search topics, compares reordered street components and tries compatible review actions separately when a group fails within the available time. Added aggregate meal-source nominations and eligible dining counts. Review acceptance still depends on feasibility, protected visits, coverage and final proposal validation. No claim of complete GPT control. Offline replay matched the two stored landmark rows. Separate checks preserved differing branch numbers and conflicting coordinates. An injected group rejection exercised individual retries. The initial test offered only one applicable action and was corrected to exercise a group.

Module 52 offline suite passed 499 checks with one Starlette deprecation warning. No live module 52 result at this checkpoint.

### Module 53 · trip-wide dining and duplicate handling, December 16

Scope is the coordinated 8090 path across destinations. Includes module 52. The intake prompt preserves recurring wishes through routine. Dish search is complemented by broad dining. Selection sees prior names, addresses, dining excerpts and fit, plus scheduled food coverage during follow-up. Restaurant evidence can support a model-nominated local equivalent via a scoped quotation. A quotation verifies provenance, not semantic correctness. The scheduler prioritizes the first ranked match within dining, with no per-cuisine quota. GPT still judges frequency and variety. The existing review distinguishes duplicate visits from similar meals. A duplicate marked for replacement can be removed even if an optional repair is declined. Recalculate costs and validate remaining visits. Protect explicit returns, bookings and fixed sessions. Edit discovery and ranking now receive prior dining and identity evidence and avoid retargeting fulfilled wishes by default.

Offline suite including production adapter wire tests passed 502 checks with one Starlette deprecation warning. New cases exercise address aliases and branch/coordinate conflicts, explicit returns, a translated dish with and without source text, cross-batch context and forced review rollback. The first cross-batch fixture contained no batch after dining and failed. Splitting the simulated evidence into single-source batches exercised the intended boundary. These checks exercise plumbing, not actual model judgment. No operational or spending limits changed. Distinct options can still be missed by evidence filtering, name matching, scheduling or model judgment. A declined optional diversity swap can leave similar meals. A duplicate must be recognized before it can be removed.

Focused live check pending at this checkpoint. Compare actual intake, retained searches, meal coverage and variety, repeats, missing experiences, map and price coverage, time and ledger. Preserve earlier results.

### Module 53 focused live result · December 16 · partial

Public checkpoint 3997a0d verified on branch and open unmerged PR #1. Verified running module 53, renewed launcher and unchanged ledger before starting. Browser tab creation failed, so an existing read-only repository browsing tab was used. The initial click timed out with the text unsent and ledger unchanged. Keyboard submission succeeded. One generation and one unsaved replacement attempt. No duplicate generation.

* Correct three-person summary after two messages, February 12–14. The first GPT reply acknowledged the trip without asking for the missing duration. Supplied duration in turn two. No rejected intake fields. Eight suggested topics persisted, only one passed the public topic check. Seven label mismatches included the omitted food category. No term format rejection.
* 124.93 seconds generation. Authenticated research made 14 searches. Two intake calls, 13 selections, two reviews and one edit total 18 model calls, 80,606 input and 12,680 output tokens. Estimated USD 0.11544090 including the failed edit. No outstanding reservations. No first operational limit recorded.
* Generated 12 stops across three days. Picasso museum, Little Breizh, Cognacq-Jay, Perrotin. Carnavalet, Breizh Café, Bourse de Commerce, Galerie Yvon Lambert. Orsay, Bistrot Paul Bert, Carré d’Artistes, Fondation Cartier. The final review marked a Louvre tour as duplicate and it was absent from the result. No other Louvre visit remained, so the classification itself is questionable. No obvious repeated physical venue. No independent identity audit.
* A cited crêpe menu satisfied the dish request. Two of three meals were still crêperies. 18 dining-source nominations, three eligible food options. Aggregate figures cannot separate all consolidation from rejection. Both requested experiences remained unmatched and two meals open. A timing suggestion for a nonrestaurant had no applicable dining action. A description cited an address valid only through 2025. Lookup interrupted at 2/12 mapped, two unresolved, eight pending. Budget included two ticket estimates totaling USD 27.83 and excluded ten stops.
* Replacement by meaning entered adjust and stopped before research. The prior compound guard did not distinguish missing operations, conflicting targets or protection. No change applied, no save. This is a failed edit.

Module 54 offline follow-up admits confirmed dish terms, separates them from general dining and accepts a redundant exact city prefix. Unconfirmed labels stay ineligible. Clarified replacement instructions and separated guard messages without automatic reinterpretation. An offline probe supplying an illustrative nomination from stored evidence failed before the scoped restaurant change and passed afterward. Original nomination of that venue is unknown. A first test incorrectly supplied server-owned searches directly to the trip endpoint. The corrected test goes through the interview and preview with isolated provider responses. No further live request.

Module 54 final focused checks passed 45. Full suite had 503 passes and one Hypothesis timing failure in test_schema_generated_fact_patch_reaches_confirmation (407.14 ms vs 200 ms deadline, replay 12.18 ms). Unchanged full rerun passed 504 with one Starlette deprecation warning. Timing variability remains. Module 54 has no live evidence.

### 8090 module 55 · coverage follow-up

Module 53 user run, 103.6 seconds. Seven scheduled visits over three days, one market matched, one request missing, six lunch/dinner openings. Ten authenticated searches and nine selection calls. No binding resource limit recorded. Nine dining-source nominations, no eligible dining. Original rejected nominations unavailable. A scheduled tour listing supported landmark visits but the section reader returned only the title. A missing coverage label triggered the partial message. The precise reason each nomination was lost cannot be reconstructed.

Offline changes after module 54. Review can credit an existing activity using the exact request and cited detail. The first subordinate introduction of a dedicated listing is available for this purpose only. Coverage is carried across refreshed candidate pools. Directed meal follow-up emphasizes direct menus. A restaurant heading with dining signals, pricing and corroborating scoped description can qualify without a suffix or address. No venue names or destination exceptions in production. Automatic maps retain manual cancellation under collapsed options. Missing coverage remains visible.

Four of five illustrative dining nominations drawn from stored sources passed module 55 in offline replay. These are not the original model nominations. Verified the tour description was available and tested equivalent coverage and neighboring quote rejection on independent fixtures. JavaScript syntax passed. No browser or live model verification of module 55.

Final offline run 505 passed, one Starlette warning and one property timing failure (260.69 ms versus 200 ms, 5.95 ms on replay). Isolated unchanged rerun failed the slow-input-generation health check. No threshold relaxed. Suite remains red.

### Module 56 · decision fidelity reopened, U01 Step 8

P1–P3 step 8 covered scripted provider traffic. Prior aggregate outcomes did not prove every GPT choice survived. Live 8090 still served module 53 at inspection. The local changes include 55. Historical checkpoint 63d8cdf already contained the audience and request-fulfilled rules. Their original motivation cannot be inferred from that checkpoint.

* Compare archived 3997a0d src with working src offline. On the same retained London listing, the old section was 71 characters without either landmark, the expanded review detail was 410 with both. Five manually reconstructed nominations from the retained meal sources returned 0 then 4 eligible names. Original rejected proposals are unavailable. This does not demonstrate the actual provider's choices, meal placement or a repaired live itinerary.
* On paired synthetic dedicated listings (non-English descriptive evidence and an audience label) eligibility changed from neither to both. Keep mandatory attribution, negative evidence, booking constraints and rejection of an absent name. Removed blanket suppression of distinct visits covering the same request, heuristic service vetoes and automatic dish-first reshuffling for coordinated nominations. Testing strict batch order left a requested workshop unscheduled. Retained explicit-request and review priority before rank. The score stays advisory.
* Private events record search admission, nomination indices and normalized-name ranks, evidence outcomes, eligible ranks, slot outcomes, compression and review forwarding, schedule revisions and edit stages. An initial source can fail while independent evidence supports its rank. Ranks may group branches. Last slot blocker is not an exhaustive history. The final schedule event precedes persistence and rendering. Verify the UI independently.
* Remaining Python decisions include public-topic admission, source and title rules, mode and eligibility checks, deduplication, slot placement, review compression and repair acceptance. Do not infer absence of semantic interference from a passed test. Evidence excludes raw prompts, listings and traveler identifiers from added diagnostics. No change to financial policy, provider defaults or stage.

Offline result · 507 passed with --hypothesis-seed=5940, one existing TestClient deprecation warning. Initial focused run exposed the workshop regression above. First complete run had 505 passes and one instrumentation-test failure because the event spy replaced the transport recorder. Corrected the test to forward events and reran. HTTP rehearsal checks admission against schedule ranks and observes draft editing through the real decoder with simulated external services. No inference or external research used in these checks. Credit window expired at preflight with no unsettled reservations. Await verified local restart.

### Module 57 · coordinated edits and display
After the module 56 restart the served asset matched local JS. User reported better generation. The live trace shows 14 scheduled ranks and two adjust decisions with two targets and zero operations separated by a clarification. Logs do not identify those targets. No swap action existed. Empty changes were declined.

Added an explicit model-selected exchange, day-relative visible numbers with internal targets, and removed the coordinated provider and lookup header. Map privacy text remains inside options. Exchange tries the original times first. Same-day flexible intermediate visits may slide with review. It honors supported hours and session constraints while bypassing a guessed market cutoff and typical-time scoring for exchanges. This does not verify opening hours.

Read-only London replay with supplied exchange targets first failed on unequal lengths and typical-time scoring. Corrected draft moved lunch 20 minutes later and exchanged both visits without changing durations. No saved or active live trip was modified. Isolated HTTP fixture and offline browser on 8187 verified day numbering, header, swap preview, Apply and unsaved working order. Browser fixture wording incorrectly described museums as galleries. Corrected the test text afterward. Fixtures exercise decoding and execution, not GPT recognition. Initial suite had 506 passes and one obsolete global-label assertion. No paid requests. Live language and mapping behavior remain open.

Final offline rerun with seed 5940 passed 507 tests, one TestClient deprecation warning. JavaScript syntax and git diff checks passed. Closed the isolated rehearsal server.

### Module 57 · user-led live result after restart
Recorded at the publication checkpoint, superseding the earlier pending activation note. The coordinated server advertised module 57, served JavaScript matching the working copy and showed the simplified header. The user reported an incorrect initial party size. A supplied count passed unchanged through the coordinated merge, and the user correction reached confirmation. Field diagnostics record presence and changes, not the original numeric payload.

Generation recorded 13 initial scheduled stops and up to 14 during repair. A subsequent OpenAI venue-selection request returned HTTP 503. There was no completed browser itinerary, and no live verification of the new swap action. Intermediate counts do not establish that final validation would pass. One reservation remained unresolved at diagnosis. No billing outcome inferred.

Outstanding proposals include improving count interpretation, retaining a validated itinerary through an optional research failure and improving provider error handling. None is included as a completed fix in this checkpoint. Financial reconciliation is separate.

### Module 58 · focused demo corrections
Updated the coordinated instructions for traveler counting and qualitative budgets. No secondary text parser. Actual GPT interpretation needs live verification. A transient response error during optional selection or review stops further model work, discloses the interruption and continues through existing proposal acceptance, validation and persistence. No retry or automatic settlement. Initial provider failure still stops the preview.

Simulated HTTP 503 at the original selection, review and follow-up selection stages through the provider adapter. A first supplemental fixture returned only previously seen results and did not reach the intended call. With a fresh result, all three cases passed, including a single outstanding hold and no retry. This checks failure handling, not live availability.

Map checks cover a transient city failure followed by a venue hit, street abbreviation and administrative name, with wrong number and wrong city rejected. Alternate lookups can use the original listed name. The browser retains earlier lookup results on a later page failure. Existing throttling, outage stops and uncertain matches remain. No live coverage percentage inferred. The earlier run did not retain per-request map responses.

Module 58 offline regression run passed 511 tests with one dependency warning (seed 5940). JavaScript syntax and diff checks passed. Observed matching served asset and a single conservative reconciliation entry, zero pending at verification. This is not a provider receipt. User-led live checks remain open.

### Module 59 · Dining, admission titles and continuous edits

Module 58 live evidence showed two entries for one museum, six scheduled dining stops without a matching food wish and four edit intents without a proposal. One adjustment lacked operations. Four fresh nominations failed identity, name or table checks. Rejected venue names were unavailable. No billing error established. Saving already used the same working editor but posted a misleading introduction.

The coordinated path normalizes explicit admission ticket suffixes before identity comparison, scopes dining evidence to dedicated listings with an intervening city heading, prioritizes an eligible match per uncovered food preference within meal positions, and asks intake to avoid double classification. Edits can use a public topic for replacements and meal searches. One metered correction is allowed for an empty adjustment and one for a wholly rejected fresh batch using existing evidence. No provider failure retry or automatic application. Removed the redundant editing introduction.

Offline replay with archived sources and one reconstructed restaurant nomination reproduced the rejection before correction. After correction the reduced scheduling replay contained one museum and a matching lunch among 11 stops. This was not a regenerated live trip. Offline suite passed 512 tests before splitting the wire test into ordinary and recovery paths. Final wire suite passed 21 including proposal before saving, saved removal, stale version protection and scoped evidence. JavaScript syntax and whitespace checks passed. A TestClient deprecation warning remains. No paid call, live browser verification, trip mutation or formal acceptance. Full slots, lack of supporting evidence and protected visits can still prevent edits.

### Module 60 · Location verification after reconnection

The previous 8090 run showed zero mapped stops across 13 entries. Twelve reported ambiguous or rejected results and one reported no results. A new public lookup showed same-name cities in two countries and district-level addresses within a broader metropolitan area. The old code also shortened a landmark name. Individual original rejection reasons were unavailable.

Use the existing IANA zone country hint when available for destinations without an explicit country, retain full names and match local administrative labels. Keep uncertain branches separate, retry supported variants and numbered addresses, and display a center and markers as batches return. Explicit assisted research uses the existing allowance and requires cited address evidence plus an external location match. No model-supplied coordinates.

An isolated replay with collected public responses produced 11 pins. After reconnecting, the regular 8090 app served module 60. Opening the existing London itinerary showed loaded tiles, initially three markers and then 11 of 12 distinct locations, one unresolved and none pending. Day 2 showed five markers and All days restored 11. Two historical museum entries share one location. The restaurant with only a similar deli result remained unresolved. This measures displayed coverage, not independent accuracy of every pin or global coverage. The saved trip was not regenerated.

An initial offline test exposed a missing import for optional research. Corrected and retested. Full offline rerun with seed 5940 passed 515 tests with one Starlette TestClient deprecation warning. No live assisted research, paid inference or formal acceptance in this verification. Private trip data and lookup captures excluded from publication.


## Module 60 review · 16 December 2026

Public affef8f and private 26e5fbd shared source and scripts. Three test files differed after sanitization. Reran the public suite against cached dependencies, without live provider calls. From the public checkout with the private development dependencies available locally, the commands were

```sh
export PYTHONPATH=../working/.runtime/preview-deps:src:.
export PYTHONDONTWRITEBYTECODE=1
export COVERAGE_FILE=/tmp/u01review.coverage
python3.12 -m pytest -p no:cacheprovider -q --tb=short --hypothesis-seed=5940
python3.12 -m coverage run --source=travel_planner.preferences,travel_planner.validation -m pytest -p no:cacheprovider -q --hypothesis-seed=5940
python3.12 -m coverage report
```

515 passed in 18.05 s and again with coverage in 38.85 s. Both emitted one Starlette TestClient HTTPX deprecation warning. Combined statement coverage 163/194 (84%) meets the aggregate 80% target for this subset. Preferences 72%, evidence 68%, plan 88%, schedule 91%. No clean install, CI result, whole-project coverage claim or formal Build and Test result.

Python 3.12.16, FastAPI 0.168.0, pydantic 2.14.4, uvicorn 0.56.0, jinja2 3.1.6, openai 2.54.0, httpx 0.29.0, argon2-cffi 25.1.0, tavily-python 0.8.5, Babel 2.19.0, pytest 9.2.0, pytest-cov 7.1.0, hypothesis 6.173.2, coverage 7.18.0.

### Recent Rome failure reviewed retrospectively

The class request survived intake. Across 57 nominations, 18 failed offering evidence, 17 dining identity, 9 heading support and 3 editorial label checks. One was combined and nine eligible. The stored pool contained ten. Review twice detected the missing experience. A workshop suggestion did not reach the next step as a verified substitution. Follow-up research occurred. No first binding limit was recorded. Two products covered the same Colosseum site despite a final duplicate count of zero. See [measured results](gate-review.md).

Three reconstructed nominations failed offering evidence and one failed heading support in offline replay. Rejected names were not retained. The replay cannot identify the actual rejected live candidates or prove one single cause. No fix or live rerun is claimed.


## Option A verification · 16 December 2026

Checked an isolated git archive of public affef8f plus the new workflow and tests/api/test_trip_actions.py. No application source changes. Fresh Python 3.12.16 environment on macOS 14.6, installed requirements-dev.txt from cached wheels. Babel 2.19.0 was absent from the wheel cache. Repacked installed files temporarily after checking their recorded SHA-256 digests. Restored the dual Python tag on the cached sortedcontainers wheel. pip check found no broken requirements. This does not establish a clean online install from the README.

Parsed the workflow YAML and ran its pytest command locally. Seed 5940, 516 passed in 38.50 seconds with one Starlette HTTPX deprecation warning. Combined preference and validation coverage 84.02% (163/194). Per-file results unchanged. The new test verifies that absent tokens, stale versions, unknown drafts and another guest cannot overwrite an accepted trip. Existing property tests cover round trips, multilingual names, invalid boundaries, allowance and price arithmetic. Seeded execution retains default shrinking. No claim of complete property coverage. GitHub-hosted Linux execution remains unverified.

An isolated local Module 60 guest page loaded in the in-app browser. Effective document widths were 1707 and 520 CSS pixels for requested 1280 and 390 viewport settings. No horizontal overflow on the starting page. Text entry followed by Tab focused the microphone control with focus-visible at both widths. No message submitted. The favicon returned 404. The temporary server was stopped. Headless Chrome produced no usable page evidence. Native Chrome 159 and Safari 17.6, exact narrow widths, zoom, contrast, microphone and end-to-end keyboard flows still need human checks. No live calls or team ratings.


## Option A follow-up · 16 December 2026

The signed-out GitHub branch and PR #1 showed a47f499ae79dad9fbe870ba40729d1dad3ae6536. Public source, scripts and workflow matched the working tree at b8d6030. Three test files differ in sanitized inputs or expectations (api/test_advisor.py, api/test_streaming.py and integration/test_preview_workflow.py). The histories and audit copies are separate.

GitHub reported success on [push](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49926684817) in 76 s and [PR](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49926686447) in 100 s. Both warned about checkout v4 and setup-python v5 targeting Node 20 and running on 24. No hosted test count inferred.

Local macOS, Python 3.12.16, isolated public Git archive. Online installation could not resolve a FastAPI distribution in this restricted environment. Reused the previously described cached wheels in a new environment, including the repackaged dependencies. pip check passed. The workflow command with seed 5940 passed 516 tests in 42.00 s. Adding three Hypothesis tests gave 519 passes in 40.36 s. Both reported one Starlette TestClient HTTPX deprecation and 163 of 194 covered lines (84.02%) in preferences and validation only. The offline 8187 launcher reached bind but local policy denied it. TestClient exercised the scripted guest journey. No paid requests.

On existing 8090 the in-app browser reported equal viewport and document widths at 1280 and 391 CSS pixels. Typed text, tabbed to Use microphone with visible focus, then cleared text without sending. No visible button lacked both text and an aria-label. This is only a start-page check. Native Chrome and Safari, zoom, contrast, full keyboard tasks, speech, denial and recovery remain unverified.

Partial property mode. PBT-02 has schema, nomination and group-budget round trips. PBT-03 adds 15/30 minute buffer rejection, USD identity, anonymous field filtering and empty denominator checks. PBT-07 uses constrained times, rates and ratings. PBT-08 uses seed 5940 and default shrinking. PBT-09 uses Hypothesis. These checks do not certify every transformation or invariant. Check remaining projections, category isolation and eligibility before full sign-off. Disabled security and resiliency extensions skipped.

## Step 9 · Approved scope and offline evidence · 16 December 2026

Tested isolated archives of working 54fa803 and public b31f3ce with the same three additional property tests. Python 3.12.16 and the cached virtual environment were reused. Both pip checks passed. Both local workflow commands with seed 5940 passed 522 tests with one Starlette HTTPX deprecation warning. Coverage reached 165/194 lines (85.05%) across preferences and validation. Preferences alone was 72%, validation/evidence.py 68%, validation/plan.py 100% and validation/schedule.py 91%. This is pre-approval evidence only.

| Partial extension rule | Evidence for the reviewed scope |
|---|---|
| PBT-02 | Generated dates, modes, Unicode destinations, decimal strings and missing versus unknown lodging survive the active request wire round trip. Existing typed model and budget tests exercise additional pairs. |
| PBT-03 | The active projection drops retired and private fields. Tests check subcent category separation, unknown prices and Hidden Gems eligibility in both orders, alongside scheduling and evaluation checks. |
| PBT-07 | Domain-specific bounded dates, rates, categories and structured evidence flags. |
| PBT-08 | Fixed seed 5940 with Hypothesis shrinking enabled. |
| PBT-09 | Hypothesis with pytest on Python 3.12. |

These checks support the reviewed pure functions and serialization paths. They do not certify all application paths. PBT-01, 04–06 and 10 are advisory under partial enforcement. Security and resiliency extensions remain disabled. No application changes or new provider calls. Native browser, fresh laptop, individual runs, evaluation and unresolved acceptance evidence remain open.

### UTC date boundary · 16 December 2026 New York time

Both [push](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49937109173) and [PR](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/actions/runs/49937119209) failed on 9b5a277 after midnight UTC. The public job identified the test step, but detailed runner logs required sign-in. The same public tree under TZ=UTC produced 520 passes and two missing USD failures in test_unseeded_flow (matched and fresh). A mock rate dated December 17 was ahead of Mendoza on December 16. The application rejects future rates. Use the earlier of host and destination dates for that valid-rate fixture. All assertions and application code remain unchanged. The two focused tests passed under UTC, America/New_York, Pacific/Kiritimati and Pacific/Honolulu. The public suite rerun in UTC passed 522 tests in 35.18 s, 85.05% targeted coverage and one Starlette warning. These are local observations. No live currency behavior was modified or verified.

## Formal review · 16 December 2026

The [U01 decision](../../plans/U01-code-approval.md) approved generated code. See the [formal results](../../build-and-test/build-and-test-summary.md) for measured outcomes, outstanding evidence and the separate pending decision. Earlier observations retain their original scope.
