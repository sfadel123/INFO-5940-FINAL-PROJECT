# Guest journey and manual checks

Use the [build environment](build-instructions.md). Test the coordinated 8090 flow using simulated provider responses. The second invocation disables pytest's src override to exercise the installed wheel.

~~~sh
python -m pytest -q --hypothesis-seed=5940 tests/integration/test_8090_wire.py::test_guest_journey --junitxml=.runtime/checks/journey.xml
python -m pytest -q -o pythonpath= --hypothesis-seed=5940 tests/api/test_preview_transport.py::test_slow_preview_sends_progress_and_finishes tests/api/test_trip_actions.py tests/integration/test_8090_wire.py::test_guest_journey
~~~

Expect two guest cases and four overlapping installed-package checks. Follow intake, preview, simulated geography, stop swap, gallery addition, save and reopen. Verify stale writes receive 409, provider holds settle and delayed preview events retain their request ID. These cases exercise HTTP behavior in process.

## Browser and team evidence

On a fresh laptop, have one teammate follow the [README](../../../README.md) and record the commit, OS, Python version, missing steps and outcomes. Each teammate should run the app. For a scripted browser rehearsal use the README's 8187 fixture in isolation and stop that fixture with Control+C. It cannot establish live quality or microphone success.

In Chrome and Safari, record versions, desktop and narrow CSS widths, zoom, overflow, labels, text status, contrast, keyboard focus, confirmation, edit and save. Check denied microphone fallback and editable transcription on a supported voice configuration with consent. Record any unavailable steps. Preserve the original guest session. Use the [team evaluation protocol](../U01/code/team-evaluation-run-sheet.md) for ten cases and actual anonymous ratings. Never count scripted output as a team response.
