# U01 Business logic at the Step 8 checkpoint

## Module 60 · 16 December 2026

GPT-5.4 mini interprets requests, nominates options and reviews coverage on 8090. Python coordinates authenticated Tavily research within the shared 40-search limit, checks identity and supporting quotes, schedules visits, enforces commitments and calculates costs. Candidates can still be rejected. Review findings do not guarantee a suitable replacement. The Rome case documents both missed coverage and duplicate admission products. Preserve the USD 30 project ceiling and promotional coverage checks. See [gate review](gate-review.md) for current evidence and limits. Earlier sections below describe their original checkpoints.

The advisor keeps a trip draft across messages. Qwen proposes facts and advice. Python reconciles explicit changes, destination time, inclusive dates, traveler count, budget scope and restrictions. For example, a four-day trip starting January 10 ends January 13. Adding three friends to the speaker yields four travelers. The city should never become a requested stop simply because it was named.

The current demo departs from Functional Design rule 1. A spending preference can replace numerical allocations. Interests can be left undecided and lodging omitted. A traveler can specify different styles by category. Numerical group and daily amounts are retained in the draft and recalculated as party or duration changes. Review these differences against the original requirements before final approval.

The coordinator asks for source-backed candidates. The scheduler checks cited closure and service evidence where available, prevents repeated venues and allocates time to experiences and meals. A missing hour remains unverified. The demo cannot establish all travel times or guarantee a reservation. A cheaper lunch quote does not justify scheduling an expensive dinner at the same venue.

Explicit maximums exclude unpriced stops in the affected categories. Price ranges reserve the upper bound. The cost table distinguishes individuals and groups and excludes unknown amounts, lodging and transport fares. The subtotal cannot certify a whole-trip limit. See tests/api/test_advisor.py, tests/api/test_streaming.py and tests/integration/test_planning.py.

### Step 8 • Discovery and ranking

The coordinator separates interests into cultural and food topics. It reserves room for dining and targets requests separately when possible. A one-day plan with a request prioritizes it over the general search. Existing search caps apply. Qwen receives small batches alternating between activity and dining evidence. Deterministic extraction also reads listings. Both paths check names and the nearby listing text before admission. The planner rejects generic headings, street-only labels and unsupported offers, isolates price and schedule evidence and checks weekday restrictions. Search snippets may omit exceptions or contain errors. These rules cannot independently confirm identity, dates or seats.

Ranking uses the approved mode weights. The planner leaves geography and reviews unknown when it has no supporting data. It compares known prices within category and uses explicit student offers as a signal without applying an assumed discount. Request priority and mode rules precede score ordering. Different activity topics get a first pass. Lesson variants remain alternatives until a matching visit fits. Recognized aliases and themes are heuristic. The existing timetable, search provider and saved-trip boundaries remain in place.

Regression coverage lives in tests/unit/test_research.py and tests/integration/test_planning.py. The original Rome evidence replay with previously selected names admitted 25 candidates and scheduled five experiences and ten meals. The cooking school moved to Wednesday within its stated hours. Replaying prior names tests the gate and layout independently of fresh model extraction.

### Step 8 • Phase 3 and spending estimates

The scheduler distributes requests and primary visits, places meals, then considers additional visits for standard and faster trips. Relaxed pace targets one primary visit per day and 45-minute gaps. Other paces target two or three and at least 30 minutes. The existing four-visit ceiling applies. Placement compares day load, proximity, preferred start and feasible gaps against destination-local windows. Published sessions retain exact starts. Travel boundaries leave 30 minutes at either end. Existing exact-name public map cache entries and source area labels inform placement. A separation above three straight-line miles raises the gap to at least 60 minutes. No new network calls, private position storage or route-time guarantee. The search is greedy and cannot guarantee an optimal itinerary.

After validation, outlook.py groups usable prices by currency and adds separately indicated guide values. The method matches museum tables or adult ticket ranges by name and looks for meal ranges by destination, service and spending style. Conflicting ranges are skipped. A guide can support several meals and these are comparisons, not individual menu quotes. Unknowns, eligibility assumptions and proxies cannot satisfy strict caps. No assumed exchange rates. Guide data can be older than the trip and does not guarantee availability.

### Step 8 • Daily visit count correction

This supersedes the single relaxed visit target above. Relaxed and standard plans aim for two cultural visits independently of meals. Fast plans aim for three. An explicit daily count of one to four overrides the pace target and caps visits, including requested activities. Relaxed plans keep the 45-minute breaks. The planner reports missing requests and partial coverage when evidence, time or budget prevents a full day.
