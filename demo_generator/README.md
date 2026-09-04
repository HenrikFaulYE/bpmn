# BPMN Lineage Demo Generator

The demo generator creates a complete, fictional input pack for public demos:
repository-shaped Java code, BPMN 2.0 processes, OpenAPI contracts, config,
payloads, order examples and a tenant-scoped `ReadModel`. It is intentionally
independent from the production source tree and uses only Python's standard
library plus the repository's small BPMN parser for validation.

## Safety model

The generator is deterministic and offline. It never connects to GitHub/GitLab
and never needs the original source tree after a blueprint has been created.
`bootstrap` stores shape statistics only: counts, averages and file-extension
histograms. It does not retain source names, paths, source text or order values.
`generate` then uses the blueprint, a fictional domain pack and a seed. The
validator blocks known production terms, secret patterns, non-demo hosts,
invalid BPMN/OpenAPI documents, duplicate order identifiers and inconsistent
read-model claims.

## Commands

From the project root:

```powershell
# Optional one-time local step. Run while the private source tree still exists.
python -m demo_generator bootstrap `
  --input . `
  --output .runtime/demo_blueprint.json `
  --domain logistics

# This command can run after the original source tree has been deleted.
python -m demo_generator all `
  --blueprint .runtime/demo_blueprint.json `
  --output .runtime/demo-logistics `
  --seed 20260904

# Or generate a fresh generic pack without bootstrap.
python -m demo_generator all `
  --domain banking `
  --output .runtime/demo-banking `
  --seed 42
```

When `--blueprint` is supplied, its sanitised domain is used automatically;
`--domain` is only needed to override it deliberately.

The output contains `manifest.json`, `SECURITY_REPORT.md`, `expected_read_model/`
and compatible source groups (`pom-repos`, `pom-configs`, `Swaggers`,
`orders`, `payloads`). `expected_read_model/read_model.json` follows the
tenant-independent frontend contract and can be used with a UI fixture without
shipping any source repository.

## Domain packs

Built-in fictional packs are `logistics`, `banking`, `pharma` and `starship`.
They change only vocabulary and domain semantics; the structural guarantees and
privacy gates remain the same.

For cross-machine handoff use the source-free enterprise blueprint at
`demo_generator/blueprints/public_demo_enterprise.json`. The detailed business
and technical contract, including AI-agent instructions, is documented in
`docs/DEMO_GENERATOR_HANDOFF.md`.

## Reproducibility and release gate

The same blueprint, domain and seed produce the same file bytes and manifest
ID. The `all` command is the recommended one-button operation: generation is
followed immediately by privacy, BPMN, OpenAPI, order, manifest and read-model
validation. A non-zero exit code means the dataset must not be published.

The generated pack is synthetic demonstration material, not a runtime truth
source. It must never be mixed into a production tenant snapshot.

### Windows one-click launcher

For a double-clickable, fail-closed entry point use
`tools/run_demo_generator.cmd`. It selects the bundled Python runtime when
available (or `python.exe` from PATH), writes to a fresh
`.runtime\\demo-generated-<domain>-<seed>` directory and invokes the same
`all` command. Pass optional PowerShell arguments such as
`-Domain banking -Seed 42 -Output C:\\Demo\\banking-pack`; an existing
non-empty output directory is rejected to prevent stale or private files from
being mixed into the manifest.
