# Interactive GPT-led planner · December 15, 2026

> Historical launch record. See [current configuration](../../../../README.md) and [monetary settlement](8091-transport.md) before interpreting earlier activation instructions or caps. No live operation is authorized by this record.
[Open the planning agent](http://127.0.0.1:8091/) on the launch Mac. The top of the chat identifies the GPT-5.4 mini planning agent. [8090](http://127.0.0.1:8090/) remains the earlier Python-coordinated GPT planner. [8040](http://127.0.0.1:8040/) remains the primary Qwen application.

Run from the working checkout in a separate Terminal tab with the existing private provider setup and ledgers.

```bash
PYTHONPATH=.runtime/preview-deps:src:. python3.12 scripts/interactive_gpt.py --agent
```

Check the dedicated project and promotional coverage before entering `verified`. Both development processes share one private ledger, one USD 3 allocation, the remaining free search permits and an hourly authorization window. Avoid simultaneous generations. Keep the Terminal open. Restart only this process to load new code. The guest cookie and trip database are separate on each port. Credentials, private chat, provider payloads and database files stay outside the repository.

## What runs

The normal frontend sends the current trip through the existing tool loop. GPT chooses queries, reads Tavily results, proposes establishments, composes local-time visits and submits changes. Python controls authenticated requests, source identity, factual attributes, pricing, conversion, schedule validation, protected edits and persistence. The agent cannot switch to baseline generation. Public map and forecast lookup requires the traveler to load the map. Source records are scoped to the owner and trip. An addition must include a newly registered candidate backed by a result from that revision. Saving revalidates the proposal against stored evidence.

## Rome · initial observation

The original preferences were reconstructed from the local Rome record. The browser received ordinary language about five family members visiting January 15–18, 2027, moderate spending, booked lodging, Roman historical sites, art, museums and a cooking class. No technical zone, venues, coordinates or schedule were supplied.

The first generation failed after 18.198 seconds. One authenticated search produced five nominations, two accepted. Repeated visits caused validation conflicts until the correction limit stopped the request. There was no itinerary. Including intake, nine model requests and one search cost an estimated USD 0.03070650. The app also showed the cooking class as food.

The correction surfaces missing distinct choices to GPT, directs it back to research before schedule repair, reserves time for final composition and removes duplicated activity text from the food list. It preserves the 32-tool, 16-turn and three-repair boundaries. The historical v1 and v2 results remain unchanged.

[Browser intake](../evidence/rome-agent/intake.jpg) · [First generation stopped](../evidence/rome-agent/first-failure.jpg)

A new credit window does not prove that the new process owns the port. Stop the previous 8091 server with Control+C before relaunching. Confirm a different listener before repeating the Rome journey.

## Rome · second observation

[Corrected intake](../evidence/rome-agent/corrected-intake.jpg) · [Guard stopped dispatch](../evidence/rome-agent/request-guard.jpg)

A different listener served the same browser request. It recognized the cooking class separately and made two authenticated searches. Generation ended at 3.345 seconds before extraction. Two model calls including intake cost an estimated USD 0.00334155. The old error combined size and privacy failures. No raw provider text was retained, so the triggering substring or size cannot be established. Offline reproduction confirmed that a standalone at sign or social handle in a public excerpt could pass redaction and then block an entire request. Redaction now removes those tokens before dispatch. The final filter and byte limit remain enforced with separate messages. Startup now checks for an occupied agent port before renewing credit authorization.

## December 15 · Schedule review recovery

A subsequent 40.723-second generation registered six distinct candidates. Its first final schedule passed Python validation. The mandatory second transcription introduced an invalid meal label. Two further searches followed before a generic schedule or tool error. The original trace does not identify the final malformed field. No recoverable plan was persisted for this failed attempt.

Interactive review now supplies the validated draft, checks, traveler context and candidate details. GPT can confirm it directly or replace it. An invalid replacement causes fresh validation of the original GPT draft under the same evidence and traveler constraints. Review cannot admit an invalid schedule. Format errors record the stage and safe field information without retaining provider payloads. Test cases cover confirmation, replacement, an invalid meal and malformed review. Original evaluation runs and other planners retain their existing review process.

## Rome · Live review repair on 8091

The old conversation expired after relaunch. The same family request in a new conversation produced a usable preview in 50.146 seconds from generation start. GPT confirmed its own validated schedule. Both edits independently invoked fresh authenticated research, registered options and passed review. The browser saved the original, reopened it after a refresh, saved both edits and reopened all five distinct visits with unchanged original times. This observation is separate from the failed runs.

### Original schedule before edits

| Date in January 2027 | Rome time | Stop and source returned by the application | Price |
| --- | --- | --- | --- |
| 15 | 9:00 AM – 11:30 AM | [Colosseum](https://colosseum-rome.co/official-website-of-the-colosseum) | Unknown |
| 16 | 10:30 AM – 1:30 PM | [Rome Small-Group Pizza and Gelato Cooking Class](https://www.viator.com/tours/Rome/Pizza-and-Gelato-Making-Class-in-Rome/d511-23988P4) | Unknown |
| 17 | 9:00 AM – 12:00 PM | [Roman Forum and Palatine Hill](https://www.artvisitguide.com/roman-forum-palatine-tickets-guide) | Unknown |
| 18 | Free time | No stop scheduled | — |

[Original preview](../evidence/rome-agent/itinerary.jpg) · [Initial map](../evidence/rome-agent/map.jpg) · [Budget](../evidence/rome-agent/budget.jpg)

### Changes after saving

- A request for a family lunch on the fourth day added [Trattoria Vecchia Roma](https://eatingarounditaly.com/where-to-eat-near-the-colosseum-rome) on January 18, 12:30 PM – 2:00 PM. [Lunch preview](../evidence/rome-agent/lunch.jpg)
- A request for a family-friendly art museum added [Explora - The Children's Museum of Rome](https://www.turismoroma.it/en/node/36293) on January 17, 3:00 PM – 5:00 PM. The art match is unsupported. [Museum edit](../evidence/rome-agent/museum.jpg) · [Edited map](../evidence/rome-agent/edited-map.jpg)

| Operation | GPT requests | Input tokens | Output tokens | Tavily searches | Estimated USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Intake and generation | 14 | 71,336 | 4,881 | 7 | 0.07244250 |
| Lunch edit | 5 | 20,235 | 863 | 1 | 0.01905975 |
| Museum edit | 5 | 22,389 | 958 | 1 | 0.02110275 |
| Total | 24 | 113,960 | 6,702 | 9 | 0.11260500 |

The shared interactive ledger stood at USD 0.38415540 of USD 3 with zero pending reservations and 52 of 100 local search permits used. The attached rating snapshot was available, but no confirmed prices meant no conversion demonstrated. No cost was treated as zero. The map found one of three locations initially and one of five after edits. Dates were outside the forecast window. No transfer estimate was available.

The first schedule omitted all meals and left the last day open. Eleven successful registrations represented just four distinct candidates before edits. Generic descriptions came from the Python topic template in discovery.py. It mislabeled the restaurant as a historical interest. The app confirmed the trip before fulfilling the art request. Source links are evidence returned by the planner, not independent confirmation of booking availability. This verifies review and persistence without satisfying the quality gate.

## December 15 · Proposal parsing follow-up

A separate interactive generation stopped at 32.81 seconds. After 27 tool events and nine distinct registrations the agent was composing with no tools offered. The old parser assumed every response except a single message was a tool batch. Reading a message as a function call raised KeyError in offline reproduction. The trace retains counts and error types only, so the actual response shape remains unknown.

The 8091 parser separates progress messages from the structured result, handles multiple text parts, and verifies that each function was offered on that turn. A mixed schedule and call or multiple schedules trigger bounded correction without executing the batch. Refusals remain terminal. The original proposal schema, evidence checks, review, spending and tool limits remain in place. Offline tests cover the 27-call transition with both a clear answer and an ambiguous reply followed by correction. No fresh paid run was used for this diagnosis.
