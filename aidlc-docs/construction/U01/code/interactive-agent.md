# Interactive GPT-led planner · December 15, 2026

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
