# Inception Revision — Voice and Language Clarifications

- Issued at: 2026-12-08T17:19:07Z
- Status: Answers received and validated; RF4/RF5 resolved by RV1=A/RV2=A. Revised requirements/input package approved via RA1 at 2026-12-09T21:58:03Z. Original answers remain unchanged.
- Basis: [Completed RF answers](inception-revision-follow-up-questions.md) and [answer review, section 7 onward](inception-revision-answer-review.md#7-follow-up-answer-review).
- These two questions clarify RF4/RF5 only. Other choices remain recorded. Construction remains on hold.

Enter a letter and any requested details inside each text block. Recommendations are proposals, not selected answers. No answer is prefilled.

## RV1 — What browser support should we promise for spoken conversation?

RF4 selects A, allowing browser-provided speech recognition and possible external audio processing, but the explanation asks for compatibility on "any browser." Browser-provided speech recognition has limited availability; allowing external processing does not make it work everywhere. [MDN SpeechRecognition documentation](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition)

A) Use browser-provided spoken input/replies where available, document the browser/device combinations actually tested during Construction, and keep the full typed conversation available when voice is unsupported or fails. Retain the notice, microphone controls and no app storage of raw recordings. Recommended for this demo; no claim of universal voice support.

B) Require spoken input and replies on a specific set of browsers even where built-in speech recognition is unavailable. List the required browsers/devices after the answer. Evaluate a compatible speech solution during design and return any additional provider or processing choice to the team before implementation. Text remains a failure fallback; universal browser coverage is not assumed.

X) Other (describe the required browsers/devices and acceptable voice fallback).

~~~~text
[Answer]: A, we want to spoken conversation to remain available wherever it is. 
~~~~

## RV2 — Should typed and spoken conversation also stay in English?

RF5 explicitly keeps the interface in English and asks for all languages in web search. It does not specify the language for traveler chat or speech.

For A and B, the proposed search meaning is: choose languages relevant to the destination and evidence, without an English-only restriction or a fixed language allowlist. Do not run a query in every language for every trip. Keep the existing shared search allowance, original source links, and honest reporting when source meaning cannot be verified. This does not promise tested coverage of every language. Tavily documents language preferences and recommends matching query language to the intended results; that is not a quality guarantee for this app. [Tavily language guidance](https://docs.tavily.com/documentation/best-practices/best-practices-search#by-language)

A) English interface, English typed conversation, and English spoken input/replies when voice is available. Use the multilingual search approach above and explain recommendations in English. Recommended for this demo.

B) English interface, with additional languages supported for conversation. List the typed-chat languages and spoken-input/reply languages separately after the answer. Use the same multilingual search approach and test the selected conversation languages.

X) Other (describe chat/speech languages or a different meaning of "all languages" in search; identify any requested change to the retained search allowance).

~~~~text
[Answer]: A, we want to keep those interactions in English. 
~~~~

## What follows

After these two answers are validated, prepare revised requirements and affected input-document changes for review. Later stories/design/units retain their own approval gates. Browser/language compatibility must be demonstrated during Construction; this clarification does not assert working integrations or grant Construction permission.
