# Component Methods and Interface Contracts

Status: DA1=A approved these revised high-level interfaces at 2026-12-10T18:41:59Z. Method notation specifies contracts, not executable code, selected implementation classes or tested endpoints. Detailed schemas/algorithms remain assigned to Functional/NFR Design.

## Shared contracts

Use typed Python/Pydantic boundaries, snake_case fields, ISO dates, explicit IANA destination time zone and decimal money. Browser requests never supply authoritative ownership, quotas, baseline, rate snapshots or acceptance results.

| Contract | Required meaning and ownership |
| --- | --- |
| AuthContext | Server-established verified account identity and access context. Never accept an owner ID as authentication. No password/code in downstream context. |
| SessionRef | Random, owner-bound temporary session ID with expiry/active-operation context. Recreate after expiry/restart and reauthorize saved data. |
| RequestMeta | request_id plus expected_version for a mutation; associate the command and outcome with the owner/trip. Same ID with changed payload is a conflict. |
| Profile / ProfilePatch | Selected required/optional fields, up to five interests, explicit none/prefer-not-to-share values and current/future scope. Secret login fields are processed separately from reusable preference context. |
| PreferenceDraft | Supplied facts, correctable inferences, ambiguity/conflict markers, strict/flexible and lasting/current distinctions; optional-turn count. |
| ConfirmedPreferences | Explicitly accepted destination, dates, party/category budgets, mode, interests and supplied constraints/lodging details; versioned and server-owned. |
| TripContext | Owner/trip/session association, saved version, selected plan, baseline/rate snapshot, durable attempt counters/receipts, protections and source index. Constructed on server. |
| RetrievalPermit | Purpose (baseline, discovery, known-source verification or link check), allowed targets/limits, deadline and reservation identity. Only discovery consumes its shared attempt allowance; other purposes have their own finite reviewed bounds. |
| EvidenceRecord | Opaque source ID; owner/trip registration; original URL/title/language and retrieved time; retained supporting text/claim references and date relevance. Saved provenance is historical, not guaranteed availability. |
| BaselineSnapshot | Destination identity, successful system query/time, up to ten evidenced ranked entries and normalized names/URLs. Reused for the same trip; never an empty successful popularity list. |
| RateSnapshot | ECB URL/source date, same-date positive finite EUR-based quotes, derived USD-per-unit values and validity; retain original amounts, snapshot identity and conversion estimate labels. USD identity needs no network quote. |
| MoneyQuote / CostSummary | Category, original amount/currency, per-person/party/room/night basis, source/traveler-entered provenance and verification status; separate comparable category subtotals and party/per-person shares. Unknown basis is not zero. |
| Candidate / CandidateAssessment | Activity/dining/hotel identity, source IDs, claims/evidence, original-language references, coordinates and certainty, price units, schedule/event fields and the seven fit factors. A score cannot bypass a hard constraint. |
| PlanVariant | One lodging anchor and its own proposed schedule/cost summary; variants share the trip's evidence/baseline/rates/quota. Unselected variants are not accepted trips or extra KPI cases. |
| ItinerarySnapshot | One accepted plan version with confirmed preferences, distinct activities, separately typed dining/lodging, sources, totals, ratings, explicit locks and traveler-reported bookings/completion. |
| RevisionPreview | Base version, requested change scope, proposed differences, constraint/evidence report and protected-item treatment. No mutation of accepted content until confirmation. |
| ValidationContext / ValidationReport | Immutable canonical owner/trip/source/baseline/rate/preference/protection facts; deterministic pass/fail findings plus safe field-level explanations. Never built from an untrusted browser snapshot. |
| GeoPoint / WeatherView | Coordinates with source or traveler-input label and accuracy/uncertainty; weather source/time/date coverage/unit or explicit unavailable status. Current location is temporary, not retained history. |
| ExportView / CalendarView | Explicit allowlisted public trip projection for the selected accepted version; useful sources and estimate labels, no credentials/private profile/feedback/session IDs. Calendar carries destination time-zone context. |
| AnonymousEvaluationRecord | random itinerary ID, activity/revision/baseline counts, source-link results, latest stars, attraction mode, qualifying-local count and anonymous activity indices. Forbid every other field. |
| OperationResult | Typed state, safe explanation, appropriate view/preview/reference, current version and permitted next action. States distinguish completed, needs_input, needs_confirmation, limited, unavailable, conflict and cancelled. |

