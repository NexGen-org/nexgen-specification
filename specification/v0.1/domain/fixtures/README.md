# Domain contract fixtures

[Valid Manifest envelope](valid/manifest.json) and [valid Registry](valid/registry.json) illustrate a synthetic commerce Domain; DNS names are examples only. [cases.json](cases.json) includes standalone test documents with expected outcome and stage. Schema acceptance means only the envelope is structurally valid, not that the opaque definitions are executable. The initial fixture intentionally leaves detailed Semantics/Intent payload examples to subsequent contracts.

## Verification record 2026-12-28
Draft 2020-12 schemas checked with Python jsonschema 4.26.0. All case documents produced expected **structural schema** outcomes: schema-stage accepts/rejections checked, registry/resolver cases passed structural validation as expected and are pending the corresponding semantic checks. This is a design-stage offline check, not an implementation test or conformance certification.

## Required runtime cases (M1/M2, not yet run)
Use the valid fixtures as setup, mutate one boundary/condition at a time, and assert no AI call/resource fetch on failed resolution. Fixture documents with stage registry/resolver must be rejected by their specified step, not by relying on schema validation only. Include:
- Unknown/disabled domain, client/AI URL override, wrong environment, duplicate keys, canonical ID/origin/path violations, origin/redirect mismatch, unsafe IP/DNS/egress incl. rebinding; no credential forwarding.
- Fetch non-200, wrong media type, invalid UTF-8, decoded payload >256 KiB, depth >16, node count >20,000, oversized strings/keys and validation timeout. Assert bounded work and zero Manifest retries.
- Unknown version, mismatched identity, dangling resource/schema/semantics/default-intent references, duplicates, capability mismatch, external/recursive refs, invalid inline payloads, definition-contract absent, no execution of instructions.
- Registry-denied read operation excluded and never executable, missing authorized default denied, any Action/POST/private data denied; trace approved path (query/get) only, revalidate effective permissions before I/O.
- Equal Revision with changed observed bytes, changed current Registry/Policy, cross-domain Context/cache isolation, same snapshot throughout execution. M1/M2 no cross-execution cache even if allowed; M3 explicit reuse/freshness/expiry/changed-policy/Plan dependency tests (IR-003).
- Local injected fixture transport only; independent approved HTTPS Domain integration in M2/Staging, record Core/Adapter/config change scope (IR-004).

再現する場合、Python 3 と `jsonschema==4.26.0` を用意し、リポジトリrootから `python specification/v0.1/domain/fixtures/verify-schema.py` を実行する。M1の実装CIやsemantic validatorの代替ではない。
