# Dual-format portable export — five-iteration challenged plan

Status: implemented and verified in v1.10.0  
Target version: v1.10.0  
Scope: the Lineage Dashboard master surface and its Export modal only

## Non-negotiable invariants

1. Excel and HTML are renderers of one versioned, filtered export package model. Neither renderer may independently discover, filter, rename, infer or deduplicate business data.
2. A new export field, filter, role, type/length rule, payload link or semantic change is complete only when it is visible in every selected format and covered by parity tests.
3. HTML export is an offline artifact: it must work without the SaaS server, repositories, Swaggers or network access.
4. HTML export contains only the rows and derived payload structures in its selected export scope. It must not contain Git repository files, Swagger source documents, credentials, raw order examples or unrelated snapshot data.
5. Source code, OpenAPI and BPMN remain evidence sources. Payload examples may explain a shape, but must not invent lineage or resolve an otherwise ambiguous origin.
6. Every exported relationship has a stable identifier and provenance. Unresolved or non-unique matches are explicitly reported, never silently guessed.
7. The master dashboard stays the sole primary surface. Export remains a modal subfunction; it does not reserve permanent screen space.

## Iteration 1 — direct feature extension

### Plan

- Rename the dashboard action and modal from “Excel export” to “Export”.
- Add Excel, HTML and both format choices.
- Add an HTML endpoint that renders the same selected columns and filters as the workbook.
- Package HTML and a JSON file into a ZIP.

### Challenge

This creates two implementations that merely start from similar inputs. Filtering, deduplication, column labels, system roles and type/length inference can drift immediately. A `file://` HTML page also cannot reliably fetch a sibling JSON file, and the plan says nothing about payload-to-field navigation, provenance, PII, deterministic identifiers or future parity.

### Improvement carried forward

Introduce one common filtered data builder and make HTML self-contained while also shipping the canonical JSON alongside it.

## Iteration 2 — common filtered data and portable delivery

### Plan

- Extract current filtering into a reusable common builder.
- Build the Excel workbook and HTML document from the resulting object.
- HTML-only produces `index.html`, `data/export-data.json` and a manifest in one ZIP; both additionally contains the XLSX.
- Embed the same JSON inside HTML so it opens directly under `file://`.

### Challenge

A plain object is not yet an enforceable contract. It lacks schema versioning, stable entity IDs and explicit relationships. Embedded and external JSON can diverge. Payloads cannot be linked precisely without a current-snapshot crosswalk, and a ZIP without hashes gives weak auditability. Large unbounded HTML may freeze browsers.

### Improvement carried forward

Define a versioned package schema, derive stable IDs once, create a manifest with hashes, and generate a constrained payload crosswalk during snapshot generation.

## Iteration 3 — canonical package schema and payload crosswalk

### Plan

- Define `bpmn-lineage-export-package/1.0` containing metadata, selection, columns, field rows, system rows, inventory, quality, payloads and relationships.
- Generate a separate current-snapshot payload index from code DTOs, relevant OpenAPI operations and step evidence.
- Link fields to payload paths using exact canonical path/DTO evidence first; use leaf-name fallback only when the match is unique in the payload context.
- Add stable internal targets for fields, systems, steps, milestones, endpoints and payload paths.

### Challenge

Code-derived samples can recurse or become huge; real examples can leak values; leaf matching can misrepresent meaning; payloads can duplicate across steps and operations. Shipping every current payload would violate the “only displayed data” rule. Rendering thousands of rows at once would also make the offline HTML unusable.

### Improvement carried forward

Export only payloads related to selected rows, structural/redacted samples only, explicit match methods/confidence, bounded recursion, deduplicated payload identities and client-side paged/filtered views.

## Iteration 4 — security, performance and evidence precision

### Plan

- Escape all HTML and safely encode embedded JSON, including `</script>` sequences.
- Never include credentials, repository content, Swagger source text or raw order values.
- Carry evidence kind, source path/operation, trust tier and match method into the package.
- Add lazy table rendering, search, facets and hash-based internal navigation.
- Hash every ZIP member and document explicit exclusions in the manifest.

### Challenge

