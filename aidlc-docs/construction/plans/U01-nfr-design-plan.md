# U01 NFR Design Plan

**Status:** NFR Design approved at 2026-12-12T01:01:53Z (UTC recording time). PRE01–PRE16 carry into Infrastructure Design and Code Generation planning.

Use the [approved NFR requirements](../U01/nfr-requirements/nfr-requirements.md), [tech-stack decisions](../U01/nfr-requirements/tech-stack-decisions.md), [Functional Design](../U01/functional-design/business-logic-model.md) and [execution plan](../../inception/plans/execution-plan.md). Preserve the one-unit structure, explicit approvals, loopback scope, selected providers, caps and data boundaries. Security and Resiliency Baselines remain disabled; partial PBT and product safeguards carry forward.

## Checklist

- [x] ND-P1 — Record the NFR Requirements approval and identify remaining design decisions.
- [x] ND-P2 — Publish the plan and question snapshot, and update the state and audit.
- [x] ND-P3 — Resolve team answers and assess upstream impact before adopting any material change.
- [x] ND-G1 — Specify resilience, local capacity, performance, and security patterns. Define deadline/permit allocation, transaction/replay/restart recovery, credential/session and code lifecycle, owner deletion, browser microphone lifecycle and safe export handling.
- [x] ND-G2 — Map logical components to the approved dependency matrix. Include typed progress, provider/cache boundaries, bounded verification, anonymous publication recovery, diagnostics, fallback and verification cases.
- [x] ND-G3 — Reconcile DEF-04/08/09/10/11/15. Keep caps until reviewed evidence supports a change. Identify early reference-laptop Qwen setup and benchmark dependencies for focused local Infrastructure Design and later code planning. Success remains unverified until measured.
- [x] ND-G4 — Validate and publish `nfr-design-patterns.md` and `logical-components.md`. Record upstream impact and extension applicability, then present the generated-artifact gate.
- [x] ND-G5 — Obtain explicit team approval before focused local Infrastructure Design.

## Questions

Reply in chat with the question ID, option letter and a short reason. Replies may be sent in batches. The answer lines below are for transcription. This question set covers resilience (ND04/07), scalability (ND01), performance (ND02/03), security (ND05/06) and logical components (ND03/07).

### ND01 — Concurrent trips

The approved design allows one active planning operation per trip. How should the local app handle simultaneous requests from different trips?

A) Allow one model-backed planning operation across the app. Show a busy status and an explicit retry action for another trip.

B) Allow up to two model-backed planning operations across different trips only if the early reference-laptop benchmark supports it. Otherwise use one.

C) Other. Describe the policy or mechanism.

~~~~text
[Answer]: ND01: A- we want to have one model backed planning operation for our MVP
~~~~

### ND02 — Work ordering within the existing cap

If several planned actions are eligible and time is running low, which work should receive priority? Both options preserve mandatory validation and report genuine shortfalls.

A) Prioritize the required baseline and budget checks, then work toward one feasible variant before expanding to other variants and optional evidence.

B) Prioritize the required baseline and budget checks, then share remaining work across eligible variants to give earlier comparison coverage. Show only validated results.

C) Other. Describe the policy or mechanism.

~~~~text
[Answer]: ND02: B- We want baseline & budget checks to be prioritized
~~~~

### ND03 — Progress transport

How should the browser receive progress while the bounded planning request stays open?

A) Deliver phase and final status messages through the same response stream, with a separate read of saved trip state after disconnect.

B) Keep the planning response open and use a bounded, authenticated status read while it runs. Stop checks on completion, cancellation or disconnect.

C) Other. Describe the policy or mechanism.

~~~~text
[Answer]: ND03: A- we want the server to send updates as they're happening
~~~~

### ND04 — Restart and disconnected work

What should happen if the browser connection drops while the app is still running? Both choices preserve accepted state, spent attempts and the saved recovery status.

A) Stop scheduling further work when the app detects the disconnect. Reopen the trip and show the recorded interruption and retry path.

B) Allow the existing bounded operation to finish while its authorized session is valid. On reopen, retrieve the status or still-valid unconfirmed preview. A server restart interrupts the operation.

C) Other. Describe the policy or mechanism.

~~~~text
[Answer]: ND04: A- we want it to stop scheduling work if the browser connection drops but preserve what it had prior
~~~~

