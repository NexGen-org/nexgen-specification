# Resource, Schema and Semantics

## Identity, version and common envelope
A Resource declaration in the Manifest is a collection/typed resource definition, not a record. The logical record identity is (domainId, resourceId, id); ID is case-sensitive, immutable within collection, URL-safe ASCII matching ^[A-Za-z0-9][A-Za-z0-9_-]{0,127}$; never reuse an ID for a different logical record. No encoded slashes, dots, URL or arbitrary path. domainId, resourceId, type, schemaId, semanticsId match the pinned validated Manifest definition exactly. Common fields in a normalized operation response:
| Field | Contract |
| --- | --- |
| specVersion | Exact 0.1.0 |
| domainId, resourceId, type | Manifest declared identity/type |
| manifestRevision | Pinned Context revision |
| schemaId, schemaVersion | Declared schema ID + exact version |
| semanticsId, semanticRevision | Declared semantics ID + exact revision |
| visibility | public only; declaration is not proof of absence of private data |
| id, revision, data | Record ID, opaque authoritative Resource Data Revision, Domain-specific flat object |

The detail result includes all common and record fields. Query result uses common identity/metadata once, compact items containing id/revision/data, collectionRevision and page; expand into the same logical record envelope on consumption. Never silently swap between Domain/collection or infer missing identity/version/data. Domain MUST provide stable record revision and update it when record values change; revisions are opaque, not timestamps or ordered. Trusted Adapter may normalize/pin verified metadata from declared mapping and observed upstream contract; MUST NOT fabricate missing record/collection revisions or replace a mismatched upstream revision. No assertion of snapshot consistency across multiple unrelated get calls; report separate observed revisions, do not claim transaction consistency. For compare/list/detail preserve record identities and revisions. Domain remains actual data authority. No cross-execution cache in M1/M2; public and explicitly allowed cache in later M3/M4 only per Manifest and current policy.

## Restricted JSON Schema (dataSchema)
The Manifest schema envelope is unchanged. Each schemas[id].definition must validate against dataSchema in the trusted [resource schema](schemas/resource.schema.json), then be checked semantically before compiling. This is a restricted Draft 2020-12-compatible schema subset, not arbitrary JSON Schema. No custom vocabulary, references, schema resolution directives, pattern, combinators, arrays, nested object, nullable types, floating point or executable code. Reject unknown keys, duplicate JSON keys, invalid Unicode (including lone surrogates), non-finite numeric values and unbounded work. Object keys use existing lower-case ASCII identifier grammar; 1..32 properties; required list nonempty and unique, every required property declared; additionalProperties must be false. Optional properties may be absent, not null. Each required value must be present. Field constraints:
- string: maxLength mandatory 1..2048 Unicode code points, optional nonempty distinct enum (<=32). Each enum value satisfies maxLength and byte limits.
- integer: exact mathematical integers in safe interoperable range -9007199254740991..9007199254740991; optional minimum/maximum, minimum <= maximum; optional nonempty distinct enum (<=32), all within bounds. Validate number token without rounding or lossy coercion; reject out-of-range or fractional values. Integral representations normalize to canonical integer. Booleans not numbers.
- boolean: exactly true/false; no conversion from strings or numbers.
All instances obey byte/depth/node budgets in access contract. Apply restricted schema via offline/local predetermined validator after validating definition; reject unknown data fields, never coerce or silently strip. Domain may normalize its API fields with vetted mappings; Core never assumes field names price/name/etc.

## Semantics (semantics.definition)
The definition has fields (map) and query (separate capability subsection). No outer Manifest change. Exactly one semantic entry per declared data field; no dangling/extra field. One required nonempty string field has role=primary-label; other fields need no role. Labels are plain text, max 128 code points; never execute descriptions or treat them as instructions. Domain-specific meaning is determined by field ID+label and Context; common kinds establish type/unit/basis, not universal ontology.
| kind | Schema type | additional fields |
| --- | --- | --- |
| text | string | optional role=primary-label |
| category | string | schema enum required |
| boolean | boolean | none |
| money | integer | currency=JPY, scale=0, basis=one-time or per-month |
| quantity | integer | unit=item,m2,m,kg,g; scale=0..6 |
Each field requires label and kind; unknown properties/kinds rejected. Initial JPY-only profile and small unit set deliberately scoped to EC and real-estate; currency/units can be extended via agreed subsequent profile, not arbitrary free strings. Money/quantity are integer coefficients of 10^(-scale) in the declared unit; exact bounded integer arithmetic or decimal arithmetic only; no float-rounding substitution. M0 does not perform conversion, FX, or implicit comparison across different currency/unit/scale/basis. Same kind alone does not establish concept equivalence; compare within the same declared field and pinned context, not arbitrary cross-field or cross-domain comparison. If additional distinctions (tax, floor/land area, recurring fees etc.) are necessary to interpret a condition, the Domain must define separate explicitly labeled fields with sufficient meaning; ambiguous or unsupported Intent is not executable. The accepted [Intent contract](../intent/README.md) carries mandatory semantic constraints; Plan/Result/UI enforcement remains subsequent work. No AI-only inference of amounts, units or contractual terms. Render actual values with their declared unit/basis and plain-text labels.

## Query capability metadata
semantics.definition.query contains filterable (map field -> nonempty unique operator list) and sortable (unique array of fields), both may be empty. Entries must be declared required fields (no missing/null comparison in M0). Each operator must fit kind:
| kind | supported filters | sort |
| --- | --- | --- |
| text | eq,contains,in | yes |
| category | eq,in | yes |
| boolean | eq,in | no |
| money / quantity | eq,gt,gte,lt,lte,in | yes |
This is a declaration, never authority; effective field/operator and sort permissions are intersection with Registry operation, validated Adapter field mapping and Engine policy. Same field IDs used in Schema/Query; no JSON pointers, arbitrary expressions or paths. For get-only resource, query metadata may be empty; query still denied if not effectively allowed. Unavailable capabilities are not executable. Domain/Engine MUST reject incompatible Schema/Semantics or unsupported declarations before projection to Planner. Raw untrusted definitions never passed wholesale to AI. Intent definition follows the separate adopted [Intent Contract](../intent/README.md).
