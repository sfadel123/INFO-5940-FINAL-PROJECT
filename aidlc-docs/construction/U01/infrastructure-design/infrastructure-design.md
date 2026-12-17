# U01 Local Infrastructure Design

**Status:** Approved at 2026-12-12T01:04:33Z (UTC recording time). [Stage plan](../../plans/U01-infrastructure-design-plan.md) · [Approved NFR patterns](../nfr-design/nfr-design-patterns.md).

| Boundary | Project mapping |
| --- | --- |
| Deployment | Reference M3 MacBook Air with 8 GB RAM. Python 3.12 virtual environment, one Uvicorn web process and same-laptop browser. Use that laptop for collaborative checks. |
| Compute | One model-backed planning operation across the app. Local Ollama, planned qwen3:4b and the OpenAI-compatible client. No higher-memory qwen3:8b host is confirmed. Review measured failures with the team before substituting a model or changing scope. |
| Storage | Proposed ignored `.runtime/` under each checkout. Isolate dev, test, demo and evaluation profiles; test uses synthetic fixtures or ephemeral storage. SQLite files, journals and transient exports stay isolated per profile. Preserve the approved separate anonymous ratings.jsonl convention and ignore it; run evaluation only using the evaluation profile. Deny concurrent demo/evaluation use of the export destination and verify cleanup of both profiles. |
| Messaging | Bounded streamed HTTP response for planning progress; no external work queue. Gmail authenticated SMTP/TLS for verification only. Sophia leads the controlled test; verify receipt and enter the test code through the app when available. Use runtime credentials and keep secret values out of the repo, audit and terminal summary. |
| Network | Keep app on 127.0.0.1:8000 and Ollama on loopback port 11434; ensure both are actually loopback-bound. Configurable local ports can resolve a collision without opening the network. Use approved external provider routes, HTTPS for app-initiated HTTP and the Gmail SMTP/TLS exception. |
| Monitoring | Terminal status with sanitized outcomes, phase and timing; shared test summary captures actual results. No separate diagnostics file. |
| Shared resources | One team development laptop and shared repo. GitHub Actions is team-reported available; design routine pytest/Hypothesis checks with synthetic data and no service credentials. Cloud runtime/shared services are out of scope, so a separate shared infrastructure artifact is N/A. |

Before creating runtime data, verify Git ignore rules for private paths, evaluation output, journals and local secret configuration. A named teammate should verify cleanup of both demo and evaluation profiles. The coordinating reviewer and fresh-laptop tester remain to be named. Keep the final assignment's each-teammate run and fresh-laptop README setup checks.

PBT-09 framework selection remains Hypothesis; versions, generators, seed replay, shrinking and CI execution remain later implementation/test work. PBT-02/03/07/08 verification is N/A here; PBT-01/04/05/06/10 are advisory. Security and Resiliency Baselines remain disabled. Product protections continue. No FR or story change identified.

## December 15, 2026 · Optional inference pilot

Use one restricted project credential from the backend environment and an owner-only persistent ledger shared across checkouts. Fail closed on lost state or unverified credits. Exclude test stores, evidence, billing details and secrets from Git and logs.

[Amended design](../nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../plans/U01-code-generation-plan.md#step-8-amendment)

## Step 8.8 · Option C design direction · 15 December 2026

Keep the current single local FastAPI process, browser, SQLite storage, local Ollama option and backend credential locations. The proposed orchestrator runs inside C03. No public tool endpoints, new infrastructure or new provider are introduced. Use a separate temporary store and blocked networking for offline evaluation. Restore the previous configuration without rewriting saved trips.

[Proposed planning architecture and acceptance checks](../nfr-design/option-c-planning.md) · Implementation pending explicit approval.

## 8091 design amendment · 15 December 2026

[Approved D01–D07 design](../nfr-design/8091-planning-refactor.md) · Implementation pending.

No deployment change. Keep loopback, existing providers, separate guest storage and shared metering. Distinguish interactive capability from fixture mode. D07 adds no routing service. No changes to 8040 or 8090. Enforce provider pacing across callers before any live geographic work.
