# U01 Local Deployment Architecture

**Status:** Approved at 2026-12-12T01:04:33Z (UTC recording time). [Infrastructure mapping](infrastructure-design.md) · [Technical environment](../../../../tech-env.md).

## Runtime topology

1. The browser connects to the local FastAPI/Uvicorn process on loopback. Typed commands and streamed progress use that connection. Account sessions and private data remain owner-scoped. Public map tiles and conditional speech use their approved browser boundaries and notices.
2. The app invokes Ollama through the local OpenAI-compatible endpoint. It uses scoped external calls for Tavily, ECB, validated source retrieval, public Nominatim, Open-Meteo and Gmail verification. Check actual access, terms, costs, attribution and policy before dependent integration. Team authorization covers free access only.
3. The app writes private data and anonymous evaluation output through approved separate interfaces. Verify profile selection, paths and ignore rules before use. Use distinct demo and evaluation profiles, plus synthetic fixtures for routine tests. Mark the active profile visibly before starting a demo or evaluation.
4. GitHub Actions runs synthetic pytest and Hypothesis checks as configured in the approved code plan. Manual live checks and benchmark evidence are recorded in the shared test summary. No public or LAN deployment is needed.

## Setup and early qualification order

- Identify the reference Mac and benchmark operator. Verify Python 3.12, Ollama installation/binding and version, available memory/disk and free ports. On the current workspace shell, executable lookups did not find `python3.12` or `ollama` on PATH. This is not an installation check for other paths or laptops.
- Set up the approved local model on the reference Mac before relying on model-dependent code. Run small synthetic intake, typed-query and evidence-grounded cases, plus the ten-day multi-variant benchmark. Record model/runtime version, cold/warm times, memory, constraints, typed result fidelity and failures. Separately exercise malformed-response recovery and rerun the large case with the integrated app.
- Verify free Tavily access, ECB parsing and geographic/weather policies. Sophia verifies Gmail sender setup and delivery with a test inbox during the next work session. Test provider access separately from mocked routine tests. No credentials belong in the repository or chat.
- If a setup check blocks a dependency, show that blockage in the code plan. After plan approval, implement independently testable contracts and pure validation in service of the first thin typed-trip flow. Keep blocked live integration work dependent on qualification; retain the full approved scope and later code review.
- Run the approved integrated checks, then record each teammate's run and the fresh-laptop README walkthrough. If the reference Mac is the sole device available for the full project, surface the assignment evidence gap before the Build and Test gate.

This stage mapped the infrastructure. No install, provider call, model run, or application code was performed.

## December 15, 2026 · Optional inference pilot

Only an isolated operator session on the designated laptop may enable the pilot. Permit HTTPS to api.openai.com for Responses only. Keep other machines and CI local. Roll back by disabling hosted mode, restarting locally and preserving unsettled reservations.

[Amended design](../nfr-design/hosted-inference.md) · [U01 implementation approval pending](../../plans/U01-code-generation-plan.md#step-8-amendment)
