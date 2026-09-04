# ADR: Modular Monolith with explicit frontend and tenant pipeline boundaries

Status: Accepted (implemented incrementally)
Date: 2026-08-07
Updated: 2026-09-01

Context
-------
This ADR documents the modular monolith decision and is stored under docs for discoverability. See versioning records for iteration provenance.

Decision
--------
Adopt a modular monolith with well-defined worker boundaries (ingestion,
analysis, read-model, export) and an independent frontend carrier. The
`lineage_core` package is the first enforceable boundary: source manifests and
tenant scope enter through contracts, an analyzer returns an `AnalysisResult`,
and UI/export renderers consume a `ReadModel`/common export package. The legacy
generator remains a compatibility adapter until parity gates allow migration.
Prioritize modularity, clear service contracts and idempotent job APIs to enable
measured extraction into microservices if/when required.

Consequences
-----------
Pros: faster iteration, simpler local dev, lower early-stage ops cost, and a
frontend can be handed off without source repositories.
Cons: must enforce module boundaries, tenant ACLs and parity gates; the legacy
generator is still a large compatibility module during migration.

Migration path
--------------
- Provide versioned job contracts and idempotency keys.
- Track service interactions with audit logs to measure scaling needs.
- Keep tenant artifacts under a validated tenant/workspace/project path.
- Move the legacy analyzer behind `LineageAnalyzer` only after common-package
  hash, record-id and quality-count parity is proven.
- Treat `frontend/contract.json` as the presentation handoff ABI.

