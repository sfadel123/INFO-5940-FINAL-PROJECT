# Responsiveness and recovery

## Installed package smoke and local timing

Use the [build environment](build-instructions.md). Run a single in-process client against a temporary database. The first saved-list read warms the route. Time the next 100 sequential requests without a ramp. This measures FastAPI and SQLite overhead on an empty guest account. It excludes browser rendering, network latency and model work.

~~~sh
python -I - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from statistics import median
from fastapi.testclient import TestClient
from travel_planner.main import create_demo
import travel_planner

assert "site-packages" in Path(travel_planner.__file__).parts
with TemporaryDirectory() as temp:
    app = create_demo(Path(temp)/"build.sqlite3", search=object())
    with TestClient(app) as client:
        for path in ("/", "/static/app.css", "/static/app.js", "/sample/session"):
            response = client.get(path)
            assert response.status_code == 200 and response.content, path
        assert client.get("/sample/saved").status_code == 200
        assert client.get("/", headers={"host": "invalid.example"}).status_code == 400
        samples = []
        start = perf_counter()
        for _ in range(100):
            t = perf_counter()
            response = client.get("/sample/saved")
            samples.append(1000 * (perf_counter() - t))
            assert response.status_code == 200
        elapsed = perf_counter() - start
        print("elapsed seconds, requests/s, median/p95/max ms")
        print(elapsed, 100 / elapsed, median(samples), sorted(samples)[94], max(samples))
PY
~~~

Record total seconds, requests per second, median, nearest-rank p95, maximum and non-200 responses. No production throughput threshold was specified.

## Admission and failure handling

~~~sh
python -m pytest -q --hypothesis-seed=5940 tests/unit/test_evaluation_budget.py::test_concurrent_admission tests/api/test_streaming.py::test_stop_quota_deadline tests/api/test_preview_transport.py::test_review_bridge_keeps_read_open_and_reports_disconnect tests/integration/test_8090_wire.py::test_provider_interruption_does_not_retry_or_lose_valid_schedule tests/integration/test_agent_schedule.py::test_disconnect --junitxml=.runtime/checks/performance.xml
~~~

Expect seven cases. Six concurrent reservation attempts across four workers must yield one pending reservation. Check interruption, a simulated deadline, quota handling, provider failure and lock release. These are bounded fault scenarios, not a capacity test.

## Separate acceptance checks

NFR-03 calls for visible acknowledgement within one second in a browser with delayed providers. Measure from submission to painted acknowledgement and record phase changes. A server acknowledgement alone cannot prove it. NFR-06 requires per-trip conflict handling and safe retries. Record conflicts, cancellation and retained state on the same version.

For a separately authorized live run, measure end-to-end generation against the approximately 35-second objective, 300-second operation bound and 120/30-second model and search bounds. Record first binding limit, failures and budget impact. Keep the ten-day local model workload distinct from the hosted path. No new paid activity is authorized. Escalate failures with timings before changing the frozen planner.
