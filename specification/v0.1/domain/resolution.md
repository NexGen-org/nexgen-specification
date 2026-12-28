# Domain Context Resolution — trust boundary and validation

Logical Engine responsibility, not a separately deployed service. Normative initial M0 profile; runtime conformance pending.

## Inputs / outputs
Input: environment from trusted runtime, current validated registry snapshot, domainId from client as untrusted identifier (not URL), request deadline. Output: immutable ResolvedDomainContext with domainId, approved origin/adapter, specVersion, manifestRevision, registryRevision, snapshotDigest, validated Resource/Schema/Semantics/Intent metadata, defaultIntent and effective capability mapping/policy; no raw credentials. This is an internal logical interface, not a public wire API. Planner receives a minimized projection without connection authority, raw unreviewed definitions, secrets or transport routes. Its proposed operation IDs are independently checked by Validator/Executor.

## Ordered checks (fail closed)
1. Load and validate Registry, including environment, canonical origins/routes, duplicates and policy. Resolve exact validated domainId; unknown/disabled entry means no fetch. Client cannot change configuration.
2. Build exact approved manifest URL from Registry only. HTTPS GET to configured origin with redirect handling disabled; no credential forwarding; reject unsafe destinations and schemes, unapproved redirects, non-200 statuses, unsupported media/encoding, timeout or excess body. Validate actual destination/DNS and network egress against private, loopback, link-local, reserved/metadata/unsafe address ranges; do not trust DNS string checks alone. A runtime unable to enforce destination safety MUST NOT enable unverified remote access. Staging must verify DNS rebinding/egress protections and configured controlled HTTPS test endpoints; arbitrary Discovery remains prohibited. Local no-network fixture transport is explicitly injected, never chosen by remote data.
3. Read a bounded decoded byte stream, enforce limits before/mid parsing, parse UTF-8 JSON with duplicate-key rejection and bounded depth/nodes/strings. Reject any ref keyword (`$ref`, `$dynamicRef`, `$recursiveRef`) or schema resolution directives (`$id`, `$schema`, `$anchor`, `$dynamicAnchor`, `$recursiveAnchor`) inside Domain-supplied opaque definitions in this profile; no ref resolver/network, inline local IDs are allowed. Never evaluate code, instructions, expressions, or regular expressions supplied in definitions until a subsequent strict bounded schema dialect contract explicitly permits them. Unknown/unvalidated payload definitions fail closed before Context becomes usable.
4. Validate outer Manifest Schema and exact Domain identity/version; ensure unique IDs, local references, capability subsets, intents targeting declared capabilities, revision consistency when known, and public-only policy. Do not infer permission from descriptions. Validate inline payloads using accepted [Resource](../resource/README.md) and [Intent](../intent/README.md) contracts and enforce their budgets before exposing Context. A malformed or unsupported declared definition/operation is rejected rather than guessed.
5. Effective permissions are the intersection of Registry resource+operation rules, declared Resource and Manifest capabilities, present Engine read policy (and actual Domain-side authorization at access). Unapproved advertised read operations are excluded; if default Intent does not resolve to a permitted supported operation, reject rather than invent alternative. Other unavailable Intents must be excluded from executable projection. No state changes (including GET endpoints with side effects), no arbitrary endpoint or cross-domain join, no auth bypass.
6. Build a single normalized immutable snapshot for this execution; pin digest and revisions. Before each operation verify current Registry/Engine policy and pinned immutable snapshot binding; known invalidation/change rejects. M0/M1/M2 fetch one Manifest per execution, no hidden refetch or re-resolve; this does not prove no mid-flight remote change. Domain result revision checks remain mandatory. Validate Plan and Resource result separately under later contracts; no privilege gained by Planner, cached content or fallback. No stale Context fallback in M1/M2. No automatic retry for Manifest during initial read path; on failure report explicit error.
7. Log correlation ID, domain ID, revisions, stage, error code and measured durations/limits; not full Manifest body, prompts, credentials, URL query or untrusted messages. External-facing errors provide safe categories without internal routes or raw upstream error text.

## Initial configurable upper limits
Defaults for contract fixtures and reference M0/M1 evaluation. Tightening is allowed if documented; widening needs explicit profile revision/review and fixtures. Actual platform CPU, memory, DNS/egress and time enforcement must be verified in M1/M3.
| Limit | Initial value |
| --- | --- |
| decoded Manifest bytes | 256 KiB |
| Registry config decoded bytes | 256 KiB |
| JSON depth (root=1) | 16 |
| total JSON value nodes (including root) | 20,000 |
| individual JSON string/key (UTF-8 bytes) | 8 KiB |
| resources/schemas/semantic definitions/intents | 32 each |
| Registry entries | 32 |
| read route rules per Domain | 64 |
| inline definition object immediate properties | 64 |
| external / JSON Schema $ref resolution | 0 |
| Manifest fetch (including body) | 2 seconds, also bounded by remaining request deadline |
| parsing + structure + semantic validation | 100 ms wall-clock target/guard; bounded input and deterministic work counters, no unbounded synchronous validator; terminate/refuse on budget exhaustion |
| Manifest retries | 0 |

Use limits on decoded data even with missing/inaccurate Content-Length. If time budget cannot interrupt validation safely, use deterministic step/operation budgets and measure wall time as a secondary guard; never advertise hard wall-time guarantee without runtime tests. No unsafe fallback on timeouts or invalid data.

## Error mapping (internal categories; [outward Error contract](../event/errors.md) adopted)
| Condition | Code |
| --- | --- |
| Invalid trusted configuration | REGISTRY_INVALID |
| Unknown/disabled Domain | DOMAIN_NOT_ALLOWED |
| Forbidden destination/path/redirect | DESTINATION_NOT_ALLOWED |
| Upstream status/media/transport failure | MANIFEST_FETCH_FAILED |
| Deadline exhausted | MANIFEST_TIMEOUT |
| Size/depth/nodes/validation budget exceeded | MANIFEST_LIMIT_EXCEEDED |
| Invalid JSON, duplicate keys, structural or semantic definition | MANIFEST_INVALID |
| Domain ID mismatch | DOMAIN_ID_MISMATCH |
| Unsupported common spec | UNSUPPORTED_SPEC_VERSION |
| Forbidden refs | MANIFEST_REFERENCE_NOT_ALLOWED |
| Registry/snapshot mismatch | CONTEXT_CHANGED |
| Default Intent unavailable or unauthorized operation | OPERATION_NOT_ALLOWED |
| Definition contract missing | CONTEXT_CONTRACT_UNAVAILABLE |

Do not proceed to AI or resource access if resolution fails. A structurally valid envelope is not a resolved context. No runtime security tests or actual domain registration/deployment are claimed here.


M0-R06–R08 acceptance gates are tracked in [review disposition](../../../docs/reviews/v0.1-m0-contract-review-2026-12-28.md). Remote DNS/egress and controlled HTTPS verification precede remote access; offline fixtures cannot establish their safety.