### ND05 — Authentication lifetime

How should sign-in behave after browser closure? Planning sessions still expire after two idle hours and clear on server restart.

A) Require sign-in again after browser closure. Separately revoke or expire stale credentials server-side.

B) Allow an explicit stay-signed-in choice that survives browser closure for a bounded period, with revocation and a newly authorized planning session on return.

C) Other. Describe the policy or mechanism.

~~~~text
[Answer]: ND05: B- we want a stay signed in choice
~~~~

### ND06 — Verification code policy

Which initial email verification limit profile should the design assess for Gmail delivery? Both options invalidate superseded codes, use server-side verification and bound repeated sends.

A) Ten-minute code validity, five guesses per issued challenge, and a sixty-second resend cooldown. Add account-scoped send limits.

B) Fifteen-minute code validity, three guesses per issued challenge, and a ninety-second resend cooldown. Add account-scoped send limits.

C) Other. Describe the policy or mechanism.

~~~~text
[Answer]: ND06: A- we think 10 minutes is adequate time
~~~~

### ND07 — Local public-provider caches

When place lookup or weather fails, how should the app treat the last matching cached result after its freshness window? Both choices keep outdated weather out of the current forecast.

A) Show an unavailable state for expired cache entries. Keep itinerary text and accepted content visible.

B) Show an unavailable current result, with a separately labeled last-known public place or weather value when available and appropriate, including its age.

C) Other. Describe the policy or mechanism.

~~~~text
[Answer]: ND07: B- there's more information given
~~~~

## Advance preparation for Infrastructure Design and Code Generation

Answer these alongside ND01–ND07. These replies inform later plans and carry forward if the approved design and actual setup evidence support them. Stage-specific approvals still apply. Do not include credentials, verification codes or private profile data in answers.

### PRE01 — Reference laptop for early Qwen verification

A) The M3 MacBook Air with 8 GB is available next session. State whether Ollama is already installed and which teammate can run the qualification.

B) That laptop will be unavailable next session. State which machine is available and when the reference laptop can run the benchmark.

C) Other. Describe the available setup.

~~~~text
[Answer]: PRE01: A- this laptop is available
~~~~

### PRE02 — Higher-memory fallback test

A) A higher-memory laptop is available for a conditional qwen3:8b test. Give its platform and RAM and when it is available.

B) No higher-memory laptop is confirmed. If qwen3:4b qualification fails, review the measured results before selecting a next step.

C) Other. Describe the fallback availability.

~~~~text
[Answer]: PRE02: B- no higher memory laptop is available
~~~~

### PRE03 — Planned provider access

A) Tavily access and an authorized Gmail verification sender can be made available next session. Identify the setup owner and readiness for each, without sharing credentials.

B) One or both are pending. Identify which, the setup owner if known and the earliest expected availability.

C) Other. Describe the access situation without sharing credentials.

~~~~text
[Answer]: PRE03: A- both ca be made available next session
~~~~

### PRE04 — First code-plan review milestone

A) Put one thin end-to-end typed-trip flow first in the code plan, then add remaining approved features and verification in dependency order.

B) Put shared contracts and deterministic validation first in the code plan, then wire the first end-to-end trip flow and remaining approved features.

C) Other. Describe the preferred sequencing within U01.

~~~~text
[Answer]: PRE04: A- we want an end-to-end tip flow first
~~~~

## Remaining known decisions before Code Generation

Answer PRE05–PRE16 with ND01–ND07 and PRE01–PRE04. Use the choices as planning input. Give “unknown” where the team still needs actual evidence, and never include secrets. Routine implementation details can be proposed in the stage artifacts and reviewed at their approval gates. Infrastructure and code-plan approval still follow NFR Design approval. Later review questions may arise from model/provider checks, incompatible answers or an explicitly requested scope change.

### PRE05 — Team setup targets

Which machines must the first setup instructions cover?

A) Use the reference Mac and list any teammates on a different OS, CPU architecture or Python version so their setup can be verified.

B) Start with the reference Mac. List any other machine still to be confirmed and who will check it.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE05: B- Start with the reference Mac
~~~~

### PRE06 — Local ports and network

Any known conflicts with app port 8000 or Ollama port 11434? Both services stay local to each laptop.