Exact field lengths, request-body limits and enum serialization remain DEF-04/08/10/14; retain applicable historical limits until reviewed. The 1–10-day scope permits at most forty activity slots from the four-per-day ceiling; dining/lodging remain separately typed. This is a capacity bound, not a promise of forty recommendations.

## Component interfaces

All commands below are conceptual typed request objects, with only fields appropriate to that operation. Private repository/service calls include AuthContext; raw credentials are confined to C10.

### C01 — Browser and HTTP boundary

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| handle_command(context, command) | Authorized context and validated request → OperationResult/view | Dispatch to C03, or C10 identity/C11 profile reads as applicable; safe error mapping. |
| render_trip(view) | Sanitized TripView → accessible page | Chat/day cards, maps/alternatives, warnings, distinct dining/lodging and category/party totals. |
| capture_voice(capabilities, consent) | User controls → correctable transcript or text fallback | Turn-taking English recognition; notice external processing, release microphone on stop/navigation. Browser lifecycle bounds are DEF-09. |
| speak_reply(text, capabilities) | Safe assistant text → speech or readable text | Conditional local/browser voices; no full-duplex or universal-support claim. |
| present_download(file) | Validated export result → download | The exported file has no live app/session authority. |

### C02 — Preferences

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| validate_profile(profile) | Profile → ValidationReport | Required/optional fields and one-to-five interests; no invented omissions. |
| merge_preference_proposal(draft, proposal) | Draft and typed extraction → PreferenceDraft | Keep evidence of user statements, inferences and unresolved conflicts separate. |
| validate_trip(draft, local_today) | PreferenceDraft and destination date → ValidationReport | One destination, 1–10 inclusive days for new trips, positive party and category/currency requirements. Existing ongoing/history access uses its distinct context. |
| build_confirmation(draft) | Validated draft → confirmation summary | Strict/flexible, current/lasting and inferred values readable before explicit acceptance. |

### C03 — Trip application services

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| converse(ctx, request_meta, message) | Authorized transient context → summary/question result | Use C11's relevant history and C04 extraction; count optional turns, retain text fallback and explicit confirmation. |
| confirm_preferences(ctx, request_meta, confirmation) | Accepted summary → ConfirmedPreferences | Validate and version canonical preferences; unconfirmed model inference cannot become a hard fact. |
| generate_variants(ctx, request_meta) | Confirmed TripContext → candidate variants/result | Obtain/reuse baseline, rates and shared evidence; bounded model proposals and deterministic checks. Preserve previous accepted content on failure. |
| select_variant(ctx, request_meta, variant_ref) | Server-held validated variant → accepted snapshot | Recheck ownership/version and constraints; save only selected plan/evidence plus required durable trip control state. |
| preview_revision(ctx, request_meta, change_request) | Requested change → RevisionPreview/result | Record the user request for later accounting, protect fixed content and spend only remaining shared quota. |
| accept_revision(ctx, request_meta, preview_ref) | Current valid preview + confirmation → snapshot | Revalidate against current version/protections; atomic acceptance or conflict. |
| set_rating_or_protection(ctx, request_meta, command) | Stars/explicit lock/completion/booking command → view | Separate rating and protection semantics; booking is traveler-reported only. |
| apply_profile_change(ctx, request_meta, scoped_patch) | Current/future choice → preview or saved profile | Current-trip effects require preview/confirmation; future-only leaves accepted trip unchanged. |
| create_new_trip(ctx, request_meta, confirmation) | Explicit new-trip intent → new draft/context | Preserve old history; distinct trip baseline/quota only after genuine new-trip creation. |
| get_trip_view(ctx, trip_ref) | Reauthorized saved context → sanitized view | Authoritative reload with persisted quota/evidence and no browser-restored authority. |
| prepare_export(ctx, trip_ref, format) | Accepted version → C13 file result | Build sanitized frozen projection; no external sending or live access grant. |
| complete_team_evaluation(ctx, trip_ref, evaluation_request) | Explicit team evaluation action → C09 result | Final accepted snapshot once, latest stars and full revision accounting; no ordinary-user telemetry. |

