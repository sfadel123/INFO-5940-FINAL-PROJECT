# U01 Persistence at the Step 8 checkpoint

## Module 60 · 16 December 2026

The coordinated 8090 guest launcher uses scripts/interactive_gpt.py and private trips.sqlite storage. Reopening depends on the original guest session. Keep the persistent accounting history, credentials and trip data outside Git. A source checkout alone cannot reproduce the live session. Preserve the Qwen local path and experimental 8091 separately. See [gate review](gate-review.md) for current evidence and limits. Earlier sections below describe their original checkpoints.

The local demo creates .runtime/demo/sample-trips.sqlite3. TripRepository in repositories/sqlite.py initializes storage and scopes lookups by session owner and trip ID. It stores preferences and previews, reserves discovery calls, and handles acceptance and revision replay. Expected versions protect against conflicting changes. Saved reports feed history and recap.

Active interview drafts are in process memory and expire after 30 minutes of inactivity. A server restart loses the active chat. Saved SQLite data has a separate lifecycle. A new browser session cannot be assumed to recover a prior owner's history. The approved account, verification and revocation flows remain open.

Evaluation publication is implemented in evaluation/service.py. It stages a projection, publishes a local report, supports cleanup and computes summary metrics. Test files exercise these paths with temporary data. No real team scores are inferred. Keep databases, ratings, audio models and runtime credentials outside Git. See tests/unit/test_repositories.py and tests/integration/test_exports_evaluation.py.


## Guest session review · 16 December 2026

scripts/interactive_gpt.py maps the 8090 cookie to sample_session. web/routes.py sets a session cookie. repositories/sqlite.py looks up the digest in sample_sessions without a time check. The table stores a digest and owner. Browser session lifetime and interview draft timeout do not establish server-side guest expiry or revocation. US-13.AC2 remains open.

## U01 submission scope · 16 December 2026

The [approved U01 decision](../../plans/U01-scope-review.md) defers guest expiry and revocation only. Temporary data cleanup remains unverified.