The feature can still regress if a future developer edits only one renderer or bypasses the package builder. “Looks equal” is not parity. Format download semantics, offline behavior, payload-link integrity and generated-workbook quality require executable gates. The legacy XLSX route also needs compatibility.

### Improvement carried forward

Make parity and offline verification release gates, preserve the legacy endpoint as an adapter, and encode the cross-format rule in permanent versioning governance.

## Iteration 5 — final implementation plan

### Architecture

1. Snapshot generation creates the existing field export index plus a compact payload index derived only from the current BPMN, repositories and relevant OpenAPI set.
2. The local export service validates one request and builds one immutable package model exactly once.
3. The Excel renderer, HTML renderer and count response consume that same package model.
4. Delivery modes are:
   - Excel: one `.xlsx` download;
   - HTML: one `.zip` containing `index.html`, `data/export-data.json` and `manifest.json`;
   - Both: the same ZIP plus `BPMN_Lineage_Export.xlsx`.
5. `index.html` contains the identical package JSON inline for guaranteed offline operation. The sibling JSON is the machine-readable/audit copy; byte-level semantic equality is tested.

### Offline HTML experience

- Overview, Fields, Systems, Steps/Milestones, Data quality and Payloads views.
- Search and meaningful facets without network calls.
- Hash routes and cross-links: field ↔ system role ↔ step/milestone ↔ endpoint ↔ payload path.
- Payload tree and formatted JSON structure with exported fields highlighted; every match shows its method and provenance.
- Empty and unresolved states are explicit and do not consume permanent master-dashboard space.

### Data and payload rules

- The common package contains only rows surviving the selected filters and deduplication rules.
- Payload inclusion requires a relationship to an exported step, endpoint, DTO/path or selected field identity.
- Generated samples use structural placeholders/defaults and bounded nesting; shared examples must already be redacted and may not expose original values.
- Exact canonical path/DTO matches are preferred. Unique leaf matches are labelled as such. Multiple candidates remain unresolved and visible in Data quality.
- HTML navigation never promotes a payload match into new lineage evidence.

### Verification gates

- Unit tests for format validation, stable IDs, ZIP integrity, manifest hashes, HTML escaping and payload matching.
- Contract parity test: Excel and HTML receive equal row sets, selected columns, ordering, role vocabulary, inferred types/lengths and quality findings.
- XLSX import/inspect/render with `@oai/artifact-tool`, including formula-error scan and all-sheet visual rendering.
- Offline browser test from the extracted ZIP: zero required network access, working tabs/search/hash links, payload-field highlight and collapsible details.
- Master dashboard regression/self-test, full Python test suite and release truth gate.

### Rollback

The legacy `/api/export-xlsx` route remains available and delegates to the common package builder. If portable export fails, HTML/both modes can be disabled without reverting the canonical XLSX path or snapshot schema. No repository, Swagger or order input is modified by export generation.

## Permanent change rule

Any future export change must be made first in the shared package schema/builder, then reflected by both renderers, then proven by parity tests. A changelog entry and paired versioning records must state why the contract changed, what both formats now show, and which regression gate proves equivalence.

## v1.11.0 implemented contract amendment

The original v1.10 plan described an inline copy plus a JSON sidecar. The implemented
v1.11 contract deliberately removes that duplication:

- `index.html` contains UI code and semantic tokens, but no second copy of the package;
- `data/export-data.html` carries the one gzip/base64 package and transfers it through a
  sandboxed iframe with source-checked `postMessage`, so extracted `file://` use remains
  offline and browsers that block local `.js` subresources still work;
- `manifest.json` hashes both members and the optional XLSX;
- one payload operation is exactly one OpenAPI integration + HTTP method + path;
- request and response/status schemas stay separate in HTML, while Excel exposes a
  compact operation sheet plus only proven field links; every unbound schema field is
  still preserved in the operation's structural JSON template;
- origin/path ambiguity is fail-closed (`AMBIGUOUS_CANONICAL_PATH`), never promoted to
  lineage;
- the workbook and HTML consume the same package and are checked for selected-column,
  field-row and quality-row parity.
