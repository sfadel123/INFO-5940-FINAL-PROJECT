# Inception Revision — Team Decisions

- Issued at: 2026-12-08T15:56:03Z
- Status: All twelve RC2–RC13 answers received and reviewed at 2026-12-08T16:51:45Z. Original answers are preserved. Remaining details are in [RF1–RF8](inception-revision-follow-up-questions.md); revised-artifact approval is still pending.
- Basis: [Meeting notes](inception-revision-meeting-notes.md) and [impact review](inception-revision-impact-review.md).

The notes have been received as the narrative response to RC1. You do not need to paste them again. These questions resolve release priorities and conflicts with the approved baseline before requirements are rewritten.

Discuss as a team and place a letter plus a short explanation in each text block. For a capability moved to Future by RC2, choose X in its question and write “Future per RC2” with the reason. Preserve the answer tags inside the blocks so the answers remain visible in Markdown previews. No answer here approves an unseen revised artifact or starts Construction.

## RC2 — Which proposals belong in the final-demo MVP?

The notes contain 18 capability groups (P01–P18 in the impact review) but do not distinguish final-demo commitments from future ideas.

A) Prioritize a subset for the final demo (recommended). List every P01–P18 ID as Must have, Optional if time permits, or Future, and identify any items still undecided. Briefly explain the priorities.

B) Treat all P01–P18 as required for the final demo. Explain the team's priorities if access or integration problems arise; the workflow will still assess feasibility and unresolved details.

X) Other (describe a different release boundary or priority grouping).

~~~~text
[Answer]: B, we want all these features integrated into our final demo. If problems arise, we can address them during construction.
~~~~

## RC3 — What account and saved-data experience is required for the demo?

Profiles, previous trips, feedback and recaps conflict with the approved temporary-session design.

A) Implement real sign-up, login and email verification with persistent user profiles/history. Specify which profile fields are required or optional, and how users delete their data or how the team cleans it up after the demo.

B) Use local demonstration profiles with persistent sample history, without real email verification. State what demo data is saved and when it is removed; show this limitation honestly.

C) Keep profiles and history only for the current session; defer real accounts and long-term personalization.

X) Other (describe the intended account/data behavior, or mark this future under RC2).

~~~~text
[Answer]: A, we want to be able to show how implementing an account and choosing preferences works. 
~~~~

## RC4 — What does the voice option need to do?

The notes clearly request voice as an alternative to typing, but do not specify whether the assistant speaks.

A) Microphone input becomes editable text in chat; the assistant replies in text. Typing remains available.

B) Support spoken traveler input and spoken assistant replies, with visible text and a typing fallback.

X) Other (describe the voice experience, or mark it future under RC2).

~~~~text
[Answer]:B, we want the user and the model to be able to  take turns in a spoken conversation, with visible text and a typing fallback. 
~~~~

## RC5 — For a party, how are the activity, lodging and food budgets entered?

The proposed ten-day/group scope is recorded. The meaning of the new budget amounts is not yet defined.

A) Each category amount covers the entire party for the whole trip. Show category totals and each person's estimated share separately.

B) Each category amount is per person for the whole trip. Compute party totals using the party size and show both.

X) Other (for example, lodging total for the party but food/activities per person; explain every category).

~~~~text
[Answer]: B, we want the users to see the breakdown per person as well as the total. 
~~~~

## RC6 — How should iconic attractions, hidden gems and mixed trips interact with the old top-ten limit?

The approved baseline allows at most one top-ten attraction and targets at least 70% local discovery. Those fixed policies may contradict an iconic-attractions preference.

A) Make the mix preference-dependent. Retain the one-top-ten rule for Hidden gems, allow popular attractions for Iconic and Mixed, and revise the local-discovery evaluation by mode. Describe the desired mix or let the agent propose concrete targets for review.

B) Remove the hard top-ten cap for all modes. Keep the baseline as evidence for ranking/reporting and let the selected preference determine recommendations.

C) Keep at most one top-ten attraction for every itinerary; Iconic can only influence that one slot. Retain the original local-discovery evaluation.

X) Other (describe the attraction mix and how it should be measured).

~~~~text
[Answer]: A, we want to maintain the the ability to find local attractions as well as the iconic ones based on preference. 
~~~~

## RC7 — When may a dynamic change alter an accepted itinerary?

The original rule replaces only thumbs-down items and requires a new trip for changed preferences. The notes introduce broader tweaks, profile edits and calendar swaps.

A) Show proposed changes and apply them only after traveler confirmation. Keep completed/booked/locked items fixed unless explicitly unlocked; preference changes can revise the current trip after confirmation. Ask whether a profile edit applies to the current trip or future trips.

B) Automatically apply changes to eligible unlocked future items after an agreed trigger, while protecting completed/booked/locked items. List the triggers, what can change and what still requires confirmation.

C) Retain the original thumbs-down-only updates and confirmed-new-trip rule for the demo; defer broader dynamic changes.

X) Other (describe confirmation, locks and preference-edit behavior).

~~~~text
[Answer]: A, we want our users to be able to approve the proposed changes before they're integrated into the itinerary. 
~~~~

