# Modular, tenant-independent Lineage architecture

**Status:** implementation slice 1.0.0, core dashboard release remains 1.30.0

## Purpose

The product has two independently handoffable concerns:

1. **Frontend/presentation:** navigation, OS/Classic views, diagrams, drawers,
   accessibility, and portable HTML rendering.
2. **Import/analysis/read model:** source discovery, repository/BPMN/OpenAPI/
   order ingestion, deterministic evidence resolution, process/field/payload
   model construction, and export data packaging.

The existing generator still serves the current product. This change adds an
explicit boundary around it instead of rewriting the generator. That is the
smallest reversible change with the lowest regression risk.

## Contract boundary

`lineage_core/contracts.py` is the only shared data contract. A tenant-scoped
run is represented by `TenantScope` and `SourceManifest`; an analyzer returns
`AnalysisResult`; renderers receive `ReadModel`.

The `ReadModel` contains the analysis claims already resolved by the analysis
engine. It does not ask the UI to inspect source files. The process projection
preserves only the categories and steps explicitly supplied by the analyzer,
so a field/step cannot leak into another order category merely because a leaf
name matches.

## Import boundary

`lineage_core/sources.py` discovers the available input files and creates a
content-addressed manifest. It records family, relative path, size and SHA-256
only. It excludes generated output directories, VCS internals, node modules,
Python caches and credential/token/password files. Raw repository code,
Swagger documents and order values are not placed in the manifest.

The discovery adapter is replaceable. A future GitHub/GitLab adapter can emit
the same `SourceManifest` without changing the frontend or resolver.

## Analysis boundary

`LineageAnalyzer` is a protocol. The current implementation can be used
through `adapters/ExistingDashboardAnalyzer`; a future deterministic evidence
resolver can be introduced without changing the UI. The adapter verifies that
its result belongs to the imported manifest before publication.

`graph.py` assembles explicit BPMN/process nodes and edges without repairing
missing endpoints. `export_package.py` creates the one hashable envelope that
Excel and portable HTML should consume, so two renderers cannot silently drift
to different filtered datasets.

The separation preserves the rules documented in the truth-resolution
specification:

- full field identity and category scope, not leaf-name grouping;
- lifecycle evidence before origin/owner claims;
- conflicts and gaps remain explicit;
- current contract, observed profile and suggestion remain separate;
- renderers never manufacture claims.

## Multi-tenant storage and isolation

`TenantWorkspaceRegistry` maps every artifact to a validated triple:

```text
tenant_id / workspace_id / project_id
```

No module-level tenant state is used. Path traversal, separators, reserved
names and empty IDs are rejected. The pipeline writes `source-manifest.json`,
`read-model.json` and a deterministic portable payload below that triple.
Before analysis output is accepted, its `manifest_id` must equal the current
snapshot ID. This blocks cross-tenant or stale-snapshot publication.

Production deployment should add storage ACLs, encryption, retention and
per-tenant authentication at the hosting layer; the package provides the
application-level isolation key and validation.

## Frontend handoff

See `frontend/contract.json` and `frontend/README.md`. A frontend developer or
Copilot can work from a fixture `ReadModel` without access to Git repositories,
BPMN files, Swaggers or order examples. The current UI assets are referenced,
not copied, to prevent two divergent implementations.

## Backward compatibility and rollback

- `pom_lineage_dashboard.py`, Classic dashboard, Lineage OS variant and export
  endpoints are unchanged by default.
- The new package is opt-in through `python -m lineage_core` or an explicit
  pipeline integration.
- The legacy adapter passes a tenant run's `--output` to a per-run temporary
  directory; it never writes a shared repository-level `_lineage_output`, so
  concurrent tenants cannot overwrite one another through the bridge.
- Rollback is deleting the new package/docs and reverting its versioning pair;
  no legacy output file is replaced.
- Existing generated artifacts remain the source of truth for the current
  release until the adapter is deliberately enabled in a deployment.

## Acceptance criteria

- Two tenants with identical source bytes produce equal content hashes but
  distinct artifact paths.
- A tenant ID containing traversal/separators is rejected.
- Generated output and credential-like files do not enter a manifest.
- The read model retains only supplied categories/steps and does not infer
  claims from field names.
- The legacy dashboard and portable export regression suite remains green.
