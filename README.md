# INFO-5940-FINAL-PROJECT

Collaborators:

- Sophia Fadel — snf38
- Lauren Seidel — les292
- Mila Haffar — mh2537
- Samantha Palombo — sp2293
- Kathi Keller — kdk83
- Lauren Coates — lcc89

Coding Agent: OpenAI Codex | AI-DLC Version: v1.0.1

## Trotters · Start here

The [approved U01 scope](aidlc-docs/construction/plans/U01-scope-review.md) covers the local 8090 prototype. Use synthetic trips on a trusted laptop. Guest sessions lack verified server-side expiry and revocation. Check for repeated or missing stops, review edits before accepting, and expect some unresolved map locations.

Travelers need a realistic plan that fits the group, dates and budget without comparing dozens of search results. On 8090, GPT-5.4 mini interprets conversational changes, proposes searches, selects places and reviews the plan. Python coordinates authenticated Tavily research, checks costs and schedules, and stores accepted guest trips in SQLite. Travelers can review, edit, save and reopen a plan and inspect map matches. Check prices and sources before booking. Live runs have missed requests, repeated attractions and left pins unresolved.

Our team used Codex to build one unit, reviewed previews together and reported failures in edits, pricing and maps. We selected the coordinated guest flow for the demo and retained the local model for setup. Mandatory accounts, weather, device-based nearby discovery and recaps are outside this demo. See the [criterion review](aidlc-docs/construction/U01/code/criterion-review.md).

### Getting the right version

Use Git, Python 3.12 and a macOS Terminal. For a new checkout run the following once.

~~~sh
git clone --branch frontend/trotters-mvp-public --single-branch https://github.com/sfadel123/INFO-5940-FINAL-PROJECT.git
cd INFO-5940-FINAL-PROJECT
~~~

