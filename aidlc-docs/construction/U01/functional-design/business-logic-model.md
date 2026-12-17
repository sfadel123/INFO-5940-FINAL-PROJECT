# U01 Business Logic Model

**Status:** Approved by the team at the Functional Design gate on 2026-12-10T20:10:48Z (UTC recording time). See the [approved plan](../../plans/U01-functional-design-plan.md).

## Lifecycle and orchestration

1. **Account and draft.** C10 authenticates a verified owner. C01 sends the server-established identity to C03 to establish a C08 working session. C11 supplies minimal correctable profile/history context for the local interview. C04 may propose multiple extracted facts, an inference or a question. C02 merges and validates typed proposals, displays relevant conflicting alternatives, and prepares a versioned summary for explicit confirmation. Profile edits ask whether to apply to this trip or future trips. Future-only updates leave the trip alone; current-trip changes go through a scoped preview. Account deletion revokes identity, invalidates working access and removes owner data; late operations recheck the owner before committing.
2. **Generation request.** Authenticate and authorize the trip/session, validate request shape, check or register command identity under server scope, validate expected version and load an immutable canonical context. Require confirmed preferences. Create or reload a durable control record before any permit. Reuse baseline and compatible rates; acquire missing baseline or rates through separate typed permits. If no usable baseline or required budget conversion, return a bounded unavailable/needs-input result. Preserve prior accepted plan and work receipts.
3. **Discovery and proposals.** C04 proposes bounded purpose/language queries using minimal relevant facts; Python checks query purpose and disclosure. C03 reserves each Tavily attempt in C14 before C05 dispatches. Register retrieved evidence; keep discovery distinct from known-source verification and from public-place/weather lookups. C07 checks ownership, date relevance and strict constraints before admission; C04 provides evidenced factor proposals; deterministic business rules validate and order them. C04 may draft variants from admitted candidate IDs and fixed commitments. C07 validates independent schedules/costs; return honest gaps or a partial preview for conflicts. A failed or cancelled operation does not unspend attempts.
4. **Selection and updates.** C03 returns server-held previews with base versions. Accept only an owner-confirmed, applicable preview; validate the chosen variant or scoped diff under current canonical facts. Persist the result atomically with receipt/version compare-and-set, one accepted plan and the evidence required to explain it. Fix only explicitly authorized fields/items. For date edits, evaluate proposed availability using the intersection of the current available allowance and the proposed remaining allowance; a later confirmed increase becomes available only after confirmation. A two-day trip that spent four searches and becomes one day has zero available after confirmation. Required extra discovery for an extension can be explicitly requested after accepting the date change if the date change itself is valid. Preserve existing accepted content when a replacement cannot be found. Same destination uses existing baseline. A destination change requires an explicitly confirmed new trip, retaining the old trip and its consumed allowance, with a distinct baseline and quota for the new one. No implicit new-trip creation.
5. **Display and follow-through.** C03 builds authorized views for the selected variant/accepted version; updates ratings/protection only in their separate command paths. C12 presents public places/weather and nearby cached choices with documented uncertainty. An explicit nearby discovery request uses the same trip quota and a nonprivate public place/neighborhood query. C11 manages favorites/private feedback and owner-only history/recaps. C13 renders reviewed frozen exports; user distributes files. Eligible ongoing activities can be revised despite a past trip start; history stays readable.
6. **Recover or decline.** A decline removes preview authority. A stale expected version or mismatched idempotency digest returns conflict and a safe reload path. Expiry/restart discards temporary drafts/previews; reauthenticate and reload durable state. Mark in-flight work interrupted on recovery when its outcome was never recorded; keep issued/reserved attempts spent and reuse recorded evidence. Deliberate eligible retries are new bounded operations and never replay an already-counted revision intent. A cancellation or concurrent deletion prevents a late accepted write.

## Mutation, permit and invalidation contract

