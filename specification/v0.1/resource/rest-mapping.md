# Reference REST mapping — M0-R05

Normative refinement of [access](access.md), not a new adapter or transport. M1/M2 implement identity mapping against new reference REST mock domains, without domain-specific core code. The declared Resource field IDs, operators, typed values, sort order and pagination are identical on both sides. Custom API translation is deferred; an unsupported mapping fails closed.

| Logical operation | Registry rule | HTTP request | HTTP response |
| --- | --- | --- | --- |
| resource.query | exact resourceId + resource.query, GET, fixed path | GET approved origin/path with exactly one q parameter | 200 JSON queryResult |
| resource.get | exact resourceId + resource.get, GET, final {id} | GET approved origin/path with final validated/encoded ID, no query | 200 JSON result; missing record 404 |
 
q is compact UTF-8 JSON object with exactly filters, sort, pagination; encode as single percent-encoded query value, decode once. JSON scalar types, order of sort/predicate arrays and safe integer values preserved; no string coercion, extra keys, duplicate params/keys or implicit default/drop. No identity fields, arbitrary URL, code, credentials or fragments. Max URL 8 KiB; reject oversized or unknown mapping before I/O. Validate domain and operation against trusted Registry, current policy, validated Intent and resource capabilities; only approved route. Verify typed round trip, 200 envelope and independent Result Validator. No redirect. Domain 409 for stale collection -> CONTEXT_CHANGED; exactly get 404 -> RESOURCE_NOT_FOUND; other upstream failure -> RESOURCE_FETCH_FAILED unless timeout/invalid result/limit category. See [Error mapping](../event/errors.md).

M1 acceptance: independent mock server checks exact route, one q, typed values incl bool vs integer, filters/sort/pagination, full stable order with known external dataset, missing IDs and stale collection, response identity and rejection cases. Local/no-network fixture is not HTTP interoperability or actual egress proof. M2 second independent domain uses same identity adapter; review any custom mapping separately without modifying Core.
