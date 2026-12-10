# Inception Revision — Follow-up Decisions

- Issued at: 2026-12-08T16:49:52Z
- Status: Answers received and validated; RF4/RF5 resolved by RV1=A/RV2=A. Revised requirements/input package approved via RA1 at 2026-12-09T21:58:03Z. Original answers remain unchanged.
- Basis: [Answer review](inception-revision-answer-review.md) and [completed team decisions](inception-revision-decision-questions.md).

These questions fill remaining details rather than reopening settled choices. The specific RC8/RC10/RC11 exclusions refine RC2's broad all-features request. Provider selection, detailed scoring weights, data schemas and implementation mechanics remain with the later design stages.

Discuss as a team and enter a letter plus a short reason inside each text block. Use X to adapt a proposal. Nothing is preselected. The full issued file and later received answers will be preserved visibly in audit.md. Construction remains on hold.

## RF1 — How should the retained near-me feature use the limited search allowance?

RC8 moves social media to future scope; RC9 retains nearby updates while the page is open; RC13 keeps min(2 × trip days, 10) searches, five results each. The proposal below uses activity/venue cards with evidence links instead of social posts or scraped videos.

A) Movement automatically re-filters/reorders previously retrieved candidates within the chosen radius. A request for additional discovery uses the remaining trip allowance; when none remains, explain the limit and keep updating cached results. Apply the same discovery allowance across retained activity, dining, lodging and near-me search work; no silent extra allowance.

B) Movement can automatically trigger new searches as well as refresh cached results. Every discovery search still consumes the same shared allowance; throttle movement-triggered calls, stop new retrieval when exhausted, and explain sparse results.

X) Other (describe the non-social near-me content and how searches stay within or explicitly change RC13).

~~~~text
[Answer]: A, we want the automatic nearby updates while keeping the search allowance.
~~~~

## RF2 — Which profile fields must the traveler provide?

RC3 selects real accounts but does not specify the required and optional profile fields requested in the question.

A) Require name, email and password for the account, with email verification. Birthday, gender, diet, accessibility needs, up to five interests, dislikes and the perfect-day description are optional at profile setup. Obtain required trip interests/constraints in chat when missing; optional missing data is not guessed.

B) Require name, email, password, birthday, at least one interest and answers about dietary/accessibility needs (including an explicit none/prefer-not-to-share response). Keep gender, dislikes and perfect-day text optional.

X) Other (list the required versus optional fields; include how username/email login should work if different).

~~~~text
[Answer]: B, we want to tailor it as much as possible to the user's interests.
~~~~

## RF3 — How should saved profiles, trips and feedback be retained and deleted?

RC3/RC12 require persistent personalization and free-text feedback, while the original plan retained only an anonymous evaluation file. Both proposals below keep application data out of Git and separate it from anonymous KPI exports.

A) Save profile answers/confirmed preferences, trips with citations, favorites, ratings and feedback until account deletion, and delete all demo application data after the final demo. Provide account deletion. Keep raw voice recordings, full chat logs and location history out of long-term storage. Delete the anonymous ratings export after the demo as already planned.

B) Save the same minimal product data until the user deletes the account, without a mandatory post-demo wipe of ongoing user accounts. Provide account deletion; clean up team demo accounts and delete anonymous evaluation exports after the demo. Do not persist raw voice recordings, full chat logs or location history.

X) Other (specify retained data, deletion controls and retention period, including audio/chat/location if you want those saved).

~~~~text
[Answer]:A, we want the preferences to be saved so that the agents can understand the user's preferences.
~~~~

## RF4 — May speech recognition process microphone audio outside the laptop?

The planned Qwen model runs locally, but browser speech recognition can use an external service. This is a processing/privacy choice; a particular engine and browser compatibility still require design and testing. See [MDN SpeechRecognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition).

A) Allow browser-provided speech recognition, including external processing when the browser uses it, with a clear notice and microphone controls. Keep a text fallback and do not store raw recordings in the app. Spoken replies can use available device/browser voices.

