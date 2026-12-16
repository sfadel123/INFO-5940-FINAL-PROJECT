# Step 8.13 · Controlled live evaluation

December 15, 2026 · Construction U01 · [Approved protocol](../../plans/U01-step-8-13.md)

## Admission evidence

The grant dashboard showed sufficient promotional coverage expiring January 13, 2027. Rounded usage agreed with the dedicated pilot ledger. The verified receipt covered 48 settled requests, USD 0.08970210, no holds. The previous pilot authorization expired. Its counters remain unchanged. The initial project allowance remaining is USD 29.91029790. The evaluation can reserve up to USD 4.80 across the 24 sessions within the USD 5 allocation. No other paid service is authorized.

The [published model rates](https://developers.openai.com/api/docs/models/gpt-5.4-mini) agree with the ledger. The runner checks [authenticated Tavily usage](https://docs.tavily.com/documentation/api-reference/endpoint/usage) before initialization and before searches. It requires 100 available included credits at launch and permits only basic search. A separate owner-only ledger binds reservations to the project, session, operation and request digest. Unknown receipts block further dispatch. No reset or automatic rerun. Raw sources, provider replies, geography, HTTP responses and usage stay private.

## Reproduction and scope

Run scripts/evaluate_813.py from the working checkout in an operator terminal with Python 3.12 and the preview dependencies. The isolated localhost port is 8083. Start at /trial, open the planner and use the displayed prompts. Record the first outcome, including failures, before closing each case from /trial. Closing runs the outstanding controls. The runner alternates fresh arm order. It preserves the legacy arm's ordered search results for both matched sessions, with contact redaction and URL query removal before either model sees the data. A missing baseline leaves the matched pair untested. Geography is cached by exact query for matched runs, so unseen queries still require a live lookup. Both arms share one dated ECB feed.

The fresh agent runs through the browser. Controls use the real app routes in process with live providers and the original frozen trip requirements after the intake probe. Check intake drift before treating fresh pairs as equivalent. No named venues are supplied. Three new cases use near-term dates for weather coverage. Signed-in access and voice are unavailable in the isolated guest harness. Independent reviewer scores remain outstanding. These limitations prevent a formal acceptance claim.

## Status before first dispatch

Both local and publication suites passed 350 tests at 85% coverage, including four new guard tests. Socket access was blocked during those tests. No live itinerary, Tavily balance, UI outcome or quality gain is claimed by this checkpoint. Preserve the [Step 8.7 baseline](step-8-7-comparison.md) separately. The primary app and Qwen default remain unchanged.

Security and Resiliency are disabled. Partial property-based checks use seed 5940 for free-capacity bounds. No live service is called from tests.
