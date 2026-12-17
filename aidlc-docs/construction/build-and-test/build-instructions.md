# Build U01 from the public repository

Use a disposable checkout of the [public branch](https://github.com/sfadel123/INFO-5940-FINAL-PROJECT/tree/frontend/trotters-mvp-public) on macOS or Linux. The reference build used macOS 14.6 arm64 and Python 3.12.16. Use a writable directory with room for the environment, SQLite and test output. No hardware minimum was measured. The offline path needs no GPU, Ollama, provider keys, SMTP or running server.

## Install, compile and package

Start at the repository root. The development requirements include runtime dependencies. Use an empty environment and leave production credentials unset. The install needs package access or a compatible wheel directory.

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
export TZ=UTC
mkdir -p .runtime/checks dist
python -m pip install -r requirements-dev.txt setuptools==79.0.1 wheel==0.48.0
python -m pip check
python -m compileall -q src scripts
python -m pip wheel --no-deps --no-build-isolation --no-index . -w dist
python -m pip install --no-index --no-deps --force-reinstall dist/cultural_travel_planner-0.1.0-py3-none-any.whl
python -m pip check
~~~

Expect a single Python wheel and no broken requirements. Only reinstall inside the disposable environment. The package contains the planner, templates, static assets and migrations. Keep the checkout for scripts and tests. Verify installed assets and routes using the [performance smoke check](performance-test-instructions.md) and [journey checks](e2e-test-instructions.md).

## Recovery

If the package index cannot be reached, supply a complete verified Python 3.12 wheel directory with `--no-index --find-links="$WHEELHOUSE"` on the dependency install. Use a compatible build of each native dependency. If compilation fails, verify Python 3.12 and inspect the first file and line reported. If assets are missing, check package data in pyproject.toml and rebuild in a new directory. Never copy the demo database or accounting files into a test checkout.

The local run used a prepared wheel directory, including the earlier reconstructed Babel and corrected sortedcontainers wheels described in [verification](../U01/code/implementation-verification.md). Dependency ranges can resolve differently over time. See the [summary](build-and-test-summary.md) for what was reproduced.
