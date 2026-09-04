# Publikálható szintetikus BPMN Lineage demo-adatgenerátor

## Cél

The generator produces a complete, fictional source pack that exercises the
same ingestion, lineage, payload, endpoint and UI/export paths as a real
project, without distributing production source material. It is a separate
tooling package; it does not change the Classic or Lineage OS truth resolver.

## Two-phase operation

### Bootstrap (optional, one time, private machine)

`bootstrap` scans a local source snapshot only to measure safe structural
statistics: file-extension counts, BPMN process/task/flow counts, OpenAPI
operation counts, order-document counts and approximate field slots. The
blueprint deliberately drops source paths, filenames, identifiers, names,
values and source text. A sensitive-token counter may be recorded, but never the
matched token or its location.

The original source tree is required only for this one command. Once the
blueprint is written, it can be moved to an isolated build machine and the
original repositories, BPMN files, Swagger files and order examples may be
deleted.

### Generate and validate (fully autonomous)

`generate` reads only the blueprint (or a built-in generic shape), a fictional
domain pack and a numeric seed. It never opens the old source path, invokes an
AI model, connects to GitHub/GitLab or resolves a credential. `all` runs
generation and validation as one operation and returns a non-zero exit code if
the output is not publishable.

Windows users can double-click `tools/run_demo_generator.cmd` for the same
fail-closed `all` operation. The launcher chooses the bundled Python runtime
when present, otherwise a `python.exe` on `PATH`, defaults to a fresh
`.runtime\\demo-generated-<domain>-<seed>` folder, and refuses a non-empty
destination so that stale or private files cannot enter the manifest.

## Generated pack contract

```text
demo_dataset/
├─ config/project.json
├─ pom-configs/application.yml
├─ pom-configs/endpoints.json
├─ pom-configs/_config_index/config_endpoints.json
├─ pom-repos/<fictional-service>/
│  ├─ pom.xml
│  ├─ src/main/java/... (DTOs, mapper, client, service, controller)
│  ├─ src/main/resources/application.yml
│  └─ src/main/resources/processes/*.bpmn + *.svg
├─ Swaggers/*.openapi.json
├─ orders/DEMO-*.json
├─ payloads/*.request.json + *.response.json
├─ expected_read_model/read_model.json
├─ expected_read_model/common_export_package.json
├─ manifest.json
├─ SECURITY_REPORT.md
└─ README.md
```

The source pack uses fictional systems, teams and `.demo.invalid` hosts. The
Java sources include explicit getter/setter mappings, typed DTO members,
validation annotations, HTTP client boundaries, configuration placeholders,
unit-test scaffolding and Maven metadata. BPMN files are valid BPMN 2.0 XML
with executable processes, ordered service tasks, sequence flows, custom demo
bindings and diagram interchange coordinates. OpenAPI documents contain
request/response schemas, required fields, formats, bounds and operation IDs.

The generated read model is tenant-scoped and follows
`frontend/contract.json`. It contains synthetic evidence and explicit
`synthetic_only` quality flags so it cannot be mistaken for production truth.

## Safety gates

The validator checks:

1. no reference-project names, tokens, credentials, private-key blocks or
   non-demo database/host URLs;
2. valid JSON, BPMN and OpenAPI syntax;
3. unique synthetic order IDs and field identity IDs;
4. manifest file inventory and SHA-256 hashes;
5. one explicit synthetic origin and owner per field identity;
6. tenant scope and `synthetic_only` read-model flags;
7. no raw source path or source content in the generated manifest/report.

Validation is fail-closed: a single issue makes the dataset unsuitable for
publication. `SECURITY_REPORT.md` contains gate statuses and rejection reasons,
never source excerpts.

## Reproducibility

The output is byte-deterministic for the same blueprint, domain and seed.
`manifest_id` is derived from those inputs and `content_hash` covers the sorted
generated file inventory. Different seeds produce a new, independently
traceable dataset.

## Built-in domains

`logistics`, `banking`, `pharma` and `starship` are included. A domain changes
only fictional vocabulary and field semantics; it cannot disable privacy or
schema gates. The generator can be extended with a new domain pack without
copying a production file.

## Deletion protocol

1. Run `bootstrap` on the private source snapshot.
2. Review the blueprint and confirm `raw_content_included=false` and
   `source_names_preserved=false`.
3. Delete or quarantine the original source tree.
4. Run `all` using only the blueprint and publish the generated directory after
   `SECURITY_REPORT.md` is PASS.
5. Keep the blueprint, generator version and seed with the demo release; never
   keep production source files in the public demo repository.

## Relationship to the dashboard

The generated `expected_read_model/read_model.json` and common export package
are the stable, source-independent handoff to the modular frontend. The
existing legacy dashboard generator can also scan the generated source groups
after its normal scanner pre-step, but it remains an optional compatibility
bridge. The demo generator itself never writes or modifies the production
`_lineage_output` directory.
