# Tromsø conversation and generation evidence

December 15, 2026 · U01 Step 8 · Increments 2–5 corrective work. No acceptance or stage change.

## Reproduction

> Family of 5 going to Tromso norway from feb 12–15. We want to do cultural activities and are interested in the aurora and reindeer. Our budget is 10–15k. We don't have our lodging booked.

The next reply was “The whole group.” The attached 12.56.40 screenshot and the original 8040 HTTP replay both showed USD 2.00 per person, already booked and “are interested”. “The accomodation isn't booked” and “I want to make changes” both produced the same stale-summary response. Experience placement varied between runs.

## Trace and correction

- The composer posts the turn to /sample/interview. Deterministic review_action handles standalone consent and pauses. A complete labeled category split also bypasses extraction. The two failed corrections went through the model path. Qwen received the latest text, known details, recent turns and prior reply. Separate instrumentation of the same pre-change model adapter returned party_size 5, budget_quote 10–15k and lodging_booked false. That run proposed an invalid zone, Europe/ Oslo. The original 8040 replay resolved Europe/Oslo. These are separate observations and the original screenshot does not contain a raw model log.
- InterviewFacts validates fields separately. The previous spending parser ignored the complete quote and matched 10 beside the budget cue. It lost the suffix and second endpoint, defaulted to USD and divided 10 by 5. The previous booking check recognized “have … lodging” inside a negative sentence before using the model flag. The activity extractor split on “and” before stopping at “in”, leaving a verb fragment. The misspelled stay noun failed the old evidence check.
- When the merge changed no visible rows, review_summary suppressed the duplicate card. respond substituted the stale response. JavaScript rendered what it received. The server also used those normalized facts for generation, so this error could suppress lodging search and distort budget checks. No intentionally incorrect preview was saved.
- The same model call now asks for contextual intent, scope, verbatim evidence, stay status and retractions. Python validates amounts and bounds from user text, checks evidence and recomputes the party equivalent. The model can still propose inaccurate fields. One patched trace even put the budget in party_quote. Python retained five from the explicit family count. Deterministic fallbacks, destination normalization and experience synonyms remain. Open-ended language coverage is not established.

## Browser and storage evidence

1. Isolated Uvicorn 8064, actual local Qwen3 4B and keyless Tavily. After scope clarification the summary showed Tromsø, Norway, February 12–15, 2027, four days and three nights, family of five, 10,000–15,000 group and 2,000–3,000 per person. Currency was pending. Accommodation needed, local culture and traditions, Northern Lights viewing and reindeer experiences were separate. The typo elicited a hotel or apartment question and the edit request elicited “Of course! What would you like to change?”
2. “Actually, make it six people and increase our budget to $18,000.” preserved the other fields. Make changes focused Message trotters. A budget question returned USD 18,000 group and USD 3,000 each. “Go ahead” triggered the stream. The first run took 241.33 seconds. It found no lodging leads and missed both experiences despite relevant search results. It also admitted generic headings and restaurant aliases. Saved and reopened in the isolated database. Four people plus independent lodging yielded USD 4,500 each and Arranging independently.
3. Corrected experience matching, evidence boundaries, tour timing, duplicate names and stay search. On 8065 reopened the six-person save and explicitly specified “Actually make it five people. Our budget is USD 10–15k for the whole group. The accomodation isn't booked.” Confirmed in chat. USD was a test choice. The actual live_venues input and saved preferences agreed on the following data, with normalized field names shown below.

```json
{
  "destination": "Tromsø, Norway",
  "dates": ["2027-02-12", "2027-02-15"],
  "people": 5,
  "currency": "USD",
  "budget_specs": {"overall": {"minimum": "10000", "amount": "15000", "basis": "group", "daily": false, "strict": false}},
  "overall_per_person": "3000",
  "lodging_status": "needed",
  "requests": ["aurora", "reindeer"],
  "interests": ["local culture", "traditions"]
}
```

4. Live Tavily queries included hotel family rooms for five travelers with both dates, aurora and reindeer operator searches, local culture and restaurants. Nine search attempts, seven model selections, eight web checks, 185.67 seconds. The ten-stop draft included Long Reindeer Sledding and Sámi Culture on February 12 from 10 AM to 2 PM and a Northern Lights tour on February 13 from 5 to 10 PM. The latter is a planning window. Quality Hotel Saga and Enter Skansen Hotel were search leads. No booking, availability, complete costs, verified hours or aurora sighting is implied. The budget tab preserved both endpoints. Saved, refreshed and confirmed both visits. An unsaved post-refresh change to four travelers and an apartment produced USD 2,500–3,750 each. Both saved versions remained intact.
5. The second run repeated Troll Museum with a city prefix. The final identity correction removed that duplicate in a replay of those sources, retaining both requested tours and nine stops. The stored ten-stop test itinerary was left untouched. No third full live run. After the user restart, port 8040 served version 39, both April and May Rome trips remained visible and the exact opening and scope reply reproduced the corrected card. Left the new test draft at currency clarification. The live generated test trips were isolated from the user's database.

## Verification limits

aadefb2 implementation and f99a741 property coverage. Python 3.12, pytest --hypothesis-seed=5940, 246 passed with one Starlette test-client deprecation warning. Two older expectations were updated for the requested heading and explicit currency clarification. Coverage includes malformed and mixed inputs, scope, daily limits, polarity, revisions, persisted original range and a generated range round-trip property. No broad language guarantee, new microphone recording, live email, map acceptance or full price coverage. Active generation remains single-flight with Stop and retry. Public code and test snapshot 4997d72 matches the working source and tests without new private records. Bundle verified. GitHub write credentials unavailable. No publication or approval claimed.
