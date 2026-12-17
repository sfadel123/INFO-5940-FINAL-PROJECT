# Ownership, privacy and configuration

Run in the [disposable environment](build-instructions.md) without real keys or accounts.

~~~sh
python -m pytest -q --hypothesis-seed=5940 tests/api/test_trip_actions.py tests/integration/test_identity.py tests/integration/test_exports_evaluation.py tests/integration/test_tavily_configuration.py --junitxml=.runtime/checks/security.xml
git check-ignore .env .runtime/demo/test.sqlite3 ratings.jsonl tavily.key openai.key
~~~

Expect 27 focused tests and all five paths ignored. Check rejected saves against the original accepted version, owner scoping, verification limits, unsafe key file handling, link policies and detached evaluation output. The installed package check also requires an invalid Host header to return 400. Review staged paths and changes before publishing. Never commit generated XML, secrets, synthetic ledgers or runtime data.

These controls do not establish vulnerability-free dependencies. pip check tests dependency consistency. No external scanner or penetration test was run. Server-side guest expiry and revocation remain deferred for the local prototype. Use synthetic data on a trusted laptop.
