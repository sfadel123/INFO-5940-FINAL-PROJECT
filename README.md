# INFO-5940-FINAL-PROJECT

Collaborators:

- Sophia Fadel — snf38
- Lauren Seidel — les292
- Mila Haffar — mh2537
- Samantha Palombo — sp2293
- Kathi Keller — kdk83
- Lauren Coates — lcc89

Coding Agent: OpenAI Codex | AI-DLC Version: v1.0.1

## Current demo and setup

Construction is in progress. The demo supports typed and spoken trip planning, live source searches, itinerary previews and saved trips in a browser session. Verified accounts and reusable profiles are still planned. Prices and hours can be incomplete. Formal testing remains open.

From the repository root on macOS, use Python 3.12 and a running local Ollama installation. These are the development setup steps. A teammate still needs to verify a fresh installation.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
ollama pull qwen3:4b
python -m pytest -q --hypothesis-seed=5940
```

For optional local English transcription, run `python scripts/setup_voice.py` with the environment activated. This downloads a speech model and installs its local dependencies. Typing works without it.

For live searches, configure TAVILY_API_KEY privately in the shell or enable rate-limited keyless access as shown below. Never commit credentials. Ollama defaults to http://127.0.0.1:11434. The app reads environment variables from its launching shell.

```sh
export TRAVEL_TAVILY_KEYLESS=1
export TRAVEL_APP_PORT=8023
python -m uvicorn travel_planner.main:create_demo --factory --app-dir src --host 127.0.0.1 --port "$TRAVEL_APP_PORT"
```

Open [the local planner](http://127.0.0.1:8023/). When the advisor asks whether to build, reply “That looks good” or select **Confirm and build itinerary**. Say “Build it” to start directly from a ready summary. A separate action saves it. The demo database lives under .runtime/demo. To use another port, change TRAVEL_APP_PORT and the browser URL together.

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

For the formal team round, use the team evaluation run sheet. Add `--check-links` to the evaluation command to check the saved itinerary's reviewed HTTPS sources automatically. In this mode the input omits `link_results`. Sites that block automated HEAD requests are reported as unavailable. The check measures link availability.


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

For a private live demo, start with `TRAVEL_CACHED_ONLY=0` and an authenticated Tavily key supplied at runtime. An API key takes precedence over keyless mode. If Tavily returns HTTP 429 with a delay in seconds, the running planner pauses requests to that provider until the delay expires. When no usable delay is supplied, it waits one minute. During a provider outage the planner can reuse the same browser’s matching sources less than a day old, labeled with their retrieval date. Retry the preview after the displayed cooldown. Keep credentials out of chat, shell history and Git.

### How the planner chooses stops

The planner searches for general sights, specific requests, interests and meals separately as the trip search allowance permits. It checks names and local evidence before ranking suggestions. It favors different topics before repeating similar experiences. A requested lesson is a suggested visit. Check its actual start time and availability with the provider. Hours are drawn from search excerpts, and unknown prices stay outside priced totals.

### Reading a trip preview

The spending table counts covered stops. It combines listed amounts with separately labeled guide estimates for named attractions and comparable meals in the destination. Open a stop’s price source to check the evidence. Currency groups stay separate when conversion is unavailable. A subtotal excludes unpriced stops, accommodation and fares. Only the existing budget checks determine compliance.

Mention a local arrival or departure time in chat, for example “We arrive at 2 pm and leave at 16:30.” The planner leaves at least 30 minutes around those times. Allow additional time for transfers. It compares available starts, opens space for meals and uses matching areas or cached public locations when available. Confirm routes, booking times and opening exceptions before traveling.

Relaxed and standard trips aim for two activities per day plus meals. Relaxed trips leave at least 45 minutes between stops. Ask for “one activity per day” or “three visits each day” to change the count independently of pace. Available sources, hours, budget and travel boundaries can reduce coverage.

### Stop descriptions and photos

Previews and saved trips share the same introduction under each stop title. Exact matches use city and venue aliases in `application/stop_info.py`. The initial collection covers selected Rome landmarks. Other stops use activity or dining examples labeled “Example photo”. The planner can give a general tip when it lacks specific details. These summaries do not affect validation, scheduling or prices.

To expand coverage, add a licensed JPEG under `src/travel_planner/static`, record its creator, license and Commons source in `photos.json`, and register the city, aliases and description. Check that unrelated venues with similar names still show examples. No external photo requests are needed during planning.

For a local Mac demo, run `scripts/start-planner.command` from the project. Keep that Terminal window open. It defaults to port 8040 and uses the project virtual environment. It uses an exported TAVILY_API_KEY or prompts privately for the session. Keyless access requires explicit opt-in. An optional local file at `.runtime/preview-directory` can specify the existing preview working directory containing the saved demo database. This path stays local.
