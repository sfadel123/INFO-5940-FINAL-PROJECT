# U01 Tech Stack Decisions

**Status:** Approved at 2026-12-10T20:28:38Z (UTC recording time). [NFR requirements](nfr-requirements.md), [technical environment](../../../../tech-env.md).

| Boundary | Retained approach and evidence due before reliance |
| --- | --- |
| Runtime | Python 3.12, pip/venv, FastAPI, Pydantic v2, Uvicorn, Jinja2 and browser HTML/CSS/JavaScript. Check compatibility, document dependency purposes and pin tested versions. |
| Model | Local Ollama/qwen3:4b through the OpenAI Python client. Arrange reference-laptop setup early and record model/runtime versions and actual qualification evidence before dependent implementation. qwen3:8b remains conditional on an available higher-memory laptop and verified results. |
| Providers | Tavily, structured ECB rates, Leaflet/OSM/Nominatim, Open-Meteo and conditional browser speech. Check access, license/usage terms, attribution, quotas/costs and integration behavior before use. No provider substitution selected. |
| Identity and persistence | SQLite behind repository interfaces and planned Gmail authenticated SMTP/TLS. Address credential/session/deletion and storage recovery mechanics in NFR Design. Verify sender access and delivery separately. |
| Exports and evaluation | Static sanitized HTML, .ics and allowlisted anonymous JSONL. Verify safe fields, calendar version/time zones, final-once behavior and cleanup. |
| Tests | pytest, FastAPI TestClient/HTTPX and Hypothesis. Verify dependency compatibility and pin a tested release before code/test execution. |

## Hypothesis

NR06 selects Hypothesis as a development dependency for partial PBT. It supports pytest, strategies, shrinking and replay. Its upstream source carries MPL 2.0. In Code Generation document verified package version/license and use synthetic generators for dates, preferences, amounts, budgets, schedules, geography, anonymous projections and typed serialization. Keep shrinking enabled and configure a fixed or logged seed and minimized failure output in CI. Preserve explicit example and boundary tests. [pytest integration](https://hypothesis.readthedocs.io/en/latest/reference/integrations.html) · [Failure replay](https://hypothesis.readthedocs.io/en/latest/tutorial/replaying-failures.html) · [Source license notice](https://hypothesis.readthedocs.io/en/latest/_modules/hypothesis/strategies/_internal/core.html)

PBT-09 selection is addressed; configuration and evidence are pending DEF-05. PBT-02/03/07/08 implementation checks are N/A at this gate. PBT-01 was addressed as advisory in Functional Design; PBT-04/05/06/10 remain advisory. Security and Resiliency Baselines stay disabled. Product privacy, authorization and bounded failures continue to apply. No setup or runtime results are claimed.

## December 15, 2026 · Optional inference pilot

Retain Python, SQLite, Hypothesis, Qwen and Tavily. Verify the existing OpenAI Python SDK dependency against Responses and pin a tested version after checking license and access. Proposed snapshot gpt-5.4-mini-2026-03-17. No agent framework or new search tool.

[Amended design](../nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../plans/U01-code-generation-plan.md#step-8-amendment)

### Step 8.7 decision

Use the pinned OpenAI SDK, official Responses and input token counting, one backend-only project credential and the external ledger under the [revised limits](../nfr-design/hosted-inference.md). Qwen remains the default. Search, map, currency, microphone, authentication, trip data and UI dependencies are unchanged. Separate comparison runs from ordinary regression tests.

## Step 8.8 · Option C design direction · 15 December 2026

Use the existing Responses adapter with strict function calls and structured final proposals in the proposed isolated GPT-5.4 mini path. Authenticated Tavily remains the sole search provider. Keep existing Python validation, FastAPI, SQLite and Qwen3:4b. No new framework, hosted search provider or default activation is approved. Reconsider additional search only against measured gaps and cost.

[Proposed planning architecture and acceptance checks](../nfr-design/option-c-planning.md) · Implementation pending explicit approval.
