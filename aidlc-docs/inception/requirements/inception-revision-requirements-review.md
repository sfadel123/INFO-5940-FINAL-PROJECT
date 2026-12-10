# Inception Revision — Requirements Review Package

Status: Revised requirements/input package approved via RA1=A at 2026-12-09T21:58:03Z. User Stories revision planning authorized; Construction remains on hold.

## 1. Review documents and scope

- [Revised requirements](requirements.md): FR-01–FR-29, NFR-01–NFR-06, acceptance journeys and DEF-01–DEF-15.
- [README](../../../README.md), [vision](../../../vision.md), [technical environment](../../../tech-env.md): synchronized input drafts.
- [Answer review](inception-revision-answer-review.md): actual RC/RF/RV interpretation.
- [Revision plan](../plans/inception-revision-plan.md), [state](../../aidlc-state.md), [audit](../../audit.md): progress, original text, changed artifacts and approval boundary.
- [Approval response file](inception-revision-requirements-approval-questions.md): RA1=A received and recorded; exact answer preserved.

This package modifies planned behavior through the authorized Inception revision, before implementation. The previous requirements/input content is preserved in Git history and verbatim pre-change audit snapshots; original answers and approvals are not rewritten. Existing stories/design/units remain historical and unchanged pending their own revision gates.

## 2. All product-document changes

### README.md

1. Preserve all six collaborators/NetIDs, coding agent/version, the original problem/audience rationale and meeting/collaboration plan.
2. Replace the old short intake narrative with profile-driven adaptive conversation, conflict clarification, confirmation, English turn-taking voice and text fallback (P01–P04; RC3/4; RF2/4; RV1/2).
3. Explain targeted neighborhood/local-language discovery, separate evidence verification and Python-enforced boundaries (P08/P09; RF1/5; RV2).
4. Retain planned qwen3:4b/Ollama/OpenAI client and qwen3:8b fallback as unverified, plus Python/Tavily/ECB; identify new unselected supporting technologies (RC2/3/9).
5. Replace five-day solo/activity-only scope with ten-day solo/group trips, per-person activity/lodging/food budgets, party totals and up to three hotel/itinerary alternatives (RC2/5; RF7).
6. Add modes, map, weather, cached near-me behavior and shared search allowance; preserve separate baseline and honest uncertainty (RC6/9/13; RF1/6/8).
7. Replace thumbs-only replacement with confirmed changes, protected items, five stars, favorites/free feedback and history/recap (RC7/12; RF3).
8. Add organizer-only/read-only sharing, booking checklist/arithmetic splits and calendar-file export; record transaction/social/sync exclusions (RC8/10/11).
9. Add durable-data/deletion boundaries, anonymous revised KPI interpretation and actual team evaluation (RF3/8; RC12).
10. Add honest current status, review links and final-README setup/test obligations; do not invent runnable app commands or test success.

### vision.md

1. Revise executive summary/status to the selected profile/interview, group/mode and confirmation scope; preserve the original business-context/audience text and persona table.
2. Update success measurement from thumbs to four/five-star approval; retain revision/source targets, use Hidden-gems-only local target, report other mode proportions, and distinguish final itineraries from hotel alternatives (RC12; RF7/8).
3. Move saved profiles/history, voice, groups, hotel alternatives, maps, calendar-file export and recaps into final-demo scope, subject to specific exclusions (RC2–RC13).
4. Specify required/optional profile fields, correctable inferences, adaptive interview and retained optional clarification bound (RF2; P01/P03; original Q2).
5. Specify English interface/chat/voice with speech fallback and relevant multilingual search (RV1/2).
6. Replace trip/budget conventions with ten days, party constraints, per-person category budgets, honest quote units and retained ECB policy (RC5; RF7).
7. Add discovery/verification source roles, freshness, seven-factor heuristic and mode-sensitive locality rules; retain grounded-event/sparse-result safeguards (P08/P09; RF8).
8. Apply the shared quota across retained discovery features/variants and deliberate nearby requests; movement uses cached results (RC13; RF1/7).
9. Extend scheduling to known arrival/departure and fixed bookings; preserve local time, activity window, 30-minute buffers and no route guarantees.
10. Add map, sourced weather/Celsius/Fahrenheit, non-social nearby behavior and fallback boundaries (RC8/9; RF1/6).
11. Add preview/confirm revisions and current-versus-future profile edits; preserve protected/unaffected content (RC7).
12. Add sharing/checklist/calendar-file scope and five-star/favorite/free-text/history/recap behavior (RC10–12; RF3).
13. Replace memory-only/no-account privacy with selected durable data, owner/source checks, account deletion and final-demo wipe; keep temporary sessions and anonymous metrics separate (RC3; RF3).
14. Replace obsolete out-of-scope/open-question statements with current exclusions and explicit later design/verification tasks. Record social/transactions/sync/disruptions/relaxed limits as future rather than implementing them.

