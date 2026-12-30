# Fixed A2UI adapter and Web client profile
Core independent of UI protocol; Adapter consumes only validated presentation and trusted clientProfile, not raw Domain, arbitrary client-specified catalogs or AI output. Initial fixed profile nexgen-web-read-0.1.0: A2UI wire 1.0, Basic Catalog ID https://a2ui.org/specification/v1_0/catalogs/basic/catalog.json, client-owned theme nexgen-basic 0.1.0, ja-JP. Exact profile matching; no negotiation or mixed versions. This selects wire target and catalog; no remote retrieval. Official React SDK @a2ui/react 0.17.3 candidate (published package documents 1.0 support); install against its declared compatible @a2ui/web_core and React peers, pin exact resolved set in pnpm lockfile and upstream schema revision/digests before M1 Adapter accepts any surface. Do not assume web_core version equals renderer version. M0 source-doc verification only; installation and live interoperability not performed. If target cannot pass local wire/catalog/renderer conformance, stop and review profile (no silent downgrade). 
Sources: [A2UI v1.0](https://a2ui.org/specification/v1.0-a2ui/), [Basic Catalog guide](https://a2ui.org/specification/v1.0-basic-catalog-implementation-guide/), [Data binding](https://a2ui.org/concepts/data-binding/), [React SDK](https://www.npmjs.com/package/@a2ui/react). Upstream README status may lag current specification.

## Narrowed output
One fresh surface per accepted presentation, rendered atomically after complete validation (no streaming/diff). v1.0 createSurface with version 1.0, unique surfaceId, fixed catalogId, initial dataModel and components, root ID root. Use client-generated trusted lifecycle to remove old surface, reject stale responses; no surface mutation from Domain/AI. Adapter constructs static Column and Row with explicit children IDs, Card with child ID, Text with text binding; initial fixed Event profile uses trusted client shell only for interaction/navigation; Button/TextField/ChoicePicker and A2UI action bindings deferred to a subsequent approved profile. No arbitrary payload/handler. Initial rendering minimum is Text/Column/Row (stack uses Text/Column); comparison table uses explicit rows/columns without inferred values; responsive downgrade to stack. No templates, arbitrary catalog function calls (@call), RPC, per-component @catalogId, URLs, image/media, unsafe HTML/CSS, checks, external downloads, sendDataModel, dynamic theme/catalog, arbitrary component props or JS. Basic catalog includes more features than permitted here. Use preformatted trusted display strings in separate A2UI data model keyed by generated safe slots, @path bindings only to exact precomputed slot (no client/domain paths, no binding into raw internal state). Fixed labels also may use slots; no raw model metadata passed to client. No client editing of slots. Record ID displayed, revision/identity retained in authoritative current presentation and Event state binding; client selection cannot authorize reads.
 
Validate local upstream agent_to_renderer and common_types schemas plus fixed basic catalog (local composition), narrow property/component allowlist, graph, exact display-slot bindings and resulting semantic coverage. Schema version and renderer version are independent; full compatibility matrix and browser regression incl empty, missing, long text, compare, ordering, units, rejected inputs and semantic fallback required before M1. No current wire-conformance claim from offline Core fixtures. 

## Concrete wire mapping example (fragment, not complete successful presentation)
The following sample illustrates ID and slot binding only; it is deliberately not a full semantic presentation (a complete one must include all required fields, scope and notices). The adapter builds the entire surface before emitting it.

```json
{
  "version": "1.0",
  "createSurface": {
    "surfaceId": "surface-001",
    "catalogId": "https://a2ui.org/specification/v1_0/catalogs/basic/catalog.json",
    "components": [
      {
        "id": "root",
        "component": "Column",
        "children": [
          "field_001"
        ]
      },
      {
        "id": "field_001",
        "component": "Text",
        "text": {
          "@path": "/slots/s001"
        }
      }
    ],
    "dataModel": {
      "slots": {
        "s001": "商品価格: 89800 JPY (一括)"
      }
    }
  }
}
```
Use ASCII adapter-generated sequential slot and component IDs, no Domain strings as path segments. Component IDs and every component reference (Column/Row children and Card child) MUST satisfy the same ASCII subset of upstream A2UI 1.0 ComponentId: `^[A-Za-z_][A-Za-z0-9_]{0,127}(?![\s\S])` (1–128 characters, absolute end; root remains `root`). Generate IDs such as `text_001` or `field_001`; reject hyphens, dots, leading digits, non-ASCII and trailing control/newline characters; do not sanitize received IDs at runtime. Validate unique IDs and resolved references as part of graph validation. This applies only to component identity, not surfaceId, presentationId, Resource/record IDs, revision or data slots. The named `componentId` definition in the Event surface schema applies to all three component variants and their child references. One Text per visible semantic token (label and associated formatted value can be combined); group record blocks in Result order. For table use rows per field and cells in exact record order, with record ID/header association retained, or use stack fallback. Required notices before data, page continuation status after data. Exact slot values are derived only from validated Model, and each slot is bound once to its expected display position. A client shell may display navigation controls only as defined by [Event / Error / State](../event/README.md); no arbitrary A2UI function calls. 
