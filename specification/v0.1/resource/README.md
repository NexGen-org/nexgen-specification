# Resource Contract / Semantics — M0 initial read-only profile

Status: Accepted detailed contract baseline (2026-12-28 JST). Offline fixtures checked; runtime, transport/security, independent Domain integration and full Intent/Plan conformance are pending. The Manifest outer envelope and Registry remain unchanged.

## Decisions
- Common Envelope + Domain Data: Domain owns fields and values; logical identity is (domainId, resourceId, id).
- Restricted JSON Schema: bounded flat scalar subset; validate schema definitions before their instance data.
- Hybrid Semantics: Domain-defined fields/labels and explicit common semantic kinds, units, basis; no mandatory ontology. No guessed conversion or semantics.
- Common Operation + Adapter: only resource.query / resource.get; no Domain business logic in Core, arbitrary endpoint, state change or cross-domain join.
- Declarative Query: only declared/approved filters and sort, AND, typed values; decisions and actual execution are separate.
- Offset Based pagination: bounded offset/limit, deterministic order, collection revision checked on continuation.

## Normative contracts
[Resource / Schema / Semantics](model.md), [Query / Access / Result Validation](access.md), [JSON Schema](schemas/resource.schema.json), [fixtures](fixtures/README.md). The schema contains six named contracts in $defs: dataSchema, semantics, query, get, result, queryResult. Select the matching definition from this trusted local schema (example in fixture verifier); the root alone is not a validator. No Domain-supplied references or external retrieval.

[Domain Manifest / Registry](../domain/README.md) remains the trust root; put dataSchema into schemas[id].definition and semantics into semantics[id].definition. They are now strictly defined by this profile. [Intent definitions](../intent/README.md) now have their own strict contract; do not execute before validation. All MUST/MUST NOT requirements apply to the initial 0.1.0 profile. No full conformance asserted. 
## Sources
[ADR-0006](../../../docs/adr/0006-common-interface.md), [ADR-0010](../../../docs/adr/0010-resource-first.md), [ADR-0019](../../../docs/adr/0019-adapter-based-resource-access.md), [ADR-0020](../../../docs/adr/0020-hybrid-semantics.md), [ADR-0027](../../../docs/adr/0027-layered-versioning.md), [REV-006/009, IR-001/002/003/004](../../../docs/reviews/v0.1-architecture-review.md), [minimum PoC](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md).
