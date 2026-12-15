# U01 Persistence at the Step 8 checkpoint

The local demo creates .runtime/demo/sample-trips.sqlite3. TripRepository in repositories/sqlite.py initializes storage and scopes lookups by session owner and trip ID. It stores preferences and previews, reserves discovery calls, and handles acceptance and revision replay. Expected versions protect against conflicting changes. Saved reports feed history and recap.

Active interview drafts are in process memory and expire after 30 minutes of inactivity. A server restart loses the active chat. Saved SQLite data has a separate lifecycle. A new browser session cannot be assumed to recover a prior owner's history. The approved account, verification and revocation flows remain open.

Evaluation publication is implemented in evaluation/service.py. It stages a projection, publishes a local report, supports cleanup and computes summary metrics. Test files exercise these paths with temporary data. No real team scores are inferred. Keep databases, ratings, audio models and runtime credentials outside Git. See tests/unit/test_repositories.py and tests/integration/test_exports_evaluation.py.
