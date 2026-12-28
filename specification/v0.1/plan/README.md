# Execution Plan / Validation — M0 initial read-only profile

Status: Accepted detailed contract baseline (2026-12-28 JST). Offline plan/result and M3 cache boundary fixtures checked; runtime Executor, authorization, network, AI, budget, cache and UI conformance pending. Existing ADRs, Manifest/Resource/Intent outer contracts remain unchanged.

## Decisions
- Linear Plan (M0): fully specified finite operation list, no DAG, workflow, dependencies or arbitrary code.
- Deterministic First + AI: compile resolved goals deterministically; AI candidate optional, never execute directly.
- Multi-Layer Deterministic Validation: structure, capability, exact semantic intent, context, budget.
- Sequential Execution (M0): read-only query/get, one at a time, bounded.
- Policy Based Recovery: fail fast in M0, no automatic retries/replans or partial success.
- Policy Based Budget: trusted per-request ledger and limits; AI cannot change them.
- Hybrid Plan Cache (M3 onwards): exact and restricted parameterized templates, only public and explicitly allowed, rebind/revalidate every use.

## Normative contract
[Plan / Validation / Executor](execution.md), [Result and continuation](result.md), [Budget / Recovery / Cache](policy.md), [Plan JSON Schema](schemas/plan.schema.json), [fixtures](fixtures/README.md). Select named $defs root candidate, validatedPlan, budgetPolicy, executionResponses or validatedResult. Register pinned trusted resource/intent schemas under urn:nexgen:resource:0.1.0 and urn:nexgen:intent:0.1.0; example in verifier. These are local preloaded references, never remote retrieval or Domain-supplied refs. Root by itself is not a validator. Schema validity alone never confers trusted identity or execution authority.

[M0 Domain](../domain/README.md), [Resource](../resource/README.md), [Intent](../intent/README.md) contracts are prerequisites. [Presentation IR](../presentation/README.md) initial contract adopted. [Event / Error / State](../event/README.md) initial contract adopted; runtime state integrity and full interop remain pending.
## Sources
[ADR-0007](../../../docs/adr/0007-hybrid-planner.md), [ADR-0008](../../../docs/adr/0008-protocol-independent.md), [ADR-0011](../../../docs/adr/0011-layered-cache.md), [ADR-0017](../../../docs/adr/0017-security-trust.md), [ADR-0019](../../../docs/adr/0019-adapter-based-resource-access.md), [ADR-0021](../../../docs/adr/0021-hybrid-presentation.md), [ADR-0024](../../../docs/adr/0024-distributed-state.md), [ADR-0026](../../../docs/adr/0026-policy-based-recovery.md), [ADR-0027](../../../docs/adr/0027-layered-versioning.md), [REV-001/002/006/007/008/009 and IR-001/002/003](../../../docs/reviews/v0.1-architecture-review.md), [minimum PoC](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md), [INFRA cost management](https://github.com/NexGen-org/nexgen/blob/main/docs/infrastructure/cost.md).
