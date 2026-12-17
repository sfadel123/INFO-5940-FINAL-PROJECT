# U01 NFR Logical Components

**Status:** Approved at 2026-12-12T01:01:53Z (UTC recording time). [Design patterns](nfr-design-patterns.md) · [Approved dependency matrix](../../../inception/application-design/unit-of-work-dependency.md).

| Responsibility | Owner and handoff | Review evidence |
| --- | --- | --- |
| HTTP stream and browser recovery | C01 invokes C03 using server-established authorization. C01 translates ordered phase/terminal events into accessible status; on disconnect recover with an authorized trip read. | Measure visible acknowledgement, transport interruption, error-before-headers and typed error-after-headers in Chrome/Safari. |
| Planning admission and work budget | C03 coordinates the app-wide slot and trip conflict check, immutable snapshots, absolute deadline and provider permits. C14 persists version/receipt/count; C08 hosts temporary previews; C07 validates candidates and acceptance. | Concurrent trips, same trip, exact replay, stale and deleted owner, cap under retries, shutdown and orphaned work recovery. |
| Model and providers | C04 model, C05 known-source/discovery, C06 rates, C12 public geography/weather. All receive bounded purposes. C03 controls scheduling and C07 validates canonical outputs. | Early Qwen and later integrated qualification, scoped disclosure, actual provider access, attribution and bounded failures. |
| Authentication and verification | C01 calls C10, which uses C14 for account/challenge/credential records. C01 coordinates the C03/C08 session flow under the approved matrix. C11 receives owner-authorized profile/history requests through C03. | Attempt limits, resend race, credentials expiring and revoking, cross-account source/trip access, optional browser persistence and Gmail delivery. |
| Public and private persistence | C14 provides scoped SQLite repositories and public-only geography cache interface for C12. Transient chat, voice and live position stay within approved temporary boundaries. | Cache age and unavailable examples, cleanup/revocation, ignored journals, durable version and quota across restart. |
| Frozen outputs and evaluation | C13 renders allowlisted HTML/calendar using C07. C03 supplies owner-authorized evaluation projection; C09 performs bounded checks through C05 and publishes through the separate C14 anonymous interface. | Verify versioned calendar/HTML output, unsafe strings, allowlists and crash-safe anonymous outbox deduplication without persistent owner mapping. |

Use the existing fourteen-module matrix and intentional intra-process responsibilities. Separate infrastructure choices (runtime paths, ports, test hosts, provider credentials availability and CI) in focused local Infrastructure Design. PRE01–PRE16 are advance planning inputs. Resolve them before the applicable later approval; NFR Design documents the known design without treating those replies as required for this review.

DEF-04, DEF-08, DEF-09, DEF-10 and DEF-11 retain implementation verification of transactions, auth/deletion, browser speech, provider/cache policy and fetch controls. DEF-15 retains the current approved budgets pending actual workload evidence. DEF-06 remains open until the model benchmark runs, and PBT-09 framework selection remains Hypothesis, with configuration still DEF-05. PBT-02/03/07/08 implementation checks are N/A at this design gate; PBT-01/04/05/06/10 remain advisory. Security and Resiliency extension baselines are disabled. Existing product protections continue. No requirement or story change was identified.

## December 15, 2026 · Optional inference pilot

The C03 coordinator controls a shared attempt budget across interview, generation, review and revision. C04 returns typed output plus usage. C14 keeps an independent ledger. Existing domain validation remains authoritative.

[Amended design](hosted-inference.md) · [U01 implementation approval pending](../../plans/U01-code-generation-plan.md#step-8-amendment)

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](8091-planning-refactor.md) · Implementation pending.

One trip state and planning agent coordinate the existing service boundaries. C03 mediates C04 requests to C05/C06/C07/C12. C08 holds transient exchanges and C14 controls durable state. No direct model writes, new agent process or duplicate planner.


## 16 December 2026 · 8090 local stabilization verification

NFR-02, 06. Location processing is separate from generation. Keep version and owner checks, deduplicate, reuse positive and short-lived negative results and stop on provider interruption. PublicPlaces serializes default requests with a one-second spacing within a Python process. This does not synchronize independent preview processes. Avoid concurrent public lookup runs. Generation has an advisory 35-second objective for comparable three-day trips. Existing operation deadlines, paid call admission, promotional coverage and the shared USD 30 ceiling remain unchanged.

## 16 December 2026 · Interactive coordination and resource boundaries

The existing 8090 coordinator retains GPT-5.4 mini nominations and review, authenticated Basic search, Python scheduling and SQLite. The persistent trip counter covers up to 40 discovery attempts including baseline, retries and replacement searches. Generation also bounds selection calls at 40. After a changed researched schedule one additional review may run with sufficient remaining time. No recursive discovery. A requested replacement may require one search per target under the shared limit. Only public trip topics go to search. Rejected proposals do not refund provider consumption.

Launcher renewal uses verified remaining free capacity and persistent usage. Preserve the shared USD 30 ceiling, promotional window, outstanding reservations, frozen state and single-settlement checks. Record transport stage without raw provider payloads. UI consent governs optional public lookups separately. No new service, infrastructure, performance waiver or permission for live calls.

## 16 December 2026 · Coordinated MVP correction (u01-wire-start)

Exercise production request construction, strict JSON decoding including booleans, usage settlement, authenticated search adapter, actual routes, guest persistence and UI in isolation. Stub HTTP, fixture credentials and live-only environment admission in tests only. Forbid external access in rehearsal. Keep launch checks and financial protections in production. Component fakes do not establish adapter correctness. Live judgment, retrieval, geography and performance require separate verification.


## 8090 scope decision · 16 December 2026

The 8090 coordinator retains approved providers and bounded calls. GPT proposes public searches and evaluates options. Python restricts outbound data to relevant public terms, validates references against the owner's retrieved evidence and executes only supported operations. No arbitrary network actions. Return factual conflicts through existing bounded review, with a final consistency check on what will be displayed. Keep the original user decision when repair fails. Record anonymized stage, reason, counts and first binding limit without raw messages, private addresses or secrets. Retain production decoder and settlement paths in isolated HTTP tests. Live behavior requires separate evidence.