For offline tests and the scripted rehearsal, use the virtual environment and dependency commands below, skip the Ollama pull and stop before configuring Tavily. For the local planner install [Ollama](https://ollama.com/download), open it, pull the model as shown below and obtain a [Tavily API key](https://app.tavily.com/) before the private setup step.

Only an authorized hosted operator needs a dedicated [OpenAI project key](https://platform.openai.com/api-keys). On an unconfigured authorized machine, use the hidden prompt in `python3.12 scripts/configure_openai.py`. Check existing configuration with `python3.12 scripts/configure_openai.py --check`. Never replace the demo key for setup. A key alone cannot start the private 8090 environment.

## Formal Build and Test · 16 December 2026

The team approved U01 under the amended scope. The team [approved the formal results](aidlc-docs/construction/plans/build-and-test-results.md) and closed Construction after [Build and Test](aidlc-docs/construction/build-and-test/build-and-test-summary.md). Both local snapshots passed 522 offline tests each with 85.05% combined preferences and validation coverage. A fresh virtual environment used cached dependencies after the online attempt failed. After approval, the team confirmed that one teammate followed this README on a fresh laptop and all six ran Trotters on their own laptops.

[Build and install](aidlc-docs/construction/build-and-test/build-instructions.md) · [Run the full test suite](aidlc-docs/construction/build-and-test/unit-test-instructions.md) · [Review remaining criteria](aidlc-docs/construction/U01/code/criterion-review.md)

## Implementation overview

Start with the [workflow state](aidlc-docs/aidlc-state.md), [comparison and outstanding requirements](aidlc-docs/construction/U01/code/interactive-comparison.md) and [approved work sequence](aidlc-docs/construction/plans/U01-code-generation-plan.md). The team reviewed working previews, challenged duplicate and missing recommendations, and selected 8090 as the primary MVP foundation. The [quality follow-up](aidlc-docs/construction/U01/code/implementation-verification.md) has offline evidence for multi-stop replacements, detection of repeated visits, automatic public map lookup on 8090 and ticket estimates. A subsequent live run exposed duplicate visits, missing experiences and a failed edit. The [Module 60 review](aidlc-docs/construction/U01/code/gate-review.md) covers live London map recovery and unresolved Rome failures. The 8090 preview uses guest sessions and requires private provider configuration and existing accounting history. See the [offline checks](aidlc-docs/construction/U01/code/implementation-verification.md) for the seeded suite and coverage commands. New live verification requires approval. Generated code was approved on 16 December.

| Local port | Role | Entry point |
|---|---|---|
| 8040 | Default local Qwen3:4b planner with Python scheduling | Follow setup below. |
| 8090 | GPT-5.4 mini intake, selection and review with Python research coordination and scheduling | scripts/interactive_gpt.py without flags |
| 8091 | Experimental GPT-5.4 mini planning agent with Python tools | Same script with --agent |

For an already authorized operator on a configured Mac, the hosted command from the checkout is `PYTHONPATH=src:. python3.12 scripts/interactive_gpt.py` in the activated environment. Hosted modes require the existing private project credential, authenticated Tavily, prior accounting records, promotional coverage and a time-limited admission check. A fresh clone lacks these records. Do not create dummy ledgers or bypass checks. Use 8040 for local setup. Hosted operations can incur charges. This publication grants no live testing permission.

The earlier pilot and planned-scope sections below are historical. The [settlement record](aidlc-docs/construction/U01/code/8091-transport.md) supersedes previous interactive limits. The current preview still has duplicate, coverage and pricing defects. The formal results above supersede earlier status notes.

## Repeatable offline 8090 rehearsal

The coordinated MVP no longer requests weather. It starts public map lookups automatically. Older comparison modes retain their previous behavior. For an offline demonstration, install the development dependencies below, activate the environment and run the following from the repository root.

```bash
PYTHONPATH=src:. python3.12 tests/integration/test_8090_wire.py
```

Open [the temporary planner](http://127.0.0.1:8187/) and check for OFFLINE SIMULATION. Paste the fixture request printed by the launcher. Build the itinerary, then enter “Research and add a sculpture gallery.” Check the unsaved addition, accept and save, refresh and verify Harbor Gallery. Stop the process with Control+C. The data is temporary and the responses are scripted. The fixture simulates a map match and blocks external tiles. Never use this as evidence of live model quality. Run the automated equivalent with `PYTHONPATH=src:. python3.12 -m pytest -q tests/integration/test_8090_wire.py`.

## Current demo and setup

The demo supports typed and spoken trip planning, live source searches, itinerary previews and saved trips in a browser session. The selected guest flow does not require account verification or a profile. Review the [implementation evidence](aidlc-docs/construction/U01/code/implementation-verification.md) for limits on prices, opening hours and testing.

From the repository root on macOS, use Python 3.12 and a running local Ollama installation. These are the development setup steps. A teammate still needs to verify a fresh installation.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
ollama pull qwen3:4b
python -m pip check
python -m pytest -q --hypothesis-seed=5940 --cov=travel_planner.preferences --cov=travel_planner.validation --cov-report=term-missing --cov-fail-under=80
```

For optional local English transcription, run `python scripts/setup_voice.py` with the environment activated. This downloads a speech model and installs its local dependencies. Typing works without it.

### Private Tavily setup and local verification

Use the active checkout with Python 3.12. Each teammate should run the following once in a private Terminal with their own existing free-access credential. The installer imports an already exported `TAVILY_API_KEY` or prompts without echo. Never paste secrets into commands, chat, screenshots, tracked files or test output.

```sh
python3.12 scripts/configure_tavily.py
unset TAVILY_API_KEY TRAVEL_TAVILY_KEYLESS TRAVEL_CACHED_ONLY
python3.12 scripts/configure_tavily.py --check
./scripts/start-planner.command
```

Open [the planner](http://127.0.0.1:8040/). Ollama defaults to http://127.0.0.1:11434. The launcher uses the project environment and local demo database. Keep its Terminal running. The setup command stores plaintext in the current user's private `~/.config/trotters/tavily.key` file (0600, parent 0700), outside the checkout. Processes running as the same OS user can read it. Use a separate OS account on shared machines. Run the installer with `--replace` to rotate the stored credential. Restart existing servers after setup or rotation. To revoke access remove the local file, clear any environment override, restart processes and revoke the credential at the provider as needed.

The launching process's exported `TAVILY_API_KEY` takes priority over the file. A blank override or unsafe file fails validation. The sample .env file is documentation only. No shell profile or repository .env is automatically sourced. Changing directories, port or checkout leaves the per-user file available to updated code. A different OS user, home directory, container or CI job needs independent secure configuration.

### Live verification protocol

- Start authorized verification servers with `TRAVEL_REQUIRE_AUTHENTICATED=1 ./scripts/start-planner.command`. For isolated data, use an empty temporary working directory and the active environment's Python with `TRAVEL_REQUIRE_AUTHENTICATED=1 python -m uvicorn travel_planner.main:create_demo --factory --app-dir "$PROJECT/src" --host 127.0.0.1 --port 8067`, where PROJECT is the absolute checkout path. Use the same OS user. Changing only the port does not isolate the database.
- Inspect [search status](http://127.0.0.1:8040/sample/search-status) on the intended port. Require `authenticated` and `strict: true`. The initial `untested` result indicates local configuration only. The endpoint reports the last adapter outcome for that process. It never sends a search.
- For an authorized live credential check, run `python3.12 scripts/configure_tavily.py --verify-auth`. It checks account access via the [Tavily usage endpoint](https://docs.tavily.com/documentation/api-reference/endpoint/usage) and discards the account details. This does not establish search availability. Only when a search is specifically needed and authorized, run `python3.12 scripts/configure_tavily.py --verify` once. This sends one basic one-result query and can use allowance. The check runs in its own process. Never retry automatically or enable billing. For a live itinerary record the port, mode, attempt count, retrieval time, provider outcome and any cache use. Check `research_stats.search_mode` on that proposal. Keep secrets, request headers and raw credentials out of evidence.
- Strict verification rejects missing, keyless, simulated and cache-only clients and prevents replay during outages. A denied credential stops the search. In ordinary usage, temporary outages can reuse labeled recent sources. `TRAVEL_CACHED_ONLY=1` explicitly requests offline operation. `TRAVEL_TAVILY_KEYLESS=1` is a separate rate-limited diagnostic opt-in when no credential is present. Neither qualifies as authenticated verification. Unset both flags for normal use.
- Test suites use synthetic credentials and local transports. Never pass real credentials into tests. Use the shared application factory or the default TavilySearch constructor for live checks. Supplying a custom client overrides factory selection.

## Original vision and planned scope

The following is the design baseline. Some features are still pending as described above.

When traveling, we have found that relying on online searches, travel articles, or social media recommendations often leads individuals to popular tourist destinations rather than experiences tailored to their specific interests. Many travelers seek immersive cultural experiences that allow them to engage with local communities and explore their personal interests. These experiences could range from a local art class to a specialized museum tour or a temporary pop-up event. However, discovering these opportunities often requires extensive research and knowledge of where to look. Our team aims to address this challenge by developing an LLM-powered travel planning application that provides personalized recommendations based on an individual’s interests, preferences, and travel plans.

Our target audience consists of individuals in their 20s and 30s who want to maximize their travel experiences without the expense of hiring a travel agent or the time commitment required to conduct extensive research. These travelers are interested in discovering unique, authentic experiences beyond the destinations commonly promoted through social media and traditional travel websites. Our proposed application will help bridge this gap by identifying relevant activities and experiences that align with each traveler’s interests, allowing users to create more personalized and meaningful travel experiences. An LLM is well suited to this problem because travelers describe their interests in fuzzy, personal terms, such as "quiet places to sketch," that do not map to the filters on standard travel sites. An LLM can turn these descriptions into targeted searches, read unstructured event listings and reviews, judge how well each option fits the traveler, and revise the plan through conversation.

Our revised final-demo plan begins with real accounts and a reusable profile, followed by an adaptive typed or spoken interview. The LLM uses known preferences and relevant history, extracts several facts from one answer, skips information already supplied, clarifies ambiguity and conflicting constraints, and distinguishes lasting preferences from this trip's wishes. The traveler can correct and confirm the summary before generation. The interface and conversation stay in English; the demo supports local English dictation with text review and a typing fallback.

The agent will propose specific neighborhood and destination-language searches, then assess retrieved venue, event and local-source evidence. Python controls tools, quotas, source ownership, arithmetic and schedule checks. Discovery and verification are distinct: a search lead or popularity score does not establish that a venue is open, an event occurs on the trip dates, or a price is current. Recommendations include source links, interest-fit explanations and honest uncertainty. Search languages are chosen for relevance, without an English-only restriction; this does not mean searching every language for every trip or promising tested quality in every language.

The planned model remains Qwen3 4B (qwen3:4b via Ollama), called with the OpenAI Python client through Ollama's OpenAI-compatible API. Suitability, structured output/tool behavior and laptop performance will be tested during Construction. Qwen3 8B (qwen3:8b) on a higher-memory laptop remains the fallback. The local model call does not require a paid OpenAI API key. Python 3.12, FastAPI and Jinja2 remain the application baseline, with Tavily for discovery and the European Central Bank's documented reference data for currency conversion. ADR1–ADR7 now select SQLite behind storage interfaces, planned Gmail verification over authenticated SMTP/TLS, Leaflet/OpenStreetMap with bounded Nominatim location lookup, and Open-Meteo weather. Gmail access is planned and unconfigured; all integrations still need Construction verification. The revised design package is approved through DA1; its implementation and verification remain future Construction work.

The planned MVP covers one destination for up to ten days, solo or group travel, and optional spending limits for activities, lodging and food. It shows per-person and party totals, preserves entered currencies, and compares verified costs in USD using dated ECB rates with estimate labels. Unknown prices are flagged and excluded from verified subtotals; missing costs cannot establish full budget compliance.

With booked lodging, the itinerary uses that location. Otherwise, the app compares up to three sourced hotel options and an itinerary variant for each, from shared evidence. Travelers can choose Hidden gems, Mixed or Iconic recommendations, view an interactive map and sourced weather, and see nearby activity/venue cards that update from cached results as they move while the page is open. All discovery—including hotel variants, dining, additional nearby results and revisions—shares min(2 × trip days, 10) searches, with up to five results each. A separate baseline search returns up to ten results once and is reused. Hidden gems retains the one-baseline-attraction maximum; Mixed/Iconic use qualitative preference ranking.

Users review proposed changes before acceptance; completed, booked and locked activities are protected unless explicitly unlocked. One organizer edits; friends receive a downloaded static, read-only HTML itinerary that can share the website's visual style. It excludes private account/profile/feedback data and contains no active scripts; downloaded copies cannot be remotely revoked. Booking links/checklists and arithmetic cost splits do not make reservations or transfer money. A downloadable .ics calendar file can be imported into a calendar; the app does not connect to Google Calendar or synchronize accounts. Five-star ratings, favorites, post-trip feedback and monthly/yearly recaps support future personalization through saved context.

Saved profiles, trips with citations, favorites and feedback are private application data, kept out of Git, deletable with the account, and wiped after the final demo. Raw audio, full chat logs and location history are not retained long term. Separate anonymous team evaluation uses ten synthetic profiles across New York City, London and Paris (4/3/3), with actual team ratings; four/five stars count as approval. Local-discovery targets apply by attraction mode. The anonymous ratings export is ignored by Git and deleted after the demo.

Social-media scraping/media feeds, direct bookings/payments, friend editing, calendar synchronization, live transport-disruption monitoring, route optimization, multi-city trips, background location tracking and public/cloud deployment remain outside this MVP.

**Inception history:** Requirements/input baseline (RA1), revised stories (SA1) and workflow (WA1) are approved. ADR1–ADR7 approved the Application Design revision plan at 2026-12-09T23:32:55Z. DA1=A approved the five revised design documents and these selected-provider/export updates at 2026-12-10T18:41:59Z; UGR1=A approved the revised Units plan at 2026-12-10T18:49:43Z; UA1=A approved its three generated artifacts at 2026-12-10T19:08:08Z. Final consistency is complete and revised Inception is finished; see the [completion review and handoff](aidlc-docs/inception/plans/inception-revision-completion-review.md). Earlier approvals remain historical. Construction has not begun, and the travel planner is not yet implemented. The existing [trip-validation example](examples/trip-validation/README.md) is illustrative only; no passing test result is claimed.


Review the [vision](vision.md), [technical environment](tech-env.md), [revised requirements](aidlc-docs/inception/requirements/requirements.md), [Application Design](aidlc-docs/inception/application-design/application-design.md) and [current itemized changes](aidlc-docs/inception/plans/inception-revision-application-design-review.md). The [requirements-stage change register](aidlc-docs/inception/requirements/inception-revision-requirements-review.md) remains historical.

As for our collaboration plan, our team will meet three times a week in person. In each meeting we will go over what has been accomplished, ask any questions, and divide up any work that needs to be done. If we have any questions in between meetings, we will use a text group chat to answer them and, if necessary, hop on a quick zoom call. We plan to communicate frequently and have everyone contribute equally to the project. For shared AI-DLC Inception sessions, Sophia is the designated operator and the other members join calls to discuss answers and approvals.

### Saved-trip tools

Save a preview, then select **Load saved trips**. Expand the trip to review the printable itinerary, download HTML or an iCalendar file, record feedback, or load public venue locations and a forecast. Import the calendar file manually. Some calendar clients create duplicates on repeat imports. The nearby filter uses your location within the browser. Map positions are approximate and forecasts appear only for covered dates.

Trips saved on the updated server can be reopened in the same browser after restarting the app. Keep the browser cookie and local SQLite database. The older demo used an in-memory session and its cookie cannot reopen its trips after that server exits.

For the team’s local test evaluation, run `PYTHONPATH=src .venv/bin/python -m travel_planner.evaluation.service DATABASE OUTPUT` and pass the reviewed JSON through standard input. Provide `owner`, `trip`, `version`, `report`, `revision_count` and `link_results` in the accepted activity order. Each link result is `true` for observed load, `false` for an observed failure, or `null` when unavailable. Keep the input and output in private runtime storage. Use `--publish-pending` to retry the detached queue, `--summary` for counts and denominators, or `--clear-anonymous` to deliberately delete the detached queue and output. Cleanup preserves the saved itineraries.

For the formal team round, use the [ten-case evaluation run sheet](aidlc-docs/construction/U01/code/team-evaluation-run-sheet.md). Add `--check-links` to the evaluation command to check the saved itinerary's reviewed HTTPS sources automatically. In this mode the input omits `link_results`. Sites that block automated HEAD requests are reported as unavailable. The check measures link availability.


## Conversational planning in the demo

Describe a trip in your own words. You can change the dates, party, interests, requested stops or spending preferences in the same chat. Review the summary and reply “Build it” or choose **Confirm and build itinerary** to start live searches. After a preview, send a change and confirm again to generate a new proposal. An accepted itinerary stays separate. Start a new conversation for an unrelated trip.

The local Qwen model receives the structured draft and up to eight recent exchanges. It proposes changes and a short response. Python checks the evidence, handles common phrases if extraction fails, keeps settled details across turns and asks about consequential gaps or conflicts. A draft belongs to one browser session and expires after 30 minutes of inactivity. Trip context such as an anniversary guides this draft only. The model's suggestions are general planning advice. Venue selection still goes through source and scheduling checks.

Dates are inclusive. One destination, a local time zone, 1–10 days, 1–12 people and a spending direction are enough to build. A mixed itinerary is available when interests are undecided. Lodging is omitted unless requested. A traveler who wants a place to stay can compare lodging suggestions separately.

### Spending and estimates

Budget-conscious, moderate, high and flexible preferences guide searches and rank available local options. Category preferences can differ. No dollar amounts are assigned to these styles. Numerical amounts default to the trip unless stated per day. Clarify an ambiguous group amount before building. Original amounts and scope stay in the draft so changes to group size and dates recalculate per-person limits.

The preview shows priced stops for each person and the group. Ranges use the upper end for limit checks. Explicit maximums exclude unknown prices in the affected categories. Unknown costs are counted separately and partial totals cannot establish the final cost of the trip. Lodging and transportation fares are outside the scheduled-stop subtotal. A listing is not a booking or a guarantee of price or opening hours.

Run `python -m pytest -q` in the project environment. The tests in `tests/api/test_advisor.py` use controlled responses for scope corrections, discovery, mixed spending, strict limits, missing prices and changes after a preview.

When the draft is ready, the planner summarizes it in the conversation. Ask for changes to receive a revised summary. Scroll up to compare versions. Only the latest draft can be confirmed.

### Rebuilding a preview during a search outage

Set `TRAVEL_CACHED_ONLY=1` before starting the demo to disable new venue searches during preview generation. Only destinations with a matching live preview from the same browser session in the last 24 hours can be rebuilt. The planner checks the schedule against previously collected evidence. Check hours and prices before booking. Unset the flag and restart to resume live searches.

For a private live demo, start with `TRAVEL_CACHED_ONLY=0` and the authenticated Tavily configuration above. An API key takes precedence over keyless mode. If Tavily returns HTTP 429 with a delay in seconds, the running planner pauses requests to that provider until the delay expires. When no usable delay is supplied, it waits one minute. During a provider outage the planner can reuse the same browser’s matching sources less than a day old, labeled with their retrieval date. Retry the preview after the displayed cooldown. Keep credentials out of chat, shell history and Git.

### How the planner chooses stops

The planner searches for general sights, specific requests, interests and meals separately as the trip search allowance permits. It checks names and local evidence before ranking suggestions. It favors different topics before repeating similar experiences. A requested lesson is a suggested visit. Check its actual start time and availability with the provider. Hours are drawn from search excerpts, and unknown prices stay outside priced totals.

### Reading a trip preview

The spending table counts covered stops. It combines listed amounts with separately labeled guide estimates for named attractions and comparable meals in the destination. Open a stop’s price source to check the evidence. Currency groups stay separate when conversion is unavailable. A subtotal excludes unpriced stops, accommodation and fares. Only the existing budget checks determine compliance.

Mention a local arrival or departure time in chat, for example “We arrive at 2 pm and leave at 16:30.” The planner leaves at least 30 minutes around those times. Allow additional time for transfers. It compares available starts, opens space for meals and uses matching areas or cached public locations when available. Confirm routes, booking times and opening exceptions before traveling.

Relaxed and standard trips aim for two activities per day plus meals. Relaxed trips leave at least 45 minutes between stops. Ask for “one activity per day” or “three visits each day” to change the count independently of pace. Available sources, hours, budget and travel boundaries can reduce coverage.

### Stop descriptions and photos

Previews and saved trips share the same introduction under each stop title. Exact matches use city and venue aliases in `application/stop_info.py`. The initial collection covers selected Rome landmarks. Other stops use activity or dining examples labeled “Example photo”. The planner can give a general tip when it lacks specific details. These summaries do not affect validation, scheduling or prices.

To expand coverage, add a licensed JPEG under `src/travel_planner/static`, record its creator, license and Commons source in `photos.json`, and register the city, aliases and description. Check that unrelated venues with similar names still show examples. No external photo requests are needed during planning.

For a local Mac demo, run `scripts/start-planner.command` from the project. Keep that Terminal window open. It defaults to port 8040 and uses the project virtual environment. It checks the shared per-user configuration before starting live discovery. Keyless access requires explicit opt-in. An optional local file at `.runtime/preview-directory` can specify the existing preview working directory containing the saved demo database. This path stays local.

## December 15, 2026 · Optional inference pilot

Qwen via Ollama remains the default. No OpenAI key is required. The offline comparison uses two simulated SDK transports. With project dependencies installed, run `PYTHONPATH=src python3.12 scripts/compare_inference.py` from this checkout. Only reviewed local fixtures are eligible. Missing snapshots are reported without fetching replacements. Timing and token totals from this command are synthetic.

The browser rejects hosted settings. Leave `TRAVEL_INFERENCE_PROVIDER=local`, `TRAVEL_HOSTED_ENABLED=0` and `TRAVEL_HOSTED_LIVE_TEST=0`. Never paste credentials into chat, commits or browser code. [Offline verification and live prerequisites](aidlc-docs/construction/U01/code/inference-verification.md).

[Amended design](aidlc-docs/construction/U01/nfr-design/hosted-inference.md) · [U01 offline implementation plan](aidlc-docs/construction/plans/U01-code-generation-plan.md#step-8-amendment)


## 8090 scope decision · 16 December 2026

The [approved scope](aidlc-docs/inception/requirements/requirements.md#8090-scope-decision--16-december-2026) and [story amendments](aidlc-docs/inception/user-stories/stories.md#8090-scope-decision--16-december-2026) supersede older demo plans for 8090. The local guest journey prioritizes reliable conversation, researched visits and dining, maps, budgets, edits and saved trips. Mandatory email onboarding, multiple hotel-specific itineraries, device-based nearby discovery, recaps and weather are outside this MVP.

The historical module 48 run exposed party-count, duplicate, missing experience and edit failures. The [implementation plan](aidlc-docs/construction/plans/U01-code-generation-plan.md#8090-scope-decision--16-december-2026) records subsequent work. See the formal results above. The [prior review](reports/8090-decision-review.md) describes the earlier build. Its search-policy concern was resolved by the existing 8090 amendment.

### 8090 coordinated MVP verification

The U01 P1–P3 increment uses structured GPT decisions for conversation, research terms, nominations, edits and review. Python checks evidence, feasibility, costs, ownership and explicit application of edits. The approved project ceiling and provider prerequisites still apply.

For an isolated rehearsal with the test dependencies installed, run `PYTHONPATH=src:. python3.12 tests/integration/test_8090_wire.py` from the repository root. Open the printed loopback URL on port 8187 and check for OFFLINE SIMULATION. Use the printed fixture request. This test isolates guest cookies and temporary storage, blocks network connections from the server and supplies simulated provider responses. Stop it with Control+C. See [implementation evidence](aidlc-docs/construction/U01/code/implementation-verification.md) for verification limits.