B) Require speech recognition and spoken replies to run entirely on the laptop. Select and test a local speech solution alongside Qwen; do not silently use a cloud service if it fails.

X) Other (describe the permitted processing/provider boundary and fallback).

~~~~text
[Answer]: A, we want speech recognition and microphone audio compatible on any browser.
~~~~

## RF5 — Which languages should the final demo support?

P18 is retained, but the notes do not name languages. Local-language search queries are a separate capability from the languages offered in the interface and conversation.

A) English and French for the interface and chat, with spoken input/replies in those languages where the tested speech setup supports them; visible text/typing remains available when speech is unavailable.

B) English and Spanish with the same interface, chat, voice and fallback expectations.

X) Other (list the supported interface, chat and spoken languages separately if needed).

~~~~text
[Answer]: X, use all languages when conducting web search, and then the interface language stays in English. 
~~~~

## RF6 — What should the weather/temperature and transport examples become in the MVP?

The notes request Celsius/Fahrenheit settings and list weather and transportation disruptions as freshness examples; they do not define a live-data feature.

A) Show sourced current weather and forecasts for the selected destination when provider data covers the requested dates, with Celsius/Fahrenheit display. Show unavailable outside available coverage; no invented forecast. Defer live transport-disruption monitoring. Weather does not silently change an accepted itinerary.

B) Include both sourced weather/temperature display and live transport-disruption information. Identify the transport types or cities needed for the demo; itinerary changes still require the RC7 confirmation.

X) Other (define the temperature data, freshness and transport scope, including any feature moved to future scope).

~~~~text
[Answer]: A, we want to provide them with the weather but do not want the agents to make up values. 
~~~~

## RF7 — How should hotel alternatives affect itinerary generation?

The notes request hotel recommendations and itineraries based on different hotel options. RC5's category budgets are per person for the whole trip; external bookings remain outside the app.

A) If lodging is unknown, compare up to three suitable, sourced hotel options and generate an itinerary variant for each using the shared retrieved evidence/search allowance. The traveler selects one accepted plan. With booked lodging, generate one plan around that location; return fewer options honestly when necessary.

B) If lodging is unknown, show up to three suitable, sourced hotel options, let the traveler choose one, then generate one itinerary. With booked lodging, use it directly. Reuse the same trip search allowance and explain shortfalls.

X) Other (state the number of hotel options and whether each needs its own generated itinerary).

~~~~text
[Answer]:A, we want the users to have a variety of information along with their itineraries so they can decide what they want to do. 
~~~~

## RF8 — Which concrete attraction-mode policy should we use?

RC6 A permits agent-proposed targets. These are proposals for your review; they do not change the recorded choice without your answer. In both, keep at most one baseline overlap for Hidden gems, require evidence for local claims, and report actual results honestly when suitable candidates are scarce.

A) Hidden gems keeps the existing at-least-70% local-discovery evaluation target. Mixed aims for roughly half popular-baseline and half qualifying local activities when suitable distinct options exist. Iconic prioritizes suitable baseline attractions and fills remaining places with verified interest-matched alternatives. Report actual mix for Mixed/Iconic without applying the 70% local target to them; retain 70% activity approval and 100% source-link coverage across modes.

B) Keep the same Hidden gems rule/target, but use qualitative preference ranking for Mixed and Iconic without a numeric mixture target. Report actual baseline/local proportions for those modes; retain 70% activity approval and 100% source-link coverage across modes.

X) Other (describe mode targets, fallback when results are scarce, and how local discovery should be evaluated).

~~~~text
[Answer]: B, we want to keep a consistent personalization method. 
~~~~

## What follows

After these answers are validated, prepare the revised requirements and affected input-document changes for a concrete review. Any unresolved material ambiguity will be identified explicitly. Story/design/unit revisions follow their own workflow gates. No completed answer or approval will be invented.
