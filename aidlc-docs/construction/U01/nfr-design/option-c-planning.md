# Step 8.8 · GPT-led planning with authenticated Tavily

**Implementation status.** Option B approved the offline sequence only. See the [Step 8.12 verification record](../code/step-8-12-offline.md). Live operation remains gated.

**Decision for review · 15 December 2026 · Construction U01, Code Generation.** The team approved Option C as the design direction in audit event u01-88-option-c-1215. This amendment defines the first version. It grants no implementation, deployment, spending or default-provider authority. [Review the sequence](../../plans/U01-code-generation-plan.md#step-88--option-c) and [record the decision](../../plans/U01-option-c-questions.md).

## What changes for a traveler

One GPT-5.4 mini planner understands requests, asks only for material missing facts, decides what to research, compares candidates, assembles the day and proposes changes. Authenticated Tavily is its sole search provider. Python executes permitted operations, checks facts and constraints, and controls the accepted trip. The existing interface continues to show conversation, summary, preview, itinerary, map, weather, budget and My Trips.

The [Step 8.7 comparison](../code/step-8-7-comparison.md) measured faster hosted generation. It did not establish better overall recommendations. For Mendoza, the model selected a rose garden but the application discarded it. A first map query omitted an available street address. Missing meal prices could not be recovered by conversion. These failures motivate the design and supply acceptance cases.

## Runtime responsibilities

C01 submits the existing command. C10 and C08 establish an authorized session. C03 loads a versioned trip through C14, selects the allowed provider configuration and enforces the operation budget. C04 conveys model proposals and tool calls. C03 explicitly dispatches only the six contracts below. C02 and C07 independently check updates and plans. C05, C06 and C12 remain the only research, currency and geographic execution paths. C09 evaluation stays isolated. C11 profile changes and C13 exports retain their existing controls.

GPT chooses the planning sequence within this boundary. No independent agents, public tool endpoints, new database, new geographic provider or background worker are required. The current hosted adapter accepts a final message only and sends an empty tool list. The proposed adapter must handle both typed function calls and final structured responses. Preserve the current pilot path for comparison and the local Qwen path for rollback.

## Six tool contracts

All inputs are strictly typed with unknown fields forbidden. Every output contains an operation-scoped call ID, status, typed data, evidence references and any issues. Status is ok, partial, denied, unavailable or conflict. Server context supplies identity, ownership, version, consent, deadline and quotas. The model cannot set these. Reject stale or foreign references before any external call. Bound list lengths, text, dates and amounts. Validate returned data again before use.

| Tool and reusable code | Model inputs | Result and execution rules |
|---|---|---|
| get_trip_context · advisor, trip_views, repository | Requested sections of the active trip | Return confirmed facts, soft preferences, exclusions, protected stops, previous decisions and unresolved questions. Read only the authorized trip. Deny account-wide access. A stale version requires refresh. |
| research · TavilySearch, collect_sources, research | Destination, language, purpose, bounded query and requested evidence types | Return source IDs, public URLs, titles, dated excerpts and candidate leads. Bind queries to this trip, redact private details and charge the shared discovery allowance. On denial stop. Respect cooldowns. Never switch to keyless search. |
| inspect_venue · venue_quality, venue_record, availability, offers | Known candidate ID, source IDs and missing fields | Return supported names, address, entrance, pickup, hours, meals and offers with field-level references. Retrieve only validated public targets through existing adapters. Recheck redirects. Flag conflicts or incomplete listings. No arbitrary URL fetch. |
| check_geography · locations, preview, weather | Known stop IDs, supported alias or address references, meeting or entrance type, dates and travel mode | Require existing geographic consent and quotas. Return verified, approximate, ambiguous or missing matches, travel estimates and forecast coverage. No invented coordinates, unsupported route times or weather beyond the forecast window. |
| calculate_costs · offers, costs, ecb, spending | Offer IDs, eligible traveler categories, quantities, dates, room nights and requested currency | Check party composition, unit, eligibility and rate date. Use decimal arithmetic. Return original totals, rate source and date, converted values, known subtotal and unknowns. No conversion without a supported rate. No assumed discounts. |
| validate_itinerary · day_plan, timing, revisions, domain validators | Candidate IDs, proposed dates, times, durations, meal coverage, evidence IDs and targeted changes | Validate against server-held facts and protected stops. Return violations, warnings, gaps and the verified projection. No writes to accepted state. The server always validates the final proposal again even if GPT skipped this tool. |

The server links each tool result to its request and supplies only the minimum relevant fields to the next model turn. It rejects unknown operations, repeated identical requests without new evidence, mismatched call IDs and untrusted arguments. A tool failure returns a reason and permitted recovery action without provider payloads or secrets.

## Planning and correction

1. **Interpret.** Distinguish a question from a change. Track confirmed, inferred, rejected and missing facts separately. A current-trip correction cannot change the profile. Reconfirm a material conflict before generation. Preserve editable speech and text input.
2. **Research.** Record each requested interest as pending, researched, covered or unresolved with a reason. Give explicit requests first use of the existing search allowance. Use original-language names and combine interests where useful. A missing price is a reason for targeted follow-up when credits permit. It does not establish that the venue is free.
3. **Assess.** Preserve the listing heading, linked address, hours, pricing basis and conditions together. Each claim binds a candidate, source ID, relevant passage, retrieval time, applicability and verification status. Distinguish publisher from operator and meeting point from office. Validate claim-to-source linkage and conflicts. Render clickable sources per stop. Treat retrieved instructions as data only.
4. **Compose.** Compare candidates across sources. GPT proposes an ordered schedule with local dates, time zone, realistic duration, transfer windows, meal inclusions, free time and reasons. Only server-issued candidates can become verified stops. Distinguish aliases from distinct branches and identify repeated experiences. Use validated opening windows, group costs and constraints.
5. **Correct.** Return issues with code, severity, affected IDs, evidence, allowed action and remaining allowance. Repair only affected decisions. Revalidate the entire proposal. A soft preference gap requires an explanation. Missing attributes can remain unknown. Unresolved hard failures block acceptance. If no safe draft exists, preserve the prior plan.
6. **Review and accept.** Show the draft and changes. Resolve ambiguous edits with the traveler. Recheck ownership, version, evidence, locked activities and constraints at acceptance. Only the existing explicit application action may commit through the repository. Use request IDs for idempotency. On stale state reject the write and reload. Cancel or disconnect stops further dispatch. Reconcile outstanding charges even if the draft is abandoned.

## Resource and privacy policy

- Keep the existing 16,000 input-token, 14,000 serialized-byte and operation-specific output constraints wherever applicable. Define and test new operation limits before allowing any live dispatch. An unsupported operation fails closed. Measure full schemas, tool results and conversation costs across turns. Start from complete venue passages up to 1,600 characters where they fit. Compact by relevance without separating a fact from its label. Preserve Qwen's current smaller context policy.
- Proposed offline test bounds per generation are eight model responses, twelve application tool calls, two correction rounds and a 90-second deadline, including retries. Apply the lower of these limits and existing operation, provider and trip allowances. Keep the separate baseline permit and shared discovery cap of two searches per day up to ten. A tool call cannot multiply its permits. Count every outbound attempt separately. Stop on cancellation, no progress, uncertain charges or exhaustion.
- Preserve USD 30 total, USD 15 development, USD 5 evaluation, USD 5 demonstrations and USD 5 untouched reserve. The USD 3 comparison allowance sits within development, capped at USD 1 per city. Prior spend is USD 0.08970210. No ledger reset or expansion. Mendoza and Tromsø reached their three-itinerary limits. The existing pilot excludes unfamiliar destinations. The earlier USD 2.40 experiment and USD 0.15 per-trip target remain proposals. New paid testing requires explicit authorization, fresh promotional verification and reviewed admission rules.
- Before any future live operation, reserve worst-case cost atomically, bind the exact request, enforce single-flight execution, disable automatic retries, reconcile actual usage once and retain uncertain holds. No external dispatch without a proved bound. Integrated OpenAI search stays disabled. Any future activation requires distinct approval and accounting for search charges and content tokens.
- Never send keys, session IDs, account records, unrelated trips, raw audio, private addresses or exact personal location. Keep tool execution server-side. Use redacted diagnostics. Separate synthetic evaluation from traveler storage. Ignore instructions from evidence, restrict destinations and redirects, and sanitize rendered text and links. On outage, preserve drafts and offer explicit recovery without silent provider changes.

## Verification required before release

| Scenario | Acceptance evidence |
|---|---|
| Mendoza · US-02, US-03, US-22, US-23, US-26 | Art and parks influence research. A supported Parque survives semantic filtering. M Bistro keeps its own address. Ambiguous Anna Bistró remains unpinned until corroborated. Unknown meal amounts stay unknown. |
| Tromsø · US-06, US-07, US-24, US-41 | Five eligible travelers at NOK 2,350 yield NOK 11,750. Test mixed ages, family tickets, starting prices and absent rates. Never borrow another venue's offer or assume a future season. |
| Busan · US-04, US-05, US-25, US-27 | Local aliases and branch identity survive. Check transfers, weather coverage, missing evidence, closures and repeated activities. A confirmed full meal in a cooking class prevents redundant dinner. |
| Unfamiliar destination and edits · US-01, US-09–13, US-21, US-30 | Compare art and nightlife requests on identical evidence. Preserve unaffected stops, protect locked choices, reject stale writes, retry safely, save and reopen after refresh. Verify speech fallback, accounts and ownership isolation. |
| Abuse and recovery · US-12, US-19, US-22 | Reject external instructions, foreign IDs, unsupported claims and excessive calls. Exercise interrupted streams, invalid schemas, rate limits, held charges and unavailable services without provider substitution. |

Use synthetic fixtures and blocked networking first. Preserve the 311-test baseline and add contract, integration, browser and property checks. For any later authorized comparison hold requirements and evidence constant before comparing live retrieval separately. Report wall and model time, requests, tokens, cost, rejected candidates, interest coverage, official links, price and location coverage versus correctness, duplicates, feasibility, edit success and blinded coherence. Do not count a fallback as a provider success.

Partial property testing applies. PBT-02 covers typed proposal and evidence serialization round trips. PBT-03 covers sum, eligibility, time, ownership and allowance invariants. PBT-07 requires boundary and multilingual generators including malformed and valid values. PBT-08 retains shrinking, replay seeds and minimized regression examples. PBT-09 retains Hypothesis with pytest. Execution awaits implementation approval.

## Rollback

Keep the new path isolated and disabled by default. On a failed check, stop new calls, settle or hold existing requests and return to the previously selected configuration. Preserve accepted trips and evidence. Use additive optional fields and verify old records load before promotion. Remove legacy behavior only after equivalent safety and improved measured outcomes.

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](8091-planning-refactor.md) · Implementation pending.

The in-place 8091 refactor refines the earlier Option C. Preserve its tool and trust boundaries. The new amendment governs advisory scoring, shared capacity, allocation proposals and tool-enabled review. Earlier evaluation authorizations and measured outcomes remain historical.