### tech-env.md

1. Update project summary and milestone status to current revision; retain local Python/pip/venv baseline. Browser JavaScript description now covers voice/maps/location rather than only simple form submission.
2. Retain existing libraries/exclusions and model/runtime addresses; broaden Tavily's description to retained discovery categories.
3. Identify planned email, storage, map/weather and browser speech needs without selecting providers, buying access or claiming integration. Preserve ECB source/policy.
4. Replace stale nine-component sufficiency with a modular baseline requiring later design/units reconciliation; describe new responsibilities and the intended full user flow.
5. Retain API/schema conventions and request/replay/progress approach; carry old operation limits pending explicit design review for the larger workload.
6. Replace five-day/solo/activity-only rules with party/category/ten-day rules, quote-unit treatment, hotel variants and arrival/booked constraints.
7. Retain ECB arithmetic/freshness and scheduling constraints; add changed-trip invalidation as a design task rather than resetting quotas or repricing silently.
8. Add shared discovery accounting, mode-specific baseline/locality, relevant search languages, source verification/freshness and scoring boundaries.
9. Replace no-account/no-database/session-only statements with durable selected data, real verification, authentication/owner checks, temporary sessions and persistent quota/provenance requirements.
10. Add voice, map/weather/nearby behavior, confirmation, feedback/history, sharing/calendar-file and anonymous evaluation conventions.
11. Expand project privacy/security requirements for credentials, account access, durable data/deletion, external audio processing, sharing and evidence fetches; retain extension opt-outs and existing safeguards.
12. Expand future tests for actual selected features, responsive/voice fallback, deletion/ownership, category prices and mode metrics; retain coverage, partial PBT and meaningful live checks/fresh-laptop setup obligations.
13. Preserve all three section-8 Python blocks exactly and all example files unchanged. Only clarify the surrounding prose that the sample does not implement the new ten-day limit.
14. Update section 9 to the current review/Construction boundary; no new dependency, application code or setup is introduced.

### requirements.md

Preserve FR-01–FR-19 identifiers while revising their affected meaning; add FR-20–FR-29. No old story/design mapping is silently treated as updated.

| Requirement | Change and source |
| --- | --- |
| FR-01 | Ten-day party scope, additional trip constraints and distinction between new live trips and saved history; P05/RC2 |
| FR-02 | Adaptive profile/history-based intake, multiple facts, conflict resolution and correctable inference; P01/RC3/RF2 |
| FR-03 | Shared discovery allowance for all retained discovery features and variants; RC13/RF1/RF7/RV2 |
| FR-04 | Baseline reused for variants/revisions; persistent trip association and invalidation follow-through; RF7/RC7 |
| FR-05 | Hidden/Mixed/Iconic rules and evidence; RC6/RF8 |
| FR-06 | Authenticated owner/trip/source grounding and stored provenance; RC3/RF3 |
| FR-07 | Party/category presentation, differentiated dining/lodging, honest sparse results; RC5/RF7 |
| FR-08 | Arrival/departure/fixed bookings and lodging context, retaining activity constraints; P05/P07/RC7 |
| FR-09 | Event occurrence and claim-specific freshness; P08/P09/Q6 |
| FR-10 | Per-person activity/lodging/food budgets, party totals and honest quote units; RC5 |
| FR-11 | Retain ECB policy; apply to variants/categories with explicit snapshot handling; AD4–AD6/RC5 |
| FR-12 | Stars/favorites/free feedback, no automatic changes/training; RC12/RF3 |
| FR-13 | Preview/confirm broader changes and explicit protection; RC7 |
| FR-14 | Current/future profile edits and saved new-trip history; RC3/7 |
| FR-15 | Retained bounded retries/limits and new provider fallbacks; RF1/4/6/RV1 |
| FR-16 | Temporary sessions plus durable owner-authorized data, deletion and persistent quota; RF3 |
| FR-17 | Responsive accessible English UI and tested voice coverage; RC9/RV1/2 |
| FR-18 | Updated fixtures, stars, separate product feedback and minimal derived mode/local fields; RC12/RF3/8 |
| FR-19 | Mode-aware local metrics, star approval, final-only variants and actual results; RF7/8/RC12 |
| FR-20 | Real verified accounts and required/optional profile data; RC3/RF2/3 |
| FR-21 | English turn-taking speech, notice/controls/text fallback; RC4/RF4/RV1/2 |
| FR-22 | Lodging/dining and up to three hotel-based variants; P06/P07/RF7 |
| FR-23 | Map/geographic presentation and non-guaranteed routes; P11 |
| FR-24 | Cached movement-based non-social near-me and manual fallback; RC8/9/RF1 |
| FR-25 | One organizer, read-only sharing, booking checklist and arithmetic splits; RC11 |
| FR-26 | Calendar-file download/import without account synchronization; RC10 |
| FR-27 | History/context personalization, favorites and honest recaps; P04/P16/P17/RF3 |
| FR-28 | Deliberate sources, neighborhood/language queries, verification and seven-factor ranking; P08/P09/RV2 |
| FR-29 | Sourced weather/Celsius/Fahrenheit and unavailable fallback; RF6 |

