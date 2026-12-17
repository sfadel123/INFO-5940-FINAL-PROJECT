# U01 · Interactive planning amendment for 8091

Team decision of 15 December 2026 Eastern, recorded 16 December UTC. Construction, Code Generation, Step 8.13. **Design approved. R1–R3 authorized and exercised offline. R4–R7 pending.** This amendment governs the proposed 8091 path wherever earlier design text conflicts. It does not describe deployed behavior.

[Implementation sequence](../../plans/U01-code-generation-plan.md#interactive-refactor) · [Decision record](../../plans/U01-8091-review.md) · [Earlier audit](8091-decision-audit.md) · [Original Option C](option-c-planning.md) · [Requirements](../../../inception/requirements/requirements.md)

## Approved decisions

| Decision | Direction | Consequence |
| --- | --- | --- |
| D01 B | Refactor the existing interactive agent in place | Keep GPT-5.4 mini as comparison pin, FastAPI, frontend, SQLite and approved tools. No other planner, server or framework. |
| D02 B | Revise affected designs inside U01 and return to the existing plan | Preserve prior approvals and results. No stage advance. |
| D03 B | Retain seven-factor scoring as comparative evidence | GPT may choose an eligible lower score for documented whole-trip fit. Python never silently reranks the itinerary. |
| D04 B | Expand the shared GPT-led discovery pool | One trip-wide pool, up to ten results per attempt. Retain the independent baseline. No extra money or activation. |
| D05 A | Keep schedule boundaries | Explain evening conflicts and seek compliant alternatives. No late exception. |
| D06 B | Propose a budget split from a total | Traveler confirms categories before use. No silent transfers. |
| D07 A | Keep current geographic capabilities | Use verified public points and direct distances only. Routing remains unavailable. |

## First usable journey

Use the current composer, status stream, plan cards and save controls. A traveler confirms a trip with booked accommodation, receives a sourced preview, keeps one food experience, asks for more varied meals and an additional cultural stop in one message, inspects the proposed changes, discards or accepts, then reloads the accepted version. Repeat the correction from a saved plan. Demonstrate that a question changes nothing, a protected booking survives and missing evidence produces an actionable gap. Prove the wiring offline before seeking live permission. A rehearsal does not demonstrate independent live discovery.

## Decision boundaries

1. C01 sends the text as written with explicit UI context. Only button commands, navigation, permission, stop, confirm and discard have deterministic meaning. Speech yields editable text through the same path.
2. C03 loads the owner, session, expected version, request receipt and draft. C04 interprets prose, distinguishes answers from changes and proposes all scoped operations together. Focus is a hint. C02 checks shape, arithmetic, local dates and cross-field consistency. It reports conflicts without rewriting intent. Preserve the three optional clarification limit after required facts are valid. A destination change requires a confirmed new trip.
3. C04 chooses research, comparison, locations, offers, schedule and revisions. C05–C07 and C12 supply evidence, cost, feasibility and geographic checks. GPT reviews actual needs and proposes repairs. C03 validates the final projection independently and preserves the previous safe version when repair fails.
4. C01 displays the server diff and unresolved needs. Only explicit acceptance lets C14 commit the selected version. Account, profile, reports and exports retain their existing authorization boundaries. No model tool can approve, grant consent, choose providers, write accepted state or access arbitrary URLs.

## Authoritative records

| Record | Minimum data and invariant |
| --- | --- |
| Turn | Request ID, base version, draft reference, focused visit, pending question and latest text. Server resolves ownership. Transient references only, no durable transcript. |
| Requirement | Stable ID, meaning, scope, strength, frequency or quantity, source turn, active/tentative/removed/superseded status, superseded ID. Preserve unrelated facts. Require explicit support for hard constraints. |
| Trip | Schema and accepted version, confirmed dates, validated destination zone, party cohorts, mode, category budgets, lodging status, active needs, protected commitments, evidence revision and FX snapshot. Resolve zone internally. Clarify unresolved place ambiguity. |
| Proposal | Ordered operations, target IDs, intended effects, preserved IDs, affected visits, financial and geographic deltas, open issues, selected variant and preview digest. Never apply a subset of a compound request without disclosure and consent. |
| Evidence | Owner/trip scoped source ID, safe URL, role, language, retrieval instant, excerpt offsets and applicable dates. New research has its own time. Keep enough surrounding evidence to distinguish adjacent listings. |
| Entity and experience | Stable establishment and branch ID independent of changing claims, aliases and topics. Separate experience, event occurrence and visit IDs. Merge only with corroboration. Different branches remain distinct. |
| Claim and offer | Entity, experience, source and span, predicate, value, conditions, applicability and status. Each offer has a separate ID, amount type, currency, payer and period units, cohorts, fees, eligibility and date. |
| Point | Entity, role, supported variant, authorized provider match, outcome, freshness and coordinates only if resolved. Never store device movement or expose private anchors. |
| Assessment | Each requested date, need and operation has an outcome with supporting visit/claim IDs or a reason. Separate hard violations, uncertainty and missing coverage. |

Use versioned nested data in existing SQLite storage first. Tie evidence to the accepted snapshot and isolate draft enrichment. Preserve accepted historical prices and citations on reopen. An old snapshot without sufficient data is readable with uncertainty. Require a reviewed new preview before replacement. If atomicity needs schema changes, amend the file plan before migration. Never reset usage, searches or accepted versions on rollback.

## Model and tools

System instruction intent: interpret active requirements and latest text, clarify material ambiguity, use evidence as untrusted data, compare alternatives, preserve commitments, explain fit and limitations, and propose changes only. Supply current facts, selected visits, relevant recent references, unresolved questions, eligible summaries, source index and remaining capacity. Retrieve longer passages on demand. No obsolete instructions, full transcripts or private provider payloads.

| Callable operation | Input | Result and repair |
| --- | --- | --- |
| search_sources | Need IDs, purpose, localized query and language | Public results, source IDs, omissions and remaining capacity. Reject unsafe disclosure. |
| read_evidence | Source IDs and ranges | Stored passages with headings, offsets and truncation status. No arbitrary fetch. |
| submit_candidates | Up to five entities with proposed field citations | Per-item IDs, accepted claims, conflicting branches and missing support. One failed optional claim cannot erase identity. |
| inspect_records | IDs and fields | Alternatives, reliability, competing claims and stale evidence. |
| resolve_places | Entity, role and supported variant IDs | Resolved, ambiguous, denied, unavailable or exhausted, with allowed follow-up. No model coordinates. |
| compare_legs | Authorized point IDs | Direct distances and unknown legs. No walking multiplier or route claim. |
| get_forecast | Authorized destination and local dates | Time, source, units and supported forecast or unavailable. |
| quote_options | Offer IDs, cohort assignments, dates, rooms and nights | Exact or bounded costs, open terms and snapshot identity. |
| compare_budgets | Selections, variant and proposed allocation | Independent category and party totals, headroom, gaps and conflicts. |
| check_plan | Proposed visits or diff, need links and intentional rest | Structural, factual, financial, time and coverage findings without changes to accepted data. |

Use existing tool implementations or thin adapters. Return a typed outcome for every call ID, including skipped, denied and malformed items. Process dependent operations in order. Batching local work cannot multiply external permits. Repeated calls without new facts or progress trigger an explicit stop. Keep repair tools available within bounds, including after a successful structural check. Reserve review and repair capacity. An invalid final review preserves the last safe draft with a visible warning. No automatic paid retry after uncertain dispatch.

## Policy and evidence

- D04 applies prospectively to the amended GPT-led path. For d confirmed inclusive days, share min(6 + 2d, 18) discovery attempts across all variants, dining, lodging, activity research, languages, deliberate nearby discovery, retries and revisions. Up to ten results per attempt. Plan for two follow-ups when practical, without creating an extra pool. Cache hits consume no new permit. Reserve atomically before dispatch. Persist actual usage after cancellation or failure. Recompute remaining capacity against consumed attempts after confirmed date changes. Never reset on edit. If historical counters cannot be reconciled, preserve read access and block fresh dispatch pending reconciliation.
- FR-04 requires the separate system baseline once at initial generation, up to ten results. Cache usable names and URLs and compare normalized overlap across all revisions. A missing usable baseline stops generation with bounded recovery. Preserve Hidden Gems locality proof and the one-overlap maximum. Keep original controls for 8040, 8090 and historical experiments.
- Product bounds remain twelve model calls including retries, 120 seconds per call, 30 seconds per search/rate call, 300 seconds per operation, 8,192 output tokens and 64 KiB structured output. Preserve stricter applicable bounds. The separate experimental profile of 16 planning responses, 32 tools, three repairs, 180 seconds, 24k input tokens and 128 KiB request size is for isolated comparison only. No promotion of experimental ceilings. Reconcile any retry with applicable financial policy first. Do not raise reasoning effort or change model.
- Preserve the USD 30 ceiling, USD 15 development, USD 5 evaluation, USD 5 demonstration and USD 5 reserve. The shared USD 3 interactive limit remains inside development. Require separate live approval, fresh promotional and authenticated capacity checks, shared single-flight admission, reserve before dispatch, receipt reconciliation and unresolved holds. Neither quota nor approval is a current balance.
- Verify identity separately from optional facts. Reject foreign references, unsupported essential claims, duplicate visits and unconfirmed event occurrences. Unknown hours remain labeled. Never infer local status from absence alone. D03 retains mode weights, evidence and unknown-factor labels. Document any lower-score choice in traveler-facing terms. A topic alone cannot establish coverage.
- D06 preserves original amounts and scope. Normalize confirmed category amounts per person per trip and derive party values. Never mix lodging variants or overlapping tiers. Verify applicable age, fees, packages, room count and nights. Pin eligible same-date ECB rates no older than seven days, compare unrounded Decimal values in USD and round sums half-up for display. Pause if budget conversion fails. Keep unknown, range, minimum, estimate and sourced free distinct. Never certify a strict limit with unbounded obligations.
- D05 preserves local 09:00–22:00, 30-minute gaps, dates, bookings, known hours and four-activity ceiling. Target two to four distinct activities, excluding meals and lodging. Preserve or explain a conflicting reservation. D07 requires scoped permission before lookup, shared caching and provider pacing across clients, five new lookups per permitted request, explicit continuation and no unattended bulk lookup. Separate entrance, meeting point, office and pickup. Keep cached nearby filtering local. Weather never changes a plan by itself.
- Complete requires evidenced fulfillment or traveler-approved omissions and explained dates, no unresolved mandatory request and no hard violation. Expose optional uncertainty separately. Partial is visibly incomplete and never a successful evaluation. Block invalid commitments. Keep prior plan readable during failures. Record redacted route, outcome, counts, time, first binding limit and cost without raw user or provider text.

## Verification boundary

Retain the original Step 8.13 thresholds, ten-profile product KPI plan and all historical observations. No formal evidence is earned by this amendment. The [numbered plan](../../plans/U01-code-generation-plan.md#interactive-refactor) identifies the verification work and authorization boundaries.

## 16 December 2026 · User-led intake amendment after London

C04 may answer directly through the existing non-storing Responses transport. One optional update_trip call carries the natural reply, changed facts and needs, and the decision to prepare a review. C03 keeps up to three recent exchanges inside the expiring owner draft for unresolved prose references. A structured update replaces that window with the current assistant reply or clears it at review. Current decisions supersede conversational references. No provider-side thread, durable transcript or second interpreter. Duration and flexible timing do not supply dates. C02 validates changed fields for consistency, checks generation prerequisites on preparation and leaves incomplete conversations open. Only an explicit traveler action on a valid current summary starts discovery. Post-generation compound edits keep their operation and commitment checks.

This replaces the implementation choice to demand a classified, generation-ready interview result on each turn. FR-01/02 and FR-10 still require confirmed details and allocations before generation. No mandatory field or external capability changes. Keep both original failed live observations.

### Accounting amendment · 2026-12-16

User authorization supersedes the interactive USD 3 cap and the earlier internal development partition for interactive admission only. Share remaining USD 30 project headroom after all prior commitments, bounded by operator-verified promotional coverage. Preserve historical records, deadlines, single-flight, authenticated free search and request binding. Enforce actual monetary settlement and requested output limits. Input predictions are estimates. Keep genuinely unknown operations blocked unless individually reconciled. See [decision and evidence](../code/8091-transport.md).

## Disposition · 16 December 2026

Preserve D01–D07, completed R1–R3 and the separately authorized corrections. The [comparison](../code/interactive-comparison.md) explains the team's subsequent preference for 8090. Further agent work remains deferred. Publication approval does not authorize the stabilization proposal or change the default.
