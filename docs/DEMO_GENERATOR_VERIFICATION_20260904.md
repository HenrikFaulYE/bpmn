# Demo generator verification — 2026-09-04

## Scope

This verification compares the offline synthetic generator with the current
repository-derived snapshot. It checks generation, privacy, structural
integrity, dashboard ingestion, cross-file references and content overlap.

## Executed runs

- Four built-in domains: `logistics`, `banking`, `pharma`, `starship`.
- Enterprise-shaped source-free pack: 16 categories, 16 systems, 16 BPMN
  processes, 20 steps/category, 16 Swagger specs, 8 operations/spec, 36
  fields/category, 100 order examples and 200 payload examples.
- All runs used the bundled Python runtime and no network or AI service.

## Results

| Gate | Result | Evidence |
|---|---|---|
| Generator + privacy validator | PASS | All four domains: no issues or warnings |
| Enterprise pack validator | PASS | `SECURITY_REPORT.md`, all six gates PASS |
| Read-model referential integrity | PASS | 576 fields, 320 steps, 96 endpoints, 1,920 mappings, 1,152 evidence records |
| Uniqueness | PASS | Scoped field IDs and step IDs are unique; every step payload resolves to an endpoint and fields |
| Synthetic markers | PASS | Tenant scope is `demo-tenant`; `synthetic_only=true` throughout |
| BPMN/OpenAPI operation parity | PASS | Every BPMN binding operation ID exists in the generated OpenAPI catalog |
| Legacy miniapp ingestion | PASS | Scanner completed with 414 artifacts, 128 declared fields, 1,152 mappings, 436 endpoints and 736 process-step rows |
| Legacy dashboard HTML generation | PASS | Classic, pro, control and OS HTML files generated; 16/16 BPMN/SVG pairs found |
| Source-content overlap | PASS | 433 generated files vs. 6,842 relevant original files; identical SHA-256 hashes: 0 |
| Forbidden-token scan | PASS | No Yettel/POM/2Connect/EPC/internal-host/credential/private-key matches in generated pack |
| Full repository regression suite | PASS | 155/155 tests in normal Windows runtime |

## Original-vs-synthetic scale reference

The existing production snapshot contains approximately 4,689 artifacts,
19,162 field rows, 920 mapping rows, 9,399 endpoint rows and 307 process-step
rows in `_lineage_output`. The enterprise synthetic pack contains fewer source
files by design, but it exercises every supported source family and produces a
larger, fully scoped lineage/read-model graph (576 fields and 1,920 mappings)
without copying production content. The generator caps are configurable through
the sanitised blueprint, so a public demo can be scaled without reopening the
original repositories.

## Compatibility finding

The generated `expected_read_model/read_model.json` is complete and follows
`frontend/contract.json`; it is the authoritative source-independent handoff
for the modular UI and portable export.

When the legacy `pom_lineage_dashboard.py` is pointed directly at the generated
source tree, HTML generation succeeds and the process/endpoint views populate.
Its legacy `field_export_index` can remain empty because that renderer expects a
scanner-produced `data_io` artifact, while the synthetic pack intentionally keeps
the canonical data in the read model. This is a legacy bridge limitation, not a
privacy or generation failure. The generated source pack must therefore be used
through the ReadModel handoff for the modular dashboard, or through the existing
explicit compatibility bridge when legacy export parity is required.

## Reproduction

```powershell
python -m demo_generator all --domain starship `
  --output .runtime/demo-verification-starship --seed 20260904

python -m demo_generator all --blueprint .runtime/demo-verification-enterprise-blueprint.json `
  --output .runtime/demo-verification-enterprise --seed 20260904

python pom_lineage_miniapp.py `
  --root .runtime/demo-verification-enterprise --no-ui

python pom_lineage_dashboard.py `
  --root .runtime/demo-verification-enterprise `
  --output .runtime/demo-verification-enterprise/dashboard-build `
  --config .runtime/demo-verification-enterprise/config/project.json
```

The generated directory is runtime output and is intentionally excluded from
the production `_lineage_output` path and from version control.
