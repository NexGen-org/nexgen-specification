# Presentation IR / Presentation Generator — M0 read-only profile
Status: Accepted detailed contract baseline (2026-12-28 JST). Offline contract fixtures; actual adapter, upstream wire-schema conformance, renderer, accessibility, event handling and independent Domain integration pending.

- Hybrid Presentation: semantic purpose and optional bounded layout hints, never a component tree in Core.
- Hybrid Generator: M0 deterministic only; no extra AI call or raw resource forwarding to a model.
- Reference Based: IR references a separate derived Data Model in the same trusted envelope.
- Multi-Layer Deterministic Validation: shape, binding, semantic equality, safety and compatibility.
- Hybrid Catalog: M0 fixed client-owned catalog/theme only.
- Independent Adapter: A2UI 1.0 fixed initial target; Core protocol independent.
- Semantic Fallback: only layout may degrade, otherwise explicit error.

[Model and generation](model.md), [Validation / fallback](validation.md), [A2UI fixed profile](adapter.md), [JSON Schema](schemas/presentation.schema.json), [Fixtures](fixtures/README.md). Use named roots in the local trusted schema: ir, dataModel, presentation, clientProfile; root alone is not a validator. No remote schema retrieval. M0 contract/design only, M1 local deterministic implementation, M2 actual model and independent two Domain interoperability, M3 comparison, M4 optional Presentation Cache/streaming/diff, M5 Trusted UI. Existing Manifest, Intent and Plan shapes unchanged. [Event / Error / State](../event/README.md) initial wire and cross-request state contract adopted; runtime implementation pending.

References: [ADR-0002](../../../docs/adr/0002-a2ui-reference.md), [ADR-0008](../../../docs/adr/0008-protocol-independent.md), [ADR-0009](../../../docs/adr/0009-declarative-extension.md), [ADR-0014](../../../docs/adr/0014-trusted-ui.md), [ADR-0021](../../../docs/adr/0021-hybrid-presentation.md), [ADR-0022](../../../docs/adr/0022-baseline-negotiation.md), [ADR-0023](../../../docs/adr/0023-hybrid-interaction.md), [REV-001/007/008/011 and IR-001/004](../../../docs/reviews/v0.1-architecture-review.md), [PoC plan](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md).
