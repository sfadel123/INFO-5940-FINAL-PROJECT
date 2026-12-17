# U01 NFR Design Patterns

**Status:** Approved at 2026-12-12T01:01:53Z (UTC recording time). [Plan and exact answers](../../plans/U01-nfr-design-plan.md) · [Approved NFR requirements](../nfr-requirements/nfr-requirements.md).

## Admission, deadlines and progress

- Admit one model-backed planning operation across the app and one active planning operation per trip. Check authorized command identity and exact replay before admission. A competing request receives 409 with a safe same-trip busy status or a generic app-wide busy status, never another trip's data. Keep accepted content visible and permit deliberate retry. Preserve FD12 distinct revision intent counting even on later business rejection; a replay never counts twice.
- Use one local planner process for the in-process admission limit. Reserve the trip operation and version under short SQLite writes; close transactions before provider calls. Release admission on every terminal path, after outstanding local model work has ended or been confirmed stopped. On restart reconcile any persisted running receipts as interrupted before admitting new work. Late results cannot mutate a newer, cancelled, expired or deleted trip.
- Enforce the existing 300-second operation ceiling, 120-second model call ceiling, 30-second search/rate call ceiling and twelve model calls including retries. Keep existing output size and discovery/baseline limits. Use a monotonic deadline, bound each call by remaining time, and reserve enough time for deterministic validation and result delivery. Provider retries occur only where authorized, within the same operation and quotas. Keep the Functional Design limits for verification, link checks, geocoding and weather pending actual provider verification. No DEF-15 limit increase is proposed.
- Check baseline and required budget conversion first. Allocate remaining model/evidence effort across eligible lodging variants in bounded passes. Share eligible evidence without blending independent costs or relaxing strict claims. Validate each returned alternative; label partial results or show an honest shortfall. Do not spend optional work needed for mandatory validation.
- Return an authenticated streamed response to the bounded planning request. Emit acknowledged, phase, and terminal messages with request ID and safe status; terminal data identifies a versioned preview or expected failure. Use structured stream framing and reject malformed frames; before headers send normal HTTP error status, after headers send a typed terminal error. One-second acknowledgement is a controlled browser test target. Validate on desktop Chrome and Safari and supported zoom/narrow viewports.
- On detected disconnect stop scheduling, request cancellation of in-flight calls where supported and persist a safe interruption status. Keep accepted plan, durable eligible evidence and every spent reservation. Reauthenticate/reopen using canonical state and show the last operation type/status with an explicit retry; re-enter transient details. No disconnected job queue or automatic acceptance.

## Identity, privacy and lifecycle

- Use server-issued opaque authentication credentials with protected stored digests, HTTP-only cookies, strict same-site handling and state-change origin/CSRF validation. Keep session identity separate from authentication. Use host-only cookies and secure transport attributes compatible with the reviewed loopback configuration; verify behavior on both target browsers. Separate default browser-session credentials from an explicit stay-signed-in option. Proposed review bounds are an eight-hour absolute default sign-in lifetime and a seven-day absolute opt-in lifetime. Sign-out and deletion revoke server-side access. Reauthorize fresh planning context on return; two idle hours excluding active work and restart expiry still apply.
- Store password hashes using a maintained password-hashing implementation with per-password salts; propose Argon2id subject to dependency verification and reference-laptop settings. Keep verification material protected and out of logs/provider/model payloads. Use random single-use codes, ten-minute expiry, five guesses per issued challenge, sixty seconds between sends and a proposed maximum of five sends per account per hour, including failed sends. Count sends and guesses atomically, expire on success, invalidate on superseding issuance and avoid response details that reveal account existence. Verify authenticated Gmail TLS delivery with team-controlled test inboxes.
- Scope every private read/write and evidence resolution to owner/trip and version. Validate types, sizes, safe source destinations and redirects; enforce the approved secure fetch policy and treat retrieved text as untrusted. Keep exact private location transient and provider queries disclosure-minimized. Stop microphone capture on disable/navigation/error and keep editable transcript and typed fallback. Verify ignored private paths, revocation/deletion, export allowlists and replay under deterministic tests.
- Use bounded sanitized diagnostics with operation category, outcome and timing only as approved later. Exercise detection and safe recovery using synthetic failures and real controlled checks; keep credentials, raw request text and identity/position out of diagnostic artifacts.

## Public cache and acceptance evidence

Reuse matching public geocodes and weather only within the Functional Design freshness windows and applicable provider policy. On expired/missing data after refresh failure, show unavailable for current results. A matching last-known result can appear separately with source and age when meaningful and permitted. Historical weather never renders as the current observation or forecast for the requested dates. If policy requires discard, omit the historical value. Never send a private coordinate to refresh a public cache. Surface text/map fallback and keep the accepted itinerary unchanged.

Qualify Qwen on the reference laptop before relying on model-dependent code, using both approved small and large synthetic cases. Collect actual typed-output, time, memory and failure evidence. Carry provider access, cost, policy and bounded workload verification forward. Proposed lifetime, send-cap and dependency choices above are part of this review, not measured behavior. No code or benchmark ran.

## December 15, 2026 · Optional inference pilot

Use atomic reservation, idempotent settlement, explicit failure and reconciliation after ambiguous outcomes. Disable hosted retries. Preserve one active model operation and all tighter deadlines. Enforce offline ordinary tests.

[Amended design](hosted-inference.md) · [U01 implementation approval pending](../../plans/U01-code-generation-plan.md#step-8-amendment)

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](8091-planning-refactor.md) · Implementation pending.

Reserve shared trip permits before dispatch, including retries. Preserve consumption after failure. Return typed issues keyed by request and tool ID. Bind accepted versions to immutable evidence and rate snapshots. A repairable failure may reopen permitted tools. Preserve the last safe draft and disclose unresolved work. Authorization and spending failures stop outbound work.

## U01 submission scope · 16 December 2026

Apply the [approved four deferrals](../../plans/U01-scope-review.md) to the frozen prototype. The implementation is unchanged. Preserve draft acceptance and ownership, source checks and disclosure of unresolved locations. Measure gaps in visit coverage and compound edits. For NFR-02, server-side guest expiry and revocation are deferred only for local synthetic use on a trusted laptop. Privacy and cleanup remain required. No testing, performance or spending limits changed.
