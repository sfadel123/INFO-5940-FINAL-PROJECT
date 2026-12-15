# trotters homepage and conversation review

December 14, 2026 · U01 Code Generation Step 8 · Awaiting team testing

The team authorized increments 1 and 2. The next decision requires personal testing and explicit confirmation before work on the split workspace. No mandatory requirement, design decision or formal approval changed.

## Design and implementation

Reviewed the actual Figma Make preview and exported source. Used the later revision that removes Explore and the inspiration grid. Adapted the visual system to the existing browser templates, vanilla JS and CSS. No React migration, prototype responses, new provider or inference changes. The only server change serves allowlisted local brand assets. Geoapify stays isolated.

| Surface | Connection to application |
| --- | --- |
| Home and navigation (9e204d3) | Local DM Sans and Manrope with licenses, brand and flight paths, prompt suggestions and a shared composer. My trips opens session history. A manual-entry icon replaces the fictional profile initials. |
| Chat (ede2562) | Scrollable history, user and assistant turns, follow-up controls, editable transcription, audio upload and compact composer. The browser uses the existing interview draft and session. |
| Review and progress | Inline summaries preserve earlier versions. The latest summary owns the actions. The Rome image is destination-specific. Natural approval and the button use the same streamed generation endpoint. Existing cancellation and retry remain available. |
| Itinerary and later work | Keep the existing renderer, stop context and chat edits. Workspace, itinerary cards, map, budget, weather, export and saved-trip redesign remain deferred. No simulated account features. |

## Verification

- The browser showed the home screen, live Rome intake, two summaries after correcting four people to three and one active build control. Dates stayed January 10–14, 2027. Narrow 390 px frame showed a 358 px conversation with equal content and client widths. In that frame “I’m going solo to Rome” still prompted for a destination. The follow-up could not be verified because the frame lost keyboard focus. Recheck on a phone.
- Separate live HTTP session through the preview exercised Qwen and the authenticated Tavily path with a budget-conscious student group, booked Airbnb, food, art, sightseeing and a cooking class. The correction preserved dates and added relaxed pace. “That looks good” triggered preview. Generation took 292.9 seconds including two local selection retries, yielding 19 stops. No independent provider credit audit. Starting later delayed Borghese Gallery only. Moving stop 1 to January 22 left the draft unchanged and asked for its name without explaining the date conflict. No save performed.
- Regression tests passed 186/186 on the branch and the public snapshot, with one TestClient deprecation warning. Snapshot rerun used explicit Hypothesis plugin loading after a local package metadata read timed out. No clean-install claim.
- Manual review on http://127.0.0.1:8050/ should cover microphone beyond 30 seconds, stop, audio attachment, transcript editing, send, natural corrections and approval, progress, cancellation, failure and retry, generated itinerary and individual edits. Microphone and attachment controls were visible. Physical recording and transcription were not verified in this pass. Message length limits still apply.
- Preview uses a local asset overlay and a separate session cookie against the existing server on 8040. Keep both processes running. Prior session trips may only appear on the original interface. The original remains available until restart. The committed application serves its own assets directly.

## Recovery and remaining work

Control tag trotters-pre-frontend-419ebf6. Use the private recovery bundle with git clone --branch frontend/trotters-mvp into a new directory. It excludes runtime databases and secrets. Keep the private audit local. The separate public snapshot 6ef032b contains the same application, tests and scripts on public main 14b5103. The first push was blocked for disclosure risk. The separate snapshot push lacked GitHub write authentication. No remote update.

Retain all [existing limitations and acceptance gaps](frontend-handoff.md), including partial geography, website and hours evidence, meal estimates, approximate routing, slow generation, account and voice requirements, strict constraints, full save/reopen and export exercises, browser matrix, fresh setup, CI, property tests and formal ten-case evaluation. Step 9 and generated-code approval remain open. No formal Build and Test completion.