## RC8 — How should the MVP obtain and display social-media content?

The notes request scraped TikTok/Instagram media, while the approved technical environment excludes social/browser scraping. Documented playback or creator APIs do not establish a general local-content search capability.

A) Evaluate supported APIs, platform embeds and source links. Display available attributed media and use links/text when an integration is unavailable; do not require copied photo/video files.

B) Download or extract media is a required feature. Specify the intended source/access method and fallback; access and reuse feasibility must be established before it becomes an implementation commitment.

C) Keep social-media media/feed features in future scope; use the retained search and venue/local sources for the demo.

X) Other (describe the social-content requirement and fallback).

~~~~text
[Answer]: C, it might be too hard to integrate the social meadia feature in this demo but is soemthing we would consider for the future. 
~~~~

## RC9 — What device and location behavior should the near-me experience support?

The notes propose updates while moving within an adjustable ten-mile radius; the baseline is a desktop-only local application.

A) Desktop web demo with a manually selected location and optional current-location refresh. No continuous movement tracking.

B) Responsive browser experience that refreshes nearby results as location changes while the page is open, with user permission and a manual-location fallback.

C) Mobile use including location updates while the page is closed or in the background. Treat this as an expanded platform requirement for feasibility review.

X) Other (describe the device, refresh and permission-denied behavior, or mark near-me future under RC2).

~~~~text
[Answer]: B, we want the browser to be able to refresh nearby results instead of the user having to manually do it. 
~~~~

## RC10 — What does connecting/exporting to Google Calendar mean for the MVP?

The notes mention both a connection and export. These imply different permissions and synchronization behavior.

A) Download a calendar file that the traveler imports; the app does not connect to or modify their Google account.

B) Connect Google Calendar and explicitly export confirmed itinerary events. Later changes update only events created by this app after confirmation; no import of unrelated calendar events.

C) Two-way synchronization: import relevant calendar constraints and reflect changes between the calendar and itinerary. Specify what the app may read/change and which system wins on a conflict.

X) Other (describe the calendar behavior, or mark it future under RC2).

~~~~text
[Answer]: A, so that the user can import the calendar into whatever calendar they use whether it's Google or not. 
~~~~

## RC11 — What are the booking, sharing and payment boundaries?

Booking links/checklists, shared itinerary additions and payment splitting appear together in the notes. They do not specify whether money or bookings are handled by the application.

A) One organizer edits the trip. Friends receive a view/export; the app shows booking links/checklist and estimated cost splits, without making reservations or transferring money.

B) Invited friends can add or edit itinerary items under defined permissions. Keep reservations/payments on external sites; the app calculates cost splits only. Describe who can approve edits.

C) The app must make reservations and/or handle payment transfers. Specify the transactions and services; this requires separate feasibility and scope review.

X) Other (describe booking actions, collaborator permissions and whether splitting is arithmetic or money movement).

~~~~text
[Answer]: A, but C is an option we would like to implement in the future. 
~~~~

## RC12 — How should the new five-star/free-text feedback affect evaluation and retention?

The approved KPI uses thumbs up, and its anonymous file excludes chat/profile data and is deleted after the demo. The notes request richer feedback and long-term personalization.

A) Use five-star ratings; count four or five stars as approval in team evaluation. Keep open-ended product feedback separate from the anonymous KPI export, with a team-selected retention/deletion policy from RC3. Retain the ten synthetic evaluation profiles, with fixtures/other metrics updated for chosen scope.

B) Use five-star ratings but evaluate the mean star rating instead of the old approval percentage. State the target; keep free text separate from anonymous metrics and define retention/deletion.

C) Retain thumbs and preset reasons for the final demo; defer five-star/free-text learning to future scope.

X) Other (describe rating scale, KPI calculation, evaluation sample and feedback retention).

~~~~text
[Answer]:A, we want to help improve the agent's searching, rankings, and personalized recommendations. 
~~~~

## RC13 — How should search limits change for longer trips, verification and nearby refreshes?

The approved allowance is shared across initial generation and revisions: min(2 * days, 10) activity searches, five results each, plus a separate cached baseline. It does not define allowances for the new services.

A) Keep the existing allowance and restrict retained features to work within it. Cache/reuse results and explain shortages when exhausted; separate verification/provider calls still need explicit bounds.

B) Have the agent propose a revised bounded search/verification/refresh plan after MVP scope is chosen. Specify any free-only, account, cost or maximum-usage constraints your team has; no paid access is assumed.

X) Other (give the desired per-trip/per-refresh limits, result caps, retry rules and any provider cost constraints).

~~~~text
[Answer]: A, we want to use this for the MVP but for our future scope we hope that we would be able to implement a version that doesn't have these boundaries.
~~~~

## After these answers

I will check consistency, map the actual choices to affected requirements/stories/design, and resolve remaining details for retained features. The notes leave some details open, including scoring weights, supported languages, hotel alternatives, field optionality, interview limits and resource bounds. Those will be addressed where needed before the relevant approval gate; no default team decision will be invented.

Construction remains on hold. The revised requirements and subsequent affected stages will be presented for separate review under the workflow.
