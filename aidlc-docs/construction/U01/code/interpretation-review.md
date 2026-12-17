# Increment 2 · Conversation verification

December 14, 2026 · U01 Construction Step 8 · Human review open

The team authorized this correction in the attachment recorded in audit.md (commit d810956). The restart reply confirms a server operation only. No approval for Increment 3, deployment or a change in providers was given.

## What changed

The original assistant asked who was coming, asked again after a clear answer, then summarized the trip without food preferences or study abroad. In the earlier [trace](rome-chat-trace.json), even a supplied correct interpretation could be lost in the merge. This was a failure at more than one layer. The frontend sent the message. The earlier model contract asked for too much at once, and downstream checks could veto useful evidence.

- d377780 simplifies the single extraction call. Qwen3:4b sees the current message, structured state and recent turns. It can propose a question or advice without generating either on every turn. Python checks support and unresolved essentials before displaying questions. The history window is bounded. The persistent draft carries earlier facts.
- The merge considers evidence throughout the message. A supported group total can survive a missing parser match. A current correction takes priority. A missing field leaves the previous fact intact. Explicit removal, tentative alternatives and rejected suggestions have separate handling. The model cannot authorize a booking or bypass validation. Python still handles spending scope, consent to generate, arithmetic and hard constraints.
- 59fb3f2 carries food preferences separately from restrictions and must-dos. Restaurant searches, ranking, selection context, review, saved preferences and edits use them. The system checks for venue-specific evidence and reports gaps. A mention does not guarantee availability. A standalone preference change retains the draft, but can require a replan. Existing targeted edits remain separate.
- No additional inference round, model switch, scheduling redesign or new provider. Geoapify stays disabled. The transport repair remains in place.

## Before and after

| Test | Before | Corrected behavior observed |
| --- | --- | --- |
| Original Rome opening with “3 girl” | Asked who was coming | Direct summary for three people, January 10–12, 2027 |
| Multiple preferences | Summary omitted both foods and study abroad | Budget-conscious, lodging booked, museums and art, cultural immersion, cooking class, pizza, gelato and studying abroad |
| Market visit objection | Repeated group question | In the corrected replay with a question mark, stored rejection and tentative timing separately. No mandatory market visit |
| Change to four, then remove gelato and add pottery | No comparable earlier test | Count updated, pizza and cooking class retained, workshop added, gelato removed |
| “That looks good” | Original browser used a button and reported network error | Restarted service returned preview action on natural assent |

The original transcript preserves the original trailing “>”. The corrected multi-intent test uses “?”. The opening is identical. See [transcripts](interpretation-transcripts.json) for actual model JSON when available, replies, structured facts and timing. Model output is untrusted input. Compare it with the accepted facts. No private reasoning, session cookies or live draft identifiers are included.

## Verification and limits

The regression suite passed 202 tests with seed 5940, including 14 new cases. One Starlette TestClient deprecation warning remains. Tests include invalid numeric roles, supported novel descriptions, missing and partial model output, corrections, removal, follow-up validation, controlled restaurant evidence through generation, saving and reopening. This does not certify every live provider, voice device, or travel scenario.

Three independent Rome openings in the early corrected run reached summary using local Qwen. That run had 11 model turns out of 13. After further validation changes, the final isolated run had 7 model turns out of 11 and 4 unavailable. Rome recovered on fallback. The restarted service separately reported model on the exact opening. A successful summary alone does not prove model use. These small samples measure neither general accuracy nor production availability.

Lisbon retained two foods, corrected five to four, removed a tentative boat trip and addressed transit. The model also inferred an interest from a job description. Kyoto did not count rooms, age, duration or a price as travelers. It asked about an ambiguous count, then retained four people, soba and a daily USD 90 limit. Its room booking was not reliably reflected in lodging. Porto retained tiles, removed photography and kept a concert tentative, but displayed duration as context. Kyoto and Porto prompted for location clarification when zone evidence was inadequate. These are remaining role and location errors. Textual grounding cannot guarantee semantic correctness. The approximately 35-second timeout remains material. No claim of unrestricted language coverage or automatic approval.

The live review uses port 8050 forwarding to 8040. Both served the JavaScript blob 734a76c3a2e2614007eccfd0dbe7b74060e74b41. The HTML, JS, CSS, hero and both fonts matched the working tree in three checks. The backend also returned the new extraction field. Port 8052 was unavailable during verification.

## Live result and separate browser observation

The HTTP test sent the exact opener to /sample/interview through 8050. The model path returned a ready summary. “That looks good” yielded a preview action. Streaming /sample/interview/preview acknowledged immediately, reported a retry at 110.7 seconds, checked named listings, then delivered a result at 293.7 seconds. Seven Tavily attempts, seven selection attempts and seven web checks were reported. A retry and partial model fallback occurred. A subsequent browser submission showed all eight summary rows, the build and change buttons and microphone in the redesigned UI. It was left at summary to avoid a second live research charge. The generation evidence is from HTTP through the same preview, not a second browser click.

The generated draft had seven experiences and five meal entries including Forno Campo de’ Fiori with pizza evidence and Spritz, Fettuccine & Tiramisù cooking class. Gelato remained in preferences and was explicitly marked unverified. No live save. The draft still included an invalid “About This Menu” heading, a likely duplicate (“Pizzeria Ostiense 10” and “Pizzeria Ostiense”) and stray list numbering. Do not count those entries as verified restaurants. The planner reported location information for four of twelve and checked venue pages for two of twelve. Costs were incomplete. This is a successful transport and preference propagation check with material itinerary quality limitations. The roughly five-minute run leaves little margin against a 300-second planning deadline. Venue quality and performance work remain separate from the approved chatbot correction.

The previous complete bundle at 08e9cd8 verified successfully. Preserve the new local bundle alongside it. Neither contains active database backups or credentials by design. No public push. Retest fresh messages before any decision on Increment 3.