| Event | Canonical effect |
| --- | --- |
| Authenticated receipt for a distinct revision intent targeting the current owner-authorized trip | Record the request ID and increment the durable intent count once before validating the change fields, provided the server can identify the trip and request safely. Malformed envelopes without a verifiable target or request ID cannot establish an intent. A later business validation rejection, provider failure, preview rejection or decline preserves the count. Confirmation, exact replay and protocol-level transport retries add zero. |
| Attempt reservation or provider response | Scope to an action/request, receipt and trip. Serialize reservation against current cumulative consumption and effective cap; persist before external work, never hold the trip transaction open across network I/O. Record successive automatic eligible provider attempts individually. Late results may register evidence only if still authorized and compatible. |
| Change to dates, constraints, party, mode, budget or currency | Invalidate dependent schedules, price summaries or eligibility proposals; revalidate protected and unaffected content. Retain evidence where still relevant. Apply FD04 on confirmed same-destination duration changes. Currency changes or stale rates requiring conversion use a pinned rate preview under FD03; no automatic repricing. |
| Accepted-plan/protection version changes | Invalidate superseded variant and revision confirmations. Maintain ratings independently and read latest stars when evaluating. Async results may not overwrite a newer plan or resurrect data after deletion. |
| Reload, expiry or sign-out | Preserve durable accepted snapshot, selected citations, eligible durable evidence and spent quota; enforce current authority. Never restore acceptance, ownership or provider permits from browser snapshots. |

Same-trip accepted writes use optimistic version checks with serialized short mutations. Read-only display, rating updates, quota receipts and source additions do not independently authorize accepted-plan changes. Provision specific operation sub-identities for retries under the original user intent. Define the transaction/storage and replay-retention mechanics at NFR Design.

## Final-once team evaluation

Use the ten approved synthetic inputs in the 4/3/3 destination distribution. Team evaluation is explicit. Freeze an accepted version, rating state, revision count and the stable displayed activity order. C03 constructs an anonymous projection and sends only transient check targets plus that projection to C09; C09 calls C05 to record actual link outcomes. A failed or absent accepted itinerary is reported separately. Evaluator review records actual results only; link failure/unavailable does not count as loaded.

Proposed crash-safe boundary: after link checks, recheck the captured version, ratings revision and intent count. C03 hands a finalized allowlisted record to C14. In one local transaction, set a private trip finalized boolean for this evaluation and insert a detached anonymous outbox row keyed solely by a new random anonymous ID. Keep the boolean free of that ID and the outbox free of owner/trip keys. C09 publishes through the anonymous C14 adapter. Serialize publication, validate existing JSONL and replace it atomically with the old valid rows plus any missing anonymous ID; retry by ID and remove staged rows only after confirmed publication. Replays of the trip-level finalization do not create another row. If publication cannot complete, report pending/unavailable, with no success claim. Finalization/write recovery, cleanup of temporary files and exclusion of identifying metadata/diagnostic correlation are NFR review items. No persistent identifying crosswalk or ordinary-user evaluation telemetry. Use separate explicit evaluation cleanup for the detached anonymous queue/file; delete all demo data at the end.

## Module boundaries and review findings

The [approved 25-edge dependency matrix](../../../inception/application-design/unit-of-work-dependency.md) governs direct calls. Three prose shorthands suggest direct edges absent from the matrix. Preserve the matrix using these explicit handoffs:

| Prose shorthand | Functional flow |
| --- | --- |
| C01 direct profile/history call to C11 | C01 sends profile/history commands to C03, which invokes C11. |
| C10 directly opens or closes C08 | C10 establishes/revokes authentication through C14; C01 sends the verified/protected operation to C03 for C08 creation or cleanup. Server-side revocation denies later operations even if transient cleanup needs recovery. |
| C12 directly invokes C07 for geography validation | C03 hands C12 output to C07 for canonical checks and combines them into the view. C12 can perform its pure distance operation on validated inputs within its own boundary. |

These are routing decisions for review. They preserve the user-visible outcomes and require no FR/story changes. C09 never reads private trip data; C13 has no repository or network access. See [rules](business-rules.md), [entities](domain-entities.md) and [frontend contracts](frontend-components.md).

### Step 8 correction | December 15, 2026

