# Integration and API verification

U01 is the only unit. Its FastAPI routes, planner, adapters, storage and exports interact in process. Use the [build environment](build-instructions.md). Tests create disposable SQLite files, inject synthetic HTTP responses and block external connections through tests/conftest.py. Leave the existing planner ports alone.

~~~sh
python -m pytest -q tests/integration tests/api --hypothesis-seed=5940 --junitxml=.runtime/checks/integration-api.xml
~~~

The complete suite includes 181 integration and 126 API cases. The command above isolates them for diagnosis.

| Scenario | Expected observation |
|---|---|
| Interview, preview, edit and save | A proposed edit stays separate until acceptance. Reload shows the accepted version. |
| Simulated provider interruption | Stop further work and preserve accepted state. Retain safe interruption and quota metadata. |
| Price evidence and geography | Preserve original price basis, reject unsupported matches and keep unresolved places visible. |
| Ownership and exports | Reject stale or foreign updates. Export the intended snapshot and exclude private fields from anonymous results. |

Inspect the terminal and XML for unexpected skips or failures. Use the [journey](e2e-test-instructions.md), [contract](contract-test-instructions.md) and [security](security-test-instructions.md) commands to narrow failures. Let pytest tear down fixtures. Discard only the disposable checkout and temporary outputs when finished. Never clear saved trips or research history on the demonstration laptop.
