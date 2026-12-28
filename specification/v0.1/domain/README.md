# Domain Manifest / Registry — M0

Status: Accepted contract baseline (2026-12-28 JST). Structural schema checked; resolver, adapter, network integration and end-to-end conformance not implemented. Resource/Semantics payloads are now defined in the [Resource Contract](../resource/README.md); [Intent payload](../intent/README.md) is now defined; runtime checks are pending.

## Decisions
- Hybrid Discovery: an operator-configured Registry is the trust root; dynamically fetch a Manifest only from registered/enabled domains.
- Configuration Based Registry: versioned environment-specific configuration; no registry DB or service.
- DNS-Based Identity: canonical DNS domain ID separate from an explicitly approved API origin; neither a self-asserted ID nor HTTPS alone establishes authorization.
- Hybrid Manifest architecture: logically separate sections, future optional document references. M0 read-only profile accepts **inline definitions only**; no automatic reference resolution or dynamic Catalog/Theme.
- Greenfield: no legacy PageContext, Worker, KV, configuration or credentials.

## Normative contract
- [Manifest](manifest.md)
- [Registry](registry.md)
- [Resolution / trust / limits](resolution.md)
- [Manifest structural JSON Schema](schemas/manifest.schema.json)
- [Registry JSON Schema](schemas/registry.schema.json)
- [Fixtures and acceptance tests](fixtures/README.md)

MUST / MUST NOT denote requirements for this initial profile; SHOULD denotes a recommendation with documented exceptions. The four decisions detail existing ADRs, not replace them. Schema success alone is not conformance: semantic checks and the Resource/Semantics and Intent contracts are required before actual planning/execution. The accepted profile is 0.1.0 only; no implicit forward compatibility.

## Sources
[ADR-0005](../../../docs/adr/0005-domain-context.md), [ADR-0006](../../../docs/adr/0006-common-interface.md), [ADR-0017](../../../docs/adr/0017-security-trust.md), [ADR-0018](../../../docs/adr/0018-deployment-independent.md), [ADR-0019](../../../docs/adr/0019-adapter-based-resource-access.md), [ADR-0027](../../../docs/adr/0027-layered-versioning.md), [review REV-005/006/009 and IR-002; REV-002/IR-003](../../../docs/reviews/v0.1-architecture-review.md), [PoC plan](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md). INFRA-0002/0004/0005 and the later scope clarification apply to the reference deployment.
