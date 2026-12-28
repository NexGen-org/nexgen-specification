# Domain Manifest — initial read-only profile

## Ownership and delivery
The independent Domain publishes a UTF-8 JSON object. The default path is `/.well-known/nexgen.json`; a Registry entry explicitly specifies the exact path. This is a NexGen convention, not a claim of IANA registration. GET via the Registry origin only; accept status 200 and application/json (optional UTF-8 charset), no redirect, no credentials. The Domain is responsible for its underlying data and authorization. The Manifest is untrusted even when obtained over approved HTTPS.

The [schema](schemas/manifest.schema.json) is normative for the outer structure; unknown fields in specified envelopes MUST be rejected. Section definitions are logically separated despite being inline. M0 MUST NOT fetch schema documents, use URL-based refs, execute embedded code, or load third-party catalogs/themes. Future reference mode requires an explicit compatible contract revision.

## Fields
| Field | Meaning / validation |
| --- | --- |
| specVersion | Exact supported 0.1.0; no range or automatic downgrade. |
| domainId | Canonical lowercase ASCII DNS hostname; exactly matches Registry ID, not inferred from origin/Host. |
| revision | Opaque, non-ordered Context revision; changed substantive definitions MUST change revision. |
| defaultIntent | Local intent ID; must resolve to exactly one supported and effectively permitted browse/query intent for this initial profile (see [Intent Contract](../intent/model.md)). |
| resources | Nonempty array (<=32), unique id; type is domain-specific identifier, schemaId and semanticsId resolve to local maps; capabilities are a nonempty subset of top-level capabilities. |
| schemas | Map keyed by local identifier; each entry has independent numeric MAJOR.MINOR.PATCH version and inline definition object. |
| semantics | Map keyed by local identifier; each entry has revision and inline definition object. |
| capabilities | Nonempty set of resource.query and/or resource.get only. |
| intents | Nonempty array (<=32), unique id; resourceId and operation reference a declared resource and its capabilities; definition is inline. |
| policy | visibility=public only; reuse.allowed is independent of visibility. If true, maxAgeSeconds (1..3600) is mandatory; if false no age is accepted. |

IDs are case-sensitive lowercase ASCII identifiers matching the JSON Schema, scoped by domainId; type is descriptive, not a global ontology. Duplicate IDs or dangling references MUST be rejected. Duplicate JSON object keys MUST be rejected before ordinary parsing can discard them. Registry connection authorization and Domain content are separate.

## Deferred payload contracts (explicit boundary)
The structured envelope (resource identity, references, capabilities, version, revision, intent reference, policy) is fixed. The `definition` objects are opaque to the outer Manifest schema only. The accepted [Resource Contract / Semantics](../resource/README.md) now defines schemas and semantics payload validators; the accepted [Intent Contract](../intent/README.md) now defines intents payload validation. Structural fixture acceptance does NOT certify that a definition is semantically valid or executable. Until its corresponding validator/contract exists and accepts it, the resolver MUST NOT expose it to a planner or execute it. Unknown top-level envelope fields are rejected, and all inline content MUST obey all generic input bounds and receive its separate strict validator; never forward it wholesale to AI. Fixed A2UI profile is Engine/Client-owned, no presentation field in this initial profile. Non-normative examples and legacy PageContext do not define this contract.

All operations are proposals, not authorization. A declared public resource does not establish that an actual response is public, correct, or safe. Actual domain-side authorization, request/response validation, Intent constraints and result validation remain required.

## Versions and reuse
A changed definition must produce a new Context revision; Schema version, Semantic revision and actual Resource Data revision are separate. Record a digest of the validated snapshot (e.g. SHA-256 of received decoded UTF-8 bytes; byte-level changes conservatively invalidate). If two observed documents claim the same domain and revision with different bytes, do not substitute or reuse the prior context; reject the conflicting observation until revalidated with a consistent revision. This check applies when both observations are available; it does not require new persistent storage in M1. One execution pins one accepted snapshot. No reuse across executions in M1/M2 irrespective of allow flag; M3 may reuse public and explicitly permitted Context/Plan only within applicable freshness and Engine limits subject to revalidation of dependencies/current Registry and policy. Unknown/stale/revoked conditions mean no reuse. Expiry, invalidation and Plan parameter reuse are refined/tested in M3; no cache authorization shortcut.