The interview retains the lower and upper budget bounds, basis, period and strictness in server-held limits. The upper endpoint drives existing Decimal limit checks. The lower endpoint describes the requested range and never forces spending. Recompute equivalents from original bounds after edits. Request missing scope and currency before generation. Keep unresolved questions separate from consent. Preserve the same specification in preferences_json as budget_specs. For legacy saves without scope metadata, retain their stored per-person values.

The model proposes grounded changes, intent and a response. Validate quotes against the latest message and keep prior facts absent an explicit change. The stay decision is needed, booked, excluded or unknown. Only needed activates lodging discovery. The existing nullable booking flag remains for compatibility. A hotel preference does not establish a reservation. Apply corrections to this trip only. Rebuilding from a saved trip creates a separate preview and keeps the original.

## December 15, 2026 · Optional inference pilot

For approved synthetic runs only, check identity and replay, prepare and reserve, dispatch once, settle usage independently of result validity, then validate the proposal. Keep the accepted itinerary through interruption.

[Amended design](../nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../plans/U01-code-generation-plan.md#step-8-amendment)

## Step 8.8 · Option C design direction · 15 December 2026

A traveler turn can request information, clarify a fact, generate a draft or propose a targeted revision. The planner may request evidence and suggest corrections. Keep confirmed facts, tentative suggestions, exclusions and locked stops distinct. C03 revalidates any complete proposal against current evidence and trip version. Conflicts require correction or traveler review. Only explicit acceptance commits a validated change.

[Proposed planning architecture and acceptance checks](../nfr-design/option-c-planning.md) · Implementation pending explicit approval.

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../nfr-design/8091-planning-refactor.md) · Implementation pending.

Load scoped current facts and version, interpret all clauses together, stage changes, investigate with available tools, compare alternatives, check a complete proposal, review and repair, then show one diff. Save only on explicit confirmation. A question alone proposes no write. Report lost capacity, partial dates and rejected operations individually.

### 8091 pre-generation conversation · 16 December 2026

Under FR-01/02/10 and the [intake amendment](../nfr-design/8091-planning-refactor.md#16-december-2026--user-led-intake-amendment-after-london), a plain answer or partial update completes an ordinary turn. Either may leave the draft unready. Undated duration and flexible timing replace stale dates without becoming calendar commitments. GPT requests preparation when appropriate. After validation only the owner's current confirmation enables generation. The post-generation proposal and persistence rules above continue unchanged.

## 16 December 2026 · 8090 stabilization approval

Audit dec16-p1-p2-approved supersedes earlier pending labels. 8090 is the primary MVP foundation. Locally implement P1 with shared identity, request coverage and one coordinated review and rescheduling pass. Verify before P2 consent batches, pricing evidence, fit, timing and display. About 35 seconds is an objective only. Preserve existing financial enforcement, privacy, mandatory constraints and deployment defaults. No live testing, Git publication or subsequent stage authorized.

## 16 December 2026 · Coordinated selection follow-up

The existing 8090 pipeline owns initial searches, calls GPT for nominations and orders, and applies the scheduler. The existing review sees day counts excluding meals and all confirmed interests. It chooses supplemental research from trip interests, requested experiences, public site names, activities and dining. Python uses those identifiers to construct searches with the existing time, credit and call limits. A missing explicit request, underfilled day or meal gap can also prompt bounded follow-up. No free-form model-authored outbound payloads or second agent. New destination-independent selection and verification rules apply equally to supplemental results and the server-held shortlist for edits. 8040 and 8091 retain their respective orchestration.


## 8090 scope decision · 16 December 2026

Target under dec16-scope-authority. Use the same GPT interpretation in the 8090 interview, generation, working draft and reopened trip. Give GPT current decisions, unresolved references and relevant prior context. GPT identifies meaning, query priorities, evidence-supported choices, overlaps, meal roles, duration estimates, order and changes. Python carries out searches, checks evidence, computes feasible times and costs, stores state and enforces objective constraints. Keep the existing coordinator. No extra agent.

A feasible supported choice survives unchanged in meaning. Return any material obstacle with its affected reference and reason to the existing repair or clarification path while resources permit. Check the resulting schedule after the last change. Explain remaining gaps or limits to the traveler. Questions alone never change the plan.