### C04 — Model adapter

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| interpret_message(task_context, message, limits) | Minimal known facts + message → ExtractionProposal | Multi-fact extraction, question/summary suggestions and correctable inference. |
| propose_queries(search_context, limits) | Interests/place/language goals → QueryProposal list | Python validates count, disclosure and purpose before C05 receives any permit. |
| assess_candidates(evidence_context, limits) | Retrieved excerpts + relevant preferences → CandidateAssessment proposals | Original sources, seven-factor rationale and uncertainty; no fabricated reviews/claims. |
| draft_plan(plan_context, limits) | Admitted candidates and fixed constraints → PlanVariant proposal | No invented IDs/activities or direct acceptance; structured validation applies. |

Every call uses the remaining operation deadline and call budget. Disable or account for client-level automatic retries so they cannot bypass approved limits. Provider/model choice is not a working tool-call guarantee.

### C05 — Discovery and verification

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| fetch_baseline(destination, permit) | System baseline permit → BaselineEvidence/result | One up-to-ten-result query; no invented/empty usable baseline. |
| discover(query, permit) | Reserved discovery attempt → EvidenceBatch/result | Up to five results; retries/languages/dining/hotels/near-me all share the same trip allowance. |
| verify_known_sources(targets, permit) | Already-discovered safe targets → ClaimEvidence/result | Bounded legitimate page retrieval; no exploratory crawling, browser scraping or quota bypass. |
| check_links(targets, permit) | Safe source URLs → availability results | Bounded availability only; never factual endorsement. Follow safe destination/redirect controls. |

### C06 — Currency and costs

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| acquire_ecb_snapshot(policy, deadline) | Approved ECB access policy → RateSnapshot/result | Network adapter only; no source substitution or invented rates. |
| validate_snapshot(snapshot, use_date) | Rates/date → ValidationReport | Same-date, finite positive, no future/undated rates and seven-day maximum age using the current UTC calendar date; boundary tests remain required. |
| compare_currency(money, snapshot) | Original money → comparable USD or unverified result | Pure decimal conversion with original value/source/date/estimate retained. |
| normalize_quote(quote, party_context) | Explicit price units → cost or needs_input/unverified | No guessed room/night/occupancy multiplier; exact rules are DEF-03/12. |
| summarize_costs(quotes, budgets, party_context) | Verified quotes → CostSummary | Per-category comparisons, unrounded sums, half-up cents display and arithmetic shares; no payment. |

### C07 — Domain validation

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| validate_sources(proposal, context) | References/evidence + canonical index → ValidationReport | Owner/trip/current-session binding, citation presence and supporting-evidence checks. |
| compare_baseline(candidate, baseline) | Evidenced names/URLs → overlap/uncertain identity | Retain normalization policy and source-evidenced aliases; uncertainty cannot manufacture local status. |
| validate_candidates(candidates, context) | Claims/mode/strict constraints → admitted set/report | Local evidence, dated occurrences, distinctness and essential uncertainty before ranking/acceptance. |
| validate_schedule(plan, context) | Intervals + constraints → ValidationReport | Destination-local 9–22 window, duration/opening hours, 30-minute buffers, arrival/bookings and honest gaps. |
| validate_plan(plan, context) | Candidate plan + canonical context → validated snapshot/report | Combine ownership, time, mode, category budgets, unique IDs and result limits. |
| validate_change(previous, preview, context) | Accepted/changed snapshots → report | Preserve unaffected/protected items and preferences unless explicitly authorized; no quota/baseline shortcut. |
| validate_geo_or_export(value, policy) | Coordinate/export projection → report | Explicit certainty/safe fields; pure validation, not network geocoding or access grants. |