NFR-01–06 retain model/local deployment, dependency discipline, meaningful testing, partial PBT and honest bounds while expanding account/privacy/accessibility/provider and test responsibilities. Intent analysis is Comprehensive because scope now affects most journeys and data boundaries. Acceptance journeys and DEF-01–15 explicitly assign remaining design/verification work without claiming completion.

## 3. Derived interpretations reviewed in RA1

These derived requirements were presented in the review and approved in RA1. They are not retroactively attributed to earlier RC/RF/RV answers:

- Explicit lock controls are independent of five-star feedback. Rating alone neither replaces nor locks an activity. This reconciles RC7 protection with RC12's replacement of thumbs.
- Add only anonymous attraction mode and local count (plus anonymous activity indices as needed) to compute RF8's selected mode-specific KPIs. Private profiles/free text remain excluded.
- Retain the existing three optional clarification turns and old operational bounds because the team did not replace their numbers. Reassess feasibility at design; do not silently expand them.
- Apply known arrival/departure/bookings to schedule feasibility while keeping overnight lodging separate from daytime activities. Missing optional facts are unknown; a conflict needs confirmation.
- Durable trips must retain authoritative provenance and consumed quota after restart; temporary sessions still expire. Detailed storage/authentication choices remain deferred.
- Changed destination/duration/currency needs a consistent invalidation policy at design; it cannot reuse incorrect evidence or reset allowance silently.
- Real email verification requires a working implementation later; a mocked demo cannot be described as real.

## 4. Meeting-note coverage

| Proposal group | Disposition in this draft |
| --- | --- |
| P01 Adaptive interview | FR-02 |
| P02 Voice | FR-21 |
| P03 Profile/accounts | FR-20/14 |
| P04 Saved personalization | FR-16/27 |
| P05 Ten-day/group trip | FR-01/08 |
| P06 Category budgets | FR-10/11/25 |
| P07 Lodging alternatives | FR-22 |
| P08 Search/verification | FR-03/06/09/28 |
| P09 Scoring/freshness | FR-09/28/29 |
| P10 Social media | Future per RC8=C |
| P11 Map | FR-23 |
| P12 Near-me | FR-24, non-social per RC8/RF1 |
| P13 Dynamic changes | FR-13/14 |
| P14 Booking/sharing | FR-25, no direct transactions/friend editing per RC11 |
| P15 Calendar | FR-26, file only per RC10 |
| P16 Ratings/feedback | FR-12/18/19/27 |
| P17 Recap | FR-27 |
| P18 Presentation | English FR-17/21; multilingual discovery FR-28; currency FR-11; temperature FR-29 |

## 5. Assignment and instructor feedback

The preference-interview explanation now distinguishes a reusable profile survey from adaptive LLM questions, including voice and multi-fact/clarification examples. The local-information strategy names source roles, targeted local-language/neighborhood discovery, separate verification, freshness, evidence and scoring limits.

The final assignment's shared workflow, code-location, real Build/Test results, carry-back consistency, full README and fresh-laptop verification remain explicit future deliverables. This draft does not satisfy the final rubric by itself: the product, integration tests, completed Construction record, video and peer evaluations still need actual work. No predicted grade or working-demo claim is made.

## 6. Validation and preservation

Document checks cover Markdown parsing/fences/tables, requirement IDs and references, local links, all 18 proposal groups, consistent search/date/budget/mode/data/language boundaries, literal answer visibility, unchanged example code and protected files. These checks are recorded with their actual results in audit.md; they are not application tests.

Retain original Q/C/D/AD/story/units answers, raw R1/RC/RF/RV answer text and historical approval records. Preserve the six names/NetIDs, original problem/business/audience prose and collaboration commitments. Do not modify rules, examples, .gitignore, stories, design or unit artifacts in this requirements stage.

Security/Resiliency remain disabled and skipped; partial PBT requirements are captured. requirements.md lists each PBT rule's applicability; implementation/test checks are N/A before their stages. No new extension selection or applicable blocking finding is asserted.

## 7. Review gate

The team approved this package through [RA1](inception-revision-requirements-approval-questions.md), recorded 2026-12-09T21:58:03Z. R3.1/R3.2 are complete. Current stage: User Stories revision planning, with separate plan/artifact approvals. Construction remains on hold. No commit/push is performed.
