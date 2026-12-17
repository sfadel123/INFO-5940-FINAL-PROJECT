# Option C offline review · Steps 8.9–8.12

**December 15, 2026 · U01 Code Generation remains open.** Option B in the [Step 8.8 review](../../plans/U01-option-c-questions.md) authorized this offline sequence. The [design](../nfr-design/option-c-planning.md) remains the target for later evaluation. Qwen remains the default. No new paid usage or live provider traffic occurred.

## What the tests establish

| Step | Behavior exercised | Evidence |
| --- | --- | --- |
| 8.9 | The evaluation factory requires a mock transport, evaluation profile, explicit opt-in and hosted flags off. Six typed calls and a final visit schema restrict model output. Unknown fields, refusals, duplicate calls, oversized or sensitive input and exhausted allowances fail closed. | tests/unit/test_offline_agent.py |
| 8.10 | Synthetic Tavily passages are normalized and matched to host-provided listings. Unseen candidates are unavailable. Five NOK 2,350 person tickets yield NOK 11,750. A synthetic rate of ten NOK per USD yields USD 1,175. With no rate the native total survives. An ambiguous match gets no pin. | tests/unit/test_planner_tools.py |
| 8.11 | On the same evidence a scripted planner responds to parks with Parque Rosedal and art with Galería Azul. A street address reaches the location fixture. An alias and redundant dinner trigger correction. Separate addresses allow distinct branches. Invalid time, exclusion or budget conflicts stop after two repairs. Cancellation releases the slot. A changed passage blocks acceptance. | tests/integration/test_agent_schedule.py |
| 8.12 | An authenticated synthetic session moves a 10 am visit to 11 am. The accepted start stays at 10 am until save. Reloading the saved list returns the changed version. A second session, stale token, visited stop and unrelated changes cannot overwrite it. Voice is unavailable and text remains usable. The local sample reopens separately. | tests/api/test_agent_drafts.py |

## Reproduction and rollback

Run from the project root with Python 3.12 and the project test dependencies installed.

```sh
python3.12 -m pytest -q --hypothesis-seed=5940 --cov=travel_planner
```

| Checkout | Passed | Application coverage | Suite time |
| --- | ---: | ---: | ---: |
| Working | 325 | 84% | 18.50 s |
| Public development | 325 | 84% | 18.58 s |

Both runs used the external-network block in tests/conftest.py and emitted one Starlette TestClient deprecation warning. The former 311-test suite gained 14 cases. The initial run exposed a pre-existing UTC rollover in the Mendoza fixture, reproduced on b479ca6. The test now timestamps its synthetic rate in the destination zone. Runtime currency validation is unchanged.

The evaluation entry point is create_offline_evaluation in main.py. Only a test host can supply the mock transport and synthetic catalog. Tests set TRAVEL_PROFILE to evaluation and TRAVEL_OFFLINE_AGENT to 1 temporarily. The regular create_demo entry point remains separate. Dispose of the temporary test application and use the normal local configuration to return to the existing planner. No database migration or key is needed.

## Scope and outstanding evaluation

- Tests exercise API requests and served UI assets. No interactive browser walkthrough, microphone capture or running Ollama inference was performed for this increment.
- Candidate tags, normalized offers, aliases, eligibility and inclusion labels use curated fixture metadata. This does not demonstrate extraction from arbitrary Tavily pages. The test interview uses recorded replies. Revision support covers one targeted move, removal or replacement with already discovered evidence after save. Unsupported edits need clarification.
- Approval for Step 8.13 remains outstanding. Before live dispatch, review the spending ledger, admission rules, promotional coverage and city caps. Mendoza and Tromsø have reached their existing itinerary limits. Preserve the prior USD 0.08970210 estimate and all approved limits. The offline adapter must never dispatch live requests.
- Compare frozen evidence and then separately authorized live research. Measure generation time, inference, research, validation, retries, tokens, actual costs, source accuracy, map coverage, interest coverage and quality. Suite durations cannot estimate travel planning latency. Integrated web search, provider promotion, formal acceptance, Build and Test and merging PR #1 remain outside this approval.

## Extension checks

PBT-02 passed proposal, query and evidence serialization round trips. PBT-03 passed party scaling, destination isolation and time boundaries. PBT-07 covers multilingual and invalid inputs. PBT-08 retains shrinking and replay seed 5940. PBT-09 uses Hypothesis with pytest. See tests/property/test_agent_contracts.py. PBT-01, 04, 05, 06 and 10 are advisory outside the selected scope. Security and Resiliency baselines remain disabled under C5 and Q17.