### C08 — Temporary sessions

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| create_session(owner_context) | Verified identity → SessionRef | Random, owner-bound, no secret in model context. |
| require_session(ctx, session_ref) | Auth/session → temporary workspace or failure | Enforce two idle hours excluding active operations; no browser reconstruction. |
| update_workspace(ctx, change) | Valid temporary changes → workspace | Only working proposals, bounded conversation and transient location/evidence. |
| close_session_or_owner(scope) | Sign-out/expiry/deletion → invalidated sessions | Release transient state; server restart clears all sessions. Durable trip quota stays in C14. |

### C09 — Evaluation

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| evaluate_final(snapshot_projection, transient_links, permit) | Final selected anonymous projection + links → evaluation result | C05 checks links; all source URLs are transient, not output record fields. |
| calculate_metrics(records) | Valid allowlisted records → KPI results | Final-once/latest-star, mode-specific denominators; empty denominator is N/A. |
| write_record(record) | Valid AnonymousEvaluationRecord → file receipt | Deliberate team completion only; C14 evaluation adapter writes ratings.jsonl, never private snapshots. |
| clear_evaluation_store(cleanup_request) | Authorized team cleanup → result | Delete actual local file after demo; report real failures. |

### C10 — Identity

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| register(signup_command) | Credentials/profile input → verification state | No plaintext persistence, prompt/search forwarding or fake successful delivery. |
| send_or_resend_code(verification_ref, policy) | Permitted attempt → delivery state | Planned Gmail SMTP with authenticated TLS; bounded expiry/resends/attempts require DEF-08. |
| verify_email(code_command) | Valid bounded challenge response → verified state | Invalid/expired code cannot verify an account; protect code material. |
| authenticate(credentials) | Login → AuthContext and SessionRef/result | Verified owner only; exact password/session library and browser credential transport are NFR decisions. |
| sign_out(ctx) | Authorized context → revoked session | Temporary access ends; saved owner data remains. |
| delete_account(ctx, confirmation) | Confirmed owner deletion → deletion result | Revoke access/temporary contexts and remove retained owner records; delayed provider results cannot restore a deleted account. |

### C11 — Profile/history

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| get_or_save_profile(ctx, profile_command) | Owner + valid profile → profile view | Scope current-trip consequences through C03; no cross-owner reads. |
| relevant_context(ctx, trip_draft) | Saved selected history → minimal preference context | Correctable relevance only; no raw full-chat/history dump to external search. |
| set_favorite_or_feedback(ctx, command) | Favorite/private post-trip feedback → owner view | No automatic plan mutation, lock, training or anonymous free-text export. |
| list_history_or_recap(ctx, period) | Owner/period → history-derived view | Preserve provenance and genuine empty periods; detailed windows/count rules are DEF-13. |

### C12 — Location/weather

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| resolve_public_places(known_places, permit) | Public evidence/address queries → labeled GeoPoints | Nominatim policy and whole-app pacing; reuse public cached results; no personal/live-location request. |
| weather(destination, dates, unit, permit) | Public destination + dates → WeatherView | Open-Meteo coverage/source/time and Celsius/Fahrenheit; unavailable outside coverage. |
| nearby_cached(candidates, temporary_position, radius) | Existing candidates + transient position → filtered/reordered list | Pure distance/filter path via C07; zero discovery calls and no location history. |
| map_view(plan_view) | Chosen variant/accepted view → typed markers | Correct lodging/activity/dining types and uncertainty; Leaflet display uses OSM tiles. |

### C13 — Exports

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| render_html(export_view, visual_assets) | Safe frozen view + permitted styles/assets → HTML file | Branded read-only snapshot, no scripts/forms/private state; escaped text and safe links. |
| render_calendar(calendar_view) | Accepted activities/time-zone context → .ics file | File import only; version label/source links and warning that prior imports are not synchronized. |

### C14 — Repositories

