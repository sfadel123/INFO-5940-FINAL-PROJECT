# U01 Browser interface at the Step 8 checkpoint

## Module 60 · 16 December 2026

8090 numbers stops within each day. Apply and Discard concern the working draft. Saving is separate. The automatic Leaflet map uses public venue evidence and Nominatim. Assisted resolution needs supporting address evidence. London showed five Day 2 pins and 11 of 12 distinct locations overall. One restaurant remained unresolved. Weather is deferred. See [gate review](gate-review.md) for current evidence and limits. Earlier sections below describe their original checkpoints.

The page in templates/index.html uses static/app.js and static/app.css. Type or dictate a message, review the recognized text and send it. The current dictation adapter uses a locally installed English model. Typing is available if recording fails. The user confirmed microphone success. Permission refusal and cross-browser behavior still need controlled tests.

The summary shows inferred dates, party, spending preferences and requested stops. Suggested replies and manual entry are available. Confirm and build itinerary starts streaming generation. Review sources, time uncertainty, unpriced counts and estimates before accepting. Saved trips expose revisions, feedback, geographic checks and exports.

The Rome replay now starts generation after “That looks good” in response to the build question. Both typed approval and the button call the same function. Questions, corrections and “Not yet” do not confirm. Saving requires separate acceptance. Responsive Chrome and Safari, keyboard navigation, zoom and status announcements still need recorded results.

Each new or revised trip review is an assistant message in the chat log. Earlier reviews remain readable for the current conversation. Only the latest draft has a confirmation button. The message box, dictation and upload stay below the log. Starting a new conversation clears the visible history.

Summary values start with an uppercase letter where applicable. The remaining text and stored values retain their casing. A notice identifies restricted search before confirmation, and the preview labels previously collected sources.

### Step 8 • Recommendation context

Preview rows display available ranking reasons without repeating request labels. Hours are labeled as source evidence. Lessons have a separate reminder to confirm time and availability. Older previews can omit these fields.

### Step 8 • Spending and timing

The preview shows coverage, per-person and party ranges, source links and excluded stops. Currencies without a conversion stay separate. Local travel boundaries appear in conversational review when supplied. Rows display neighborhood or postal area and opening cautions when available. The preview flags incomplete location coverage. Existing previews retain their original evidence.

The spending table prefixes each per-person and party amount with its currency code, including subtotals. Counts remain unitless. This also applies to the earlier cost table.

The conversational review displays explicit daily visit counts separately from pace and meals. The generated preview explains a shortfall when the planner cannot fill the requested number of visits.

### Stop descriptions and photos

Previews and saved trips share the same introduction under each stop title. Exact matches use city and venue aliases in `application/stop_info.py`. The initial collection covers selected Rome landmarks. Other stops use activity or dining examples labeled “Example photo”. The planner can give a general tip when it lacks specific details. These summaries do not affect validation, scheduling or prices.

To expand coverage, add a licensed JPEG under `src/travel_planner/static`, record its creator, license and Commons source in `photos.json`, and register the city, aliases and description. Check that unrelated venues with similar names still show examples. No external photo requests are needed during planning.

### Saved itinerary edits in chat

After acceptance, live trips hide the save button and activate chat editing. Saved history also offers Edit in chat. Budget and date requests preview through the existing revision service. A separate affirmative reply confirms the pending version. Cancel, switching plans or starting over clears the pending action. Sample plans without a schedule remain read-only. Other trip preferences require a new conversation. Browser checks used a separate database for writes.

### Saved itinerary follow-up

Future trips omit the review controls. Past trips have a collapsed review section. Budget and day changes use the existing versioned preview. Broader requests start a revised draft from the saved preferences in the same chat. Saved amounts are per person and daily limits retain their daily scope. A rebuilt plan may use different venues and times. Reloading restores saved preferences through Edit in chat, without restoring the transcript.

The map checks up to five sourced public venue names, preferring individual landmarks. It reports matches and forecast coverage separately. Rome browser verification found three approximate markers. The January dates were beyond forecast coverage.

### December 14, 2026 · trotters review pause

U01 Step 8 remains open. Homepage 9e204d3 and conversational UI ede2562 reached personal review. See construction/U01/code/trotters-chat.md under aidlc-docs for tests and gaps. Wait for explicit team confirmation before Increment 3. No formal gate advanced.

### Increment 2 · December 14, 2026

See [conversation verification](interpretation-review.md) for the authorized correction, real local inference evidence and limitations. The inline summary separates foods from must-dos. Keep the active interview draft for soft preference refinements. No Increment 3 authorization.

### December 14, 2026 · Trotters workspace in review

Team approval 20261214-split-workspace-approval supersedes the Increment 2 hold. See [venue evidence and workspace verification](workspace-review.md) for the controlled comparison, live failures, corrected replay, outstanding coverage and recovery. Increments 3 and 4 implemented within U01 Step 8. Formal verification and acceptance remain open.
