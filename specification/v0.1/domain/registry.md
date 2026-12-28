# Domain Registry — initial read-only profile

## Model
An Engine operator provisions and approves versioned configuration outside the untrusted client/AI/Domain input paths. No public registration endpoint, runtime self-registration, central registry service or DB is required. In M0/M1/M2 each execution uses the current validated configuration for its environment. Production not in this profile. Schema: [registry.schema.json](schemas/registry.schema.json). Example: [valid Registry](fixtures/valid/registry.json).

| Field | Meaning |
| --- | --- |
| registryVersion | Exact 0.1.0. |
| revision | Opaque configuration change ID; change when effective policy/settings change. |
| environment | local or staging, MUST equal the configured execution environment. |
| domains | <=32 distinct canonical domainIds, including disabled entries; duplicate ID is invalid. |
| domainId | Stable DNS-based logical identity, independent of configured HTTPS origin. No proof of ownership implied. |
| enabled | false denies all new execution for this ID. |
| origin / allowedOrigins | One exact HTTPS origin; allowedOrigins MUST equal the one origin in M0. |
| manifestPath | Exact absolute path on that origin; recommended /.well-known/nexgen.json. |
| transport / adapter / accessScope | https / rest / public-read-only only for this profile. |
| allowedOperations | Explicit resourceId+operation authorization and route mapping; unique pair, GET only. Empty list grants no resource access. |

## Canonical identity and destination checks
Domain ID must be canonical lowercase DNS labels (ASCII, optional already-canonical IDNA A-labels); no scheme, port, path, trailing dot, IP literals or ambiguous numeric addresses. Validate DNS labels/length and reject reserved/local/unsafe destinations for real network access. Registry entry origin must parse to precisely its serialized canonical HTTPS origin with DNS hostname, default port, no username/password/path (including trailing slash), query or fragment. No wildcard/subdomain inheritance, aliasing, URL credentials or arbitrary ports. The origin is explicitly operator-approved; it may differ from domainId. allowedOrigins must equal [origin] after exact checks; future multiple origin/profile support is not granted. Reject unsafe or noncanonical config rather than silently rewriting it. No user-supplied URL, Host header, manifest URL, or AI string determines destination.

Paths must be exact absolute paths without empty/dot/dot-dot segments, percent escapes, backslashes, query, fragment or control characters. Resource routes are explicit per resource+operation, not a directory-prefix wildcard. `resource.query` path has no placeholder; `resource.get` path has exactly one final `{id}` segment. Later Resource Contract defines identifier grammar and query encoding; build URL using approved origin/path plus validated encoded identifier or allowed query parameters, never concatenating raw input. Confirm final canonical origin/path still matches the intended approved route before network I/O. Registry does not grant arbitrary APIs through GET (domain operators must publish read-only endpoints; independently verify via fixtures/contract and domain authorization).

Credentials absent from this profile. Reject unknown fields, especially credential or client-supplied override fields. Local test double uses injected transport keyed by the same validated contract identity/origin with no actual network; Staging cannot select it via request or manifest. Real network access uses HTTPS and the approved origin. No Service Binding until a separately configured and validated optional transport is agreed between both operators (INFRA-0002).

## Lifecycle
Validate the entire Registry on load; invalid entries, duplicate keys, duplicate domain IDs or duplicate resource/operation rules fail configuration validation (not silently ignored). Registry acquisition is trusted deployment configuration; file path/storage are implementation details. Register and change through reviewed configuration and CI. Disable/remove using a new revision; new requests deny immediately upon loading that revision. Recheck current configuration and effective policy before executing operations; if snapshot differs, stop and resolve anew under the current configuration, not a fallback to previous permissions. No guarantee of distributed instantaneous revocation from versioned deployment alone; deployment convergence and operational controls need verification before public access. Local/Staging configuration, state and sources are separated; disallow production credentials or write endpoints.

Manifest can describe capabilities but cannot expand Registry permissions or supply the final operation URL. Operators can add domains with Registry/validated REST mapping changes without changing Core business logic; record such changes and effort for M2 IR-004.