A) Keep the planned ports. No conflict is known.

B) List the conflict and affected machine. Use a configurable loopback port for the affected service.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE06: A- No conflict is known
~~~~

### PRE07 — Private runtime storage

Where should the project put SQLite, journals and temporary evaluation data during development? Both choices require private, ignored paths and explicit cleanup.

A) Use one ignored runtime directory per checkout, with separate test and demo profiles.

B) Use an OS-local application data directory with separate test and demo profiles and explicit paths in the README.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE07: A- we want to keep it inside the project folder
~~~~

### PRE08 — Demo data isolation and cleanup

How should the team isolate demo and evaluation data?

A) Use a fresh local demo profile/database and synthetic accounts; designate the teammate who will verify post-demo cleanup.

B) Use separate fresh local demo and evaluation profiles; designate the cleanup owner for each.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE08: B- we want a person to verify both profiles
~~~~

### PRE09 — Verification sender test

Who can verify real Gmail delivery during setup?

A) The sender owner can test with a team-controlled receiving inbox. Give availability and identify the owner by role or first name.

B) A separate teammate will verify receipt. Give availability and identify the owner by role or first name.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE09: A- we want to run it on one computer. our gmail setup lead can run the test during our next session (chance this happens today) and check delivery in our test inbox. The owner will be Sophia
~~~~

### PRE10 — Provider limits and spend

What provider-use boundary should live verification plan around?

A) Use only existing approved free access. If blocked by limits or permissions, report the failure and bring options back to the team.

B) A team member will confirm a specific account or allowance already approved for testing. State the non-secret limit or status.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE10: A- we're only using ones with free access
~~~~

### PRE11 — Live integration schedule

Where should the first controlled provider and browser checks run?

A) Use the reference laptop and one designated operator for early checks; rotate through teammates during Build and Test.

B) Split early checks among named team operators, coordinating the shared provider allowances. State who can cover which service or browser.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE11: C- we will be using one laptop the entire time. we are collaborating regardless
~~~~

### PRE12 — Local diagnostics

What operational evidence should be kept during verification? Both choices exclude secrets, private inputs and raw prompts.

A) Use terminal status and a manually recorded sanitized test summary.

B) Use the same summary plus a bounded, ignored local diagnostic file with sanitized operation categories and timing. Include it in cleanup.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE12: A- we want a shared record without another file
~~~~

### PRE13 — Shared resources and CI

Which team resources are available for automated checks? Keep CI tests synthetic and credentials out of routine runs.

A) GitHub Actions is available for pytest and Hypothesis. Identify any known repo permissions or allowed-runner constraints.

B) CI permission is unconfirmed. Identify who can check it; run checks locally in the meantime and flag CI verification before the relevant gate.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE13: A- We have GithubActions
~~~~

### PRE14 — Code review and test ownership

Who can review the exact file-by-file plan, read/run generated code, and cover fresh setup?

A) One reviewer coordinates these checks with the full team. Give the reviewer and fresh-setup tester by first name or role.

B) Split implementation review, fresh setup and browser verification among teammates. Give the assignments or identify what remains open.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE14: A- we have one reviewer coordinating the checks with the full team
~~~~

### PRE15 — Blocked integrations and first coding steps

If a provider setup check is blocked, how should the code plan sequence work that does not rely on it? Both choices retain the approved features and live checks.

A) Start with independently verifiable contracts and pure rules after plan approval. Keep the affected integration steps explicitly blocked until evidence is available.

B) Prioritize clearing setup blockers before the first implementation milestone. Keep any dependent work gated on actual verification.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE15- A: we want to keep the project moving on our deadline
~~~~

### PRE16 — Local request work and tooling

Is there any local tooling constraint that would affect implementing bounded requests and recovery under ND01–ND04?

A) The planned Python process can handle bounded requests with local components. Flag any known tooling or OS constraint now.

B) There is a constraint in the available setup. Explain it so the design can address it without changing the approved local deployment scope.

C) Other. Describe the constraint, decision or pending evidence.

~~~~text
[Answer]: PRE16- A: we have no known tooling restrictions
~~~~

Review [NFR design patterns](../U01/nfr-design/nfr-design-patterns.md) and [logical components](../U01/nfr-design/logical-components.md).
