# Unit tests and full coverage gate

Use the activated [build environment](build-instructions.md) at the repository root. Run unit checks first, then the entire suite. Test discovery uses src and tests from pyproject.toml. GitHub Actions runs the full coverage gate on push and pull request using .github/workflows/ci.yml. Seed 5940 reproduces the CI property run with shrinking enabled.

~~~sh
python -m pytest -q tests/unit --hypothesis-seed=5940 --cov=travel_planner.preferences --cov=travel_planner.validation --cov-report=term-missing
python -m pytest -q --hypothesis-seed=5940 --cov=travel_planner.preferences --cov=travel_planner.validation --cov-report=term-missing --cov-fail-under=80 --junitxml=.runtime/checks/full.xml --durations=5
~~~

Expect 186 unit tests and 522 total on the approved snapshot. Check zero failures, errors and skips. The 80% gate is combined line coverage over preferences and validation on the complete suite. It excludes the rest of the package. The property directory count does not include every Hypothesis test elsewhere.

Inspect the terminal and local JUnit XML. Reproduce any failure with its exact pytest node ID, the same seed and UTC timezone. Record the failing input, environment and dependency versions privately. Check the approved design before changing code. After a correction repeat the focused case and full suite without weakening the assertions. Keep XML, coverage data and local paths out of Git.
