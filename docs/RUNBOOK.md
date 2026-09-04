Runbook - how to verify and run the project (local dev)

Prerequisites:
- Python 3.8+ on PATH
- pip install -r requirements.txt (no extra deps required for stdlib-only stubs)

Local verification commands:
- python -m tests.test_ingest
- python -m tests.test_graph
- python -m tests.test_search
- python -m tests.test_openapi
- python -m tests.test_bpmn
- python mapping/map_builder.py  # sample mapping run
- python release/gate_runner.py  # runs available checks and writes release/release_evidence.json

CI notes:
- Run tests in a matrix with Windows and Linux to validate path/encoding behaviors.
- After tests, run ingestion/ingest_runner.py to create snapshot under _lineage_output/snapshots.
- Collect release_evidence.json and attach as CI artifact for release gating.
