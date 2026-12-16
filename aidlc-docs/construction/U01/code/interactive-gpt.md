# Interactive GPT workspace · 15 December 2026

> Historical launch record. See [current configuration](../../../../README.md) and [monetary settlement](8091-transport.md) before interpreting earlier activation instructions or caps. No live operation is authorized by this record.
Open [Trotters](http://127.0.0.1:8090/) in Chrome on the launch Mac. Choose **New trip** or **My trips** in the same guest profile. Keep its Terminal open. The launcher isolates browser sessions, trip storage and usage from the primary Qwen app on 8040. Account operations are disabled here.

The temporary integration uses GPT-5.4 mini for intake, venue selection and review. Python coordinates authenticated Tavily searches and scheduling. The ordinary guest interface handles edits, maps, weather, budgets and persistence. Supported direct edits can execute without another model call. The separate tool-directed agent remains available for development. All [25 historical observations](step-8-13-v2-live.md) stand.

## Starting or renewing

Stop only the interactive process with Control-C when ready. From the working checkout with existing private provider configuration and verified prior ledgers, run

```bash
PYTHONPATH=.runtime/preview-deps:src:. python3.12 scripts/interactive_gpt.py
```

Confirm dedicated project usage and at least USD 3 promotional coverage for the next hour before entering `verified`. The launcher checks free authenticated search capacity. Spending reservations, the USD 3 ceiling and up to 100 basic searches persist across restarts. Earlier recorded project cost was USD 0.79387410 against USD 30. Unsettled calls block dispatch. Saved trips remain available after the hour expires. A new installation cannot initialize from missing historical receipts.

## Live browser result

The traveler requested a moderate Paris trip for three from December 19–20, with a booked hotel, art museums, gardens and French restaurants. They corrected to two travelers and EUR 180 each for the whole trip excluding lodging. No venue, time zone or coordinates were supplied. The confirmation and saved trip reflected two travelers.

The streamed generation route took 24.025 seconds. The initial draft contained eight entries. Chat removed three editorial labels individually before saving. My trips reopened all five remaining stops after refresh. The actual schedule in local time follows.

| Date | Time | Displayed stop |
|---|---|---|
| Dec 19 | 10:00–11:25 | The MAM, Paris Museum of Modern Art |
| Dec 19 | 15:00–16:25 | Useful information (removed) |
| Dec 19 | 16:55–18:20 | The Panthéon |
| Dec 19 | 19:00–20:15 | Bistrot Paul Bert |
| Dec 20 | 09:30–10:55 | Details of interest (removed) |
| Dec 20 | 15:00–16:25 | History & Monuments (removed) |
| Dec 20 | 16:55–18:20 | Tours de Notre-Dame |
| Dec 20 | 19:00–20:15 | Bouillon Chartier Affordable Classic Paris Bistro |

[Reopened itinerary](../evidence/paris-browser/itinerary.jpg) · [Map and forecasts](../evidence/paris-browser/map.jpg) · [Budget](../evidence/paris-browser/budget.jpg)

Two of five venues mapped. Both dates had forecasts. No walking estimates, confirmed prices, verified opening times or reliable overall cost. The budget excluded lodging and unknown costs. Gardens and lunches were missing, the second morning was empty, and descriptions varied from generic to venue-specific. The interface still marked the French restaurant preference unconfirmed. Treat times as suggestions. The demonstration through reopening used seven GPT requests and five authenticated searches, estimated USD 0.01693650. Subsequent independent use shares the same cumulative cap.

## Changes after launch and remaining work

The running instance loads code once. Restart to pick up the later heading checks, country clarification, regional zone fallback, single-day handling, family counts, monetary corrections and dietary preference changes. A missing multi-zone city mapping can trigger one additional metered inference constrained to installed zones for the named country. Uncertainty still requires clarification. Directly disclosed hard requirements remain subject to validation.

In the separate agent, Python looks for a named listing inside the source and evaluates attributes independently. Missing facts stay unknown. Suggested text replaces unsupported descriptions. Different identities, conflicting verified branches and exclusions remain blocking. Matched packets retain their original destination scope. Fresh listings need local evidence. Incidental mentions provide identity only.

An offline check aligned source IDs in order with the 72 processed registration calls, using the visible captured excerpts and offset-zero reads. 50 calls returned candidates, 14 lacked sufficient identity or location support, and eight combined different identities. Repeats count separately. This diagnostic cannot establish itinerary completion or factual accuracy. The live study result remains 1 of 72. Both checkouts passed 372 offline tests with 85% coverage. No second paid study ran.

1. Resolve critical reliability issues first. Verify the latest executable with one reviewed trip, reject editorial labels consistently, fill schedule gaps with supported alternatives and verify constraints through edits.
2. Finish mandatory evidence and UI work. Check maps, pricing, conversion, sources, interest coverage and saved changes against the original acceptance criteria. Reconcile remaining Code Generation checklists and obtain the required gate decisions before formal Build and Test.
3. Defer optional polish and provider promotion. Keep Step 8.14, legacy removal, formal acceptance and merging separately gated.

## 16 December 2026 · Free search renewal

The 8090 S1–S5 verification stopped after 13 searches brought the interactive ledger to its historical 100-attempt limit. This proves local exhaustion only. Approval dec16-8090-s5-renew supersedes the interactive search cap above. At launch, authenticated free plan and key headroom determine additional Basic attempts. Keep the cumulative attempt history and check the ledger snapshot across the usage probe. Both interactive modes share this balance. The controlled study stays separate. No change to FR-03/04, the time window, monetary holds or the USD 30 project ceiling.

On 8090, a failed dispatched Basic attempt consumes its permit even if no results return. It carries zero GPT usage. An optional search interruption stops further discovery and lets selection or review use existing trip evidence, with a visible warning. Required evidence, credential failures and unresolved accounting remain blocking. No keyless replay or paid search fallback.

## 16 December 2026 · Coordinated intake interruption

The active window had time and funding left. One intake reservation remained open after the input count. The prior adapter recorded no request-level diagnostic that could distinguish transport failure, provider rejection, parsing and settlement. No charge or root cause is inferred. See dec16-8090-hold-approved.

The coordinated adapter now inherits the same diagnostic implementation as the agent through their common base. It writes a separate private transport log with dispatch identifiers, timestamps, statuses, stage, hold, numeric usage and controlled failure labels. No keys, traveler text, URLs, raw bodies or arbitrary exception messages enter this log. The interview and revision handlers may show a safe stage and reservation state. Output decoding after settlement is distinguished from failures with an open hold. No automatic retries or releases.

The launcher supports the existing operator-only account-uncertain operation on 8090 as well as 8091. Check the target port first. Bind recovery to one reviewed ledger fingerprint, exactly one hold and the same project. Keep the full amount against the allowance and mark usage unknown. Never use a new fingerprint to repeat a completed action. The ordinary launch command is unchanged.

## 16 December 2026 · 8090 research allowance

Coordinated trips now share 40 search attempts including the baseline. The separate venue selection limit is also 40. GPT can request targeted follow-ups through the existing review. Searches stop earlier when no follow-ups are needed or resources bind. See the current FR-03/04 amendment. The last recorded hold is already reconciled. Use ordinary launch without recovery flags.