| Interface | Input → output | Purpose / constraint |
| --- | --- | --- |
| account_or_profile_operation(ctx, command) | Scoped identity/profile request → private record/result | Credential material limited to identity methods; SQLite details hidden from callers. |
| load_trip(ctx, trip_ref) | Authorized owner/trip → canonical saved context | Load version, protections, selected evidence, baseline/rates and consumed allowance together. |
| reserve_attempt(ctx, trip_ref, request_meta, purpose) | Authorized operation → durable receipt/permit or limit/conflict | Reserve before network use; duplicate attempts/restarts cannot regain allowance. |
| record_evidence_or_attempt(ctx, receipt, result) | Registered retrieval → canonical evidence/attempt outcome | Preserve successful evidence and consumed calls even if generation later fails. |
| commit_trip_change(ctx, request_meta, validated_change) | Expected version + validated data → new version or conflict | Atomic selected-state mutation; no stale overwrite or deleted-owner resurrection. |
| profile_history_operation(ctx, command) | Owner-scoped favorite/feedback/history request → result | Narrow storage interface; no access for another owner or anonymous exporter. |
| public_geo_cache_operation(query_key, command) | Public place-only key/data → cached provider result | No owner identifier, private profile or live-position history; retention/licensing controls in DEF-07/10. |
| evaluation_file_operation(anonymous_command) | Strict record/cleanup request → result | Separate JSONL adapter; cannot serialize a private account/trip object. |
| delete_owner_data(ctx) / delete_demo_data(scope) | Reviewed authorized deletion → truthful result | Include records, citations, receipts and app-owned caches/files as applicable; do not claim erasure of externally shared files. |

## HTTP and failure conventions

Retain the existing planned route family, adapting superseded behavior to the approved account/stars/confirmation rules. These are proposed contracts, not working endpoints:

| Route | Current high-level meaning |
| --- | --- |
| GET / | Local page/assets, with no private data disclosed before authentication |
| POST /api/v1/sessions | Establish an owner-bound temporary session through C10's verified authentication flow; exact credential transport is later |
| POST /api/v1/chat | Adaptive conversation or an explicitly requested change preview; no silent acceptance |
| POST /api/v1/confirm-preferences | Confirm the current valid summary/version |
| POST /api/v1/generate | Bounded generation of one lodging-based plan or candidate hotel variants |
| POST /api/v1/feedback | Save one-to-five-star feedback; locks and replacement are separate actions |
| POST /api/v1/update-itinerary | Create a targeted revision preview; replace old automatic thumbs-down behavior |
| POST /api/v1/confirm-new-trip | Explicitly create a new trip context while retaining saved history; no anonymous reset of the current trip's quota |
| POST /api/v1/evaluation/complete | Deliberate local team evaluation of the final accepted snapshot; no live-user telemetry |

New resource contracts cover registration/email verification, sign-out/deletion, profiles/history, variant selection, confirmation of revision previews, explicit locks/bookings, map/weather/nearby views and exports. Their exact paths/schemas are finalized in Functional/NFR Design before code; no background-job route or public share URL is implied.

Invalid shapes/values retain 422; missing valid authentication uses 401; unknown or unauthorized private resources use a non-disclosing 404. Retain 410 for an unknown/expired temporary-session reference, 409 for stale/reused-conflicting requests or concurrent mutation, and 502/504 distinctions for bad upstream response/timeout. Rate/verification throttling uses 429; a provider unavailable for other reasons may use 503 with a safe action. Expected product outcomes such as insufficient evidence, missing conversion or a preview use typed OperationResult states. These mappings are presented for DA1 review and are not implemented API behavior.

Never return stack traces, secrets or raw source instructions as error text. Unavailable weather/maps/voice have their explicit fallbacks; unavailable baseline or budget conversion stops the dependent generation. All accepted content, consumed attempts and appropriate evidence survive operation failure.

## December 15, 2026 · Optional inference pilot

C03 obtains a prepared immutable request and bound from C04, reserves via C14, invokes C04 once and settles usage via C14. Missing usage remains reserved. The existing local generate interface stays compatible.

[Amended design](../../construction/U01/nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../construction/plans/U01-code-generation-plan.md#step-8-amendment)

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../../construction/U01/nfr-design/8091-planning-refactor.md) · Implementation pending.

C03 accepts a turn with request ID, base version, optional draft and focus. C04 returns an answer, clarification, scoped changes or tool requests. C03 returns an outcome per call ID and independently validates the selected proposal. C14 accepts only a confirmed digest bound to the owner, trip, version and evidence revision. The linked amendment defines inputs and outputs for each tool.
