# Intent Contract / Intent Resolver — M0 initial read-only profile

Status: Accepted detailed contract baseline (2026-12-28 JST). Offline fixtures checked; live AI resolution accuracy, actual Resolver/authorization/state/Plan/Result/UI and independent Domain integration remain pending. Domain Manifest outer envelope and Resource contracts remain unchanged.

## Decisions
- Structured Semantic Intent: goal, Resource identity, typed mandatory semantic predicates and requirements, soft preferences.
- Declarative Domain Intent: Domain declares supported goals and narrower filter/sort capabilities; declarations never grant execution rights.
- Deterministic First + AI: default and structured inputs deterministic; natural-language candidate optionally AI-generated, never self-authorizing.
- Hard Constraints + Soft Preferences: never lose, weaken or silently replace a mandatory constraint; report unapplied preferences.
- Conditional Clarification: fail closed for ambiguous/unsupported or unverified interpretation; no unverified natural-language execution.
- Client State + Validated Snapshot: explicit revisioned updates, unchanged requirements retained, trusted validation state is not an auth grant.

## Normative contract
[Intent model and Domain declarations](model.md), [Resolution, ambiguity, state and Planner handoff](resolution.md), [Intent JSON Schema](schemas/intent.schema.json), [Fixtures](fixtures/README.md). Choose named roots in trusted schema $defs: intentDefinition, proposal, context, resolved, naturalCandidate, input, intentUpdate, resolutionResult. The root by itself is not a validator. Internal refs in this trusted schema are not Domain-provided refs; no runtime external resolution.

Existing Manifest intents[id].definition now follows intentDefinition; Resource Schema and Semantics follow the [accepted Resource Contract](../resource/README.md). Outer envelopes are unchanged. Initial flags/values in M0 profile 0.1.0 are fixed; expanding scope requires explicit review. This is a logical contract; [Execution Plan](../plan/README.md) contract is adopted; [Event / Error / State](../event/README.md) initial contract adopted; physical state implementations and runtime conformance remain pending. MUST/MUST NOT indicate normative requirements.

## Sources
[ADR-0001](../../../docs/adr/0001-intent-driven-web.md), [ADR-0003](../../../docs/adr/0003-intent-resolver.md), [ADR-0004](../../../docs/adr/0004-hybrid-intent.md), [ADR-0007](../../../docs/adr/0007-hybrid-planner.md), [ADR-0023](../../../docs/adr/0023-hybrid-interaction.md), [ADR-0024](../../../docs/adr/0024-distributed-state.md), [ADR-0026](../../../docs/adr/0026-policy-based-recovery.md), [REV-006/007/008/009, IR-001/002/003/004](../../../docs/reviews/v0.1-architecture-review.md), [minimum PoC](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md).
