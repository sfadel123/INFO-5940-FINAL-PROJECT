# Browser and model contracts

Use the [build environment](build-instructions.md). U01 has internal adapter and browser contracts rather than separately deployed services.

~~~sh
python -m pytest -q --hypothesis-seed=5940 tests/api/test_browser_contracts.py tests/property/test_agent_contracts.py tests/property/test_model_schema.py --junitxml=.runtime/checks/contract.xml
~~~

Expect 23 cases. Check browser controls against route expectations, generated typed requests and evidence round trips, malformed field handling, and removal versus unchanged intent. Preserve seed 5940 and the minimized failing example for diagnosis. Mock responses do not establish compatibility with future provider releases.
