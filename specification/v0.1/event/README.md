# Event / Error Profile / State Synchronization — M0
Status: Accepted initial read-only detailed contract (2026-12-28 JST); offline fixtures only, runtime transport/auth/state/atomicity/rendering and independent Domain integration pending. 
- Semantic Event; Hybrid Interaction (local operations stay local, Engine operations deterministic except optional natural Intent AI).
- Hybrid Transport: M0 HTTP request/response only. Fixed versioned endpoint in reference implementation.
- Hybrid State: client UI state plus bounded authoritative Engine verification state; Domain owns data.
- Hybrid Sync: revision checked typed Intent patch, complete replacement Presentation, no partial UI patches.
- RFC 9457 Problem Details + NexGen codes; policy-based recovery, fail-fast execution; explicit resync/restart only, semantic layout fallback.
- Layered Versioning: fixed initial profile, no silent negotiation.
[Event and HTTP contract](events.md), [State lifecycle](state.md), [Error and compatibility](errors.md), [JSON Schema](schemas/event.schema.json), [fixtures](fixtures/README.md). Select named roots event, response, problem, surface; root alone not validator. Preload trusted local resource/intent/plan/presentation schemas under urn:nexgen:{resource,intent,plan,presentation}:0.1.0; no remote references. Surface is a narrowed NexGen envelope, not the upstream A2UI full schema; upstream compatibility and SDK pin still M1 prerequisite. No write operations, Action/Trusted UI implementation, session database or deployment mandated by M0. 
References: [ADR-0023](../../../docs/adr/0023-hybrid-interaction.md), [ADR-0024](../../../docs/adr/0024-distributed-state.md), [ADR-0026](../../../docs/adr/0026-policy-based-recovery.md), [ADR-0027](../../../docs/adr/0027-layered-versioning.md), [ADR-0022](../../../docs/adr/0022-baseline-negotiation.md), [review REV-008](../../../docs/reviews/v0.1-architecture-review.md), [PoC plan](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md). M0 contract baseline is not M0 completion review or implementation evidence.

M0 review amendment: [Interaction Model](interaction.md), [normative Error mapping](error-mapping.json) and [integrated fixture](../integration/README.md). The named schema root interaction is independently checkable; response requires it for presentation only.

M1-A2UI-001: `surface` の全Component IDおよびchild referenceは共通の名前付き `componentId` 定義（ASCII XID subset、1–128文字、絶対末尾）を使う。詳細は[固定Adapter契約](../presentation/adapter.md)。Surface ID等の他のidentityには適用しない。
