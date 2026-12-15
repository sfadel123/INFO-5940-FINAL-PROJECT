# Tavily configuration and evidence review, December 15, 2026

U01 Step 8 remains open. This correction covers search configuration only. No itinerary generation, new provider, paid option or change to the discovery allowance.

## What happened

The previous launcher exported an existing key or read one using a hidden, session-only prompt before replacing itself with Uvicorn. It did not persist input. A sibling Terminal or a separately launched test does not inherit that process's environment. A parent shell export can survive a restart from that shell. The factory read TAVILY_API_KEY from the process and honored a keyless opt-in only when no key was supplied. It did not switch a rejected authenticated request to keyless. The old transport independently defaulted to keyless if instantiated without a key. Injecting that transport bypassed factory configuration entirely. The README also illustrated keyless setup.

The working tree moved into Trotters-Local.nosync/working. Neither examined checkout had a local .env credential file and neither factory automatically read one. Relocation can change the selected launcher, shell and working directory. There is no evidence it deleted a persisted credential.

| Run | Evidence and limits |
| --- | --- |
| Current 8040 before restart | HTTP 200, working directory confirmed. Old build has no status route. Current authentication unknown. A successful homepage proves no provider access. |
| 8050 | Offline during inspection. [Prior bridge](rome-chat-review.md) forwarded API requests to 8040 with a separate browser cookie. Those requests used the backend's configuration. A standalone server on this port has its own process. |
| Rome on 8040, Amsterdam reruns, Split restaurant diagnostic | Recorded authenticated in [Rome](preview-workflow.md), [Amsterdam](amsterdam-quality.md) and [Split](split-research.md). These are historical reports. No retroactive proof for other runs. |
| Louvre, Tromsø 8064 | Keyless by [environment record](environment-verification.md) and [review](tromso-review.md). |
| Tromsø 8065 and 8067 | Both test harnesses passed TraceSearch() with no key to the old constructor. Keyless even if a parent had a key. The [repeat](tromso-repeat.md) also included a distinct cached replay. |

## Effect on earlier conclusions

The 8067 keyless HTTP 429 blocked initial discovery. Cached replay reused saved evidence and venue selections. The fresh retry made nine search attempts. Results and snippet completeness can vary across runs. No matched experiment establishes different search quality by authentication mode. Authenticated accounts can also hit quotas. A 429 alone cannot identify the mode.

The verified NOK parser rejection, restrictions on starting prices, truncated model input, repeated venue identities already in stored output, and public map name and address checks are independent defects. Authentication cannot restore a discarded quote, verify an ambiguous rate or change the geocoder. Reassess coverage with authenticated retrieval before drawing new conclusions about ranking or model quality.

## Implementation and checks

See [team setup](../../../../README.md#private-tavily-setup-and-local-verification). A user-owned file outside Git supplies updated local processes across directories and restarts. The explicit environment override wins. Blank and insecure configuration fails validation. The transport now requires an explicit keyless choice or a credential. The factory reports configured mode separately from the last request result. Strict live runs reject keyless, cached and unrelated clients, stop on provider errors and bypass saved fallback. Ordinary preview retains labeled recent fallback on temporary outages. Access denial stops discovery. New research records distinguish authenticated, injected, cached and keyless sources.

The suite passed 256 tests with one Starlette warning. Synthetic process checks started port 8067 twice and 8068 in a separate directory, all in authenticated configuration with an untested request outcome. This tests restart and storage behavior only. The application neither records the key nor exposes it through the status route. The setup file is plaintext protected by operating-system permissions. Do not use a shared OS account for independent credentials.

## Private setup follow-up

After the user saved the credential, the shared loader selected the private file. Two successive strict Uvicorn starts on 8067 and an independent 8068 launch in a separate working directory all reported authenticated mode. All three reported an untested search result, as expected without a search in those processes. The test servers were then stopped.

One basic, one-result authenticated search attempt reached its 15-second client timeout. No response confirmed search completion or credit use. There was no automatic retry or keyless attempt. A separate authenticated GET to Tavily's [usage endpoint](https://docs.tavily.com/documentation/api-reference/endpoint/usage) returned HTTP 200 with the expected account and key fields. Only the status and schema check were reported. This verifies acceptance of the saved credential. Search completion remains unconfirmed.

The CLI now supports --verify-auth for separate account checks, with synthetic transport coverage for successful, malformed and keyless cases. The optional --verify search check now uses the application's 30-second ceiling. No further provider requests were made for these tests. The regression suite passed 258 tests with one Starlette deprecation warning.


## Primary server restart

On December 15 the restarted 8040 process served the homepage and /sample/search-status with HTTP 200. The status reported authenticated mode, strict enabled and an untested last result. The private configuration check passed. Port 8050 remained offline. This check made no external requests. The earlier successful account verification and timed-out search remain separate results. No live itinerary was generated.
