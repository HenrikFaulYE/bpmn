"""Create a source-free structural blueprint from a local source snapshot.

Bootstrap is the only command that reads the original source tree.  It keeps
counts and shape statistics only; paths, names, values and source text are not
written to the blueprint.  Once the blueprint exists, ``generate`` does not
need the original tree at all.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

from .blueprint import DEFAULT_GENERATOR_VERSION, normalise_blueprint, save_blueprint

_EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    "_lineage_output",
    "_process_lineage_output",
    "_bpmn_process_output",
    "DASHBOARD",
    "outputs",
    "qa",
}

_SENSITIVE_TOKENS = (
    "yettel",
    "2connect",
    "product ordering management",
    "pom-",
    "glpat-",
    "ghp_",
    "private key",
    "begin rsa",
    "authorization: bearer",
)


def _walk(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        relative_parts = set(path.relative_to(root).parts)
        if relative_parts & _EXCLUDED_DIRS:
            continue
        yield path


def _read_text(path: Path, limit: int = 2_000_000) -> str:
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as handle:
            return handle.read(limit)
    except OSError:
        return ""


def _json_shape(path: Path) -> tuple[bool, int, int, int]:
    """Return is_json, field count, operation count and order-like flag."""

    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return False, 0, 0, 0
    if not isinstance(value, dict):
        return True, 0, 0, 0
    fields = 0
    if isinstance(value.get("properties"), dict):
        fields += len(value["properties"])
    if isinstance(value.get("paths"), dict):
        operations = sum(
            1
            for methods in value["paths"].values()
            if isinstance(methods, dict)
            for method in methods
            if method.lower() in {"get", "post", "put", "patch", "delete", "options", "head"}
        )
        return True, fields, operations, 0
    order_like = int(
        value.get("@type") in {"ProductOrder", "Order", "Shipment", "Transfer", "Mission"}
        or any(key in value for key in ("orderDate", "orderItem", "shipmentId", "transferId", "missionId"))
    )
    fields += len(value)
    return True, fields, 0, order_like


def _bpmn_shape(path: Path) -> tuple[int, int, int]:
    text = _read_text(path)
    if not text or "<process" not in text or "bpmn" not in text.lower():
        return 0, 0, 0
    processes = len(re.findall(r"<(?:bpmn2?:)?process\b", text))
    tasks = len(re.findall(r"<(?:bpmn2?:)?(?:task|serviceTask|userTask|callActivity)\b", text))
    flows = len(re.findall(r"<(?:bpmn2?:)?sequenceFlow\b", text))
    return processes, tasks, flows


def build_structural_blueprint(input_root: str | Path, *, domain: str = "logistics") -> dict[str, Any]:
    """Inspect a local tree and return a source-free shape blueprint."""

    root = Path(input_root).resolve()
    if not root.is_dir():
        raise ValueError(f"bootstrap input is not a directory: {root}")

    files = list(_walk(root))
    extension_counts = Counter((path.suffix.lower() or "[none]") for path in files)
    repository_roots = {part for path in files for part in path.relative_to(root).parts[:1] if "repo" in part.lower() or part.lower() in {"services", "modules"}}
    bpmn_files = 0
    process_count = 0
    task_count = 0
    flow_count = 0
    swagger_files = 0
    swagger_operations = 0
    json_files = 0
    order_examples = 0
    order_field_total = 0
    sensitive_hits = 0

    for path in files:
        suffix = path.suffix.lower()
        if suffix in {".bpmn", ".xml"}:
            p_count, t_count, f_count = _bpmn_shape(path)
            if p_count:
                bpmn_files += 1
                process_count += p_count
                task_count += t_count
                flow_count += f_count
        if suffix in {".json", ".yaml", ".yml"}:
            if suffix == ".json":
                is_json, fields, operations, order_like = _json_shape(path)
                json_files += int(is_json)
                swagger_files += int(is_json and operations > 0)
                swagger_operations += operations
                order_examples += order_like
                order_field_total += fields * order_like
            else:
                text = _read_text(path, 300_000)
                swagger_files += int("openapi:" in text or "swagger:" in text)
                swagger_operations += len(re.findall(r"^\s{2,}/[^:]+:\s*$", text, flags=re.MULTILINE))
        if suffix in {".java", ".kt", ".bpmn", ".yaml", ".yml", ".json", ".properties", ".xml"}:
            sample = _read_text(path, 200_000).lower()
            sensitive_hits += sum(sample.count(token) for token in _SENSITIVE_TOKENS)

    category_count = max(1, min(24, process_count or 4))
    steps_per_category = max(1, min(24, round(task_count / max(process_count, 1)) if process_count else 8))
    system_count = max(3, min(24, len(repository_roots) or 8))
    field_count = max(4, min(40, round(order_field_total / max(order_examples, 1)) if order_examples else 9))
    blueprint = normalise_blueprint(
        {
            "blueprint_version": "bpmn-lineage-demo-blueprint/1.0",
            "generator_version": DEFAULT_GENERATOR_VERSION,
            "domain": domain,
            "shape": {
                "repository_count": system_count,
                "bpmn_file_count": category_count,
                "process_count": category_count,
                "category_count": category_count,
                "steps_per_category": steps_per_category,
                "system_count": system_count,
                "swagger_spec_count": system_count,
                "operations_per_spec": max(2, min(12, round(swagger_operations / max(swagger_files, 1)) if swagger_files else 3)),
                "field_count": field_count,
                "order_example_count": max(4, min(200, order_examples or 8)),
                "payload_example_count": max(8, min(400, swagger_operations or 24)),
            },
            "source_profile": {
                "kind": "sanitised-structural-profile",
                "shape_only": True,
                "input_file_count": len(files),
                "extension_counts": dict(sorted(extension_counts.items())),
                "bpmn_process_count": process_count,
                "bpmn_task_count": task_count,
                "bpmn_flow_count": flow_count,
                "openapi_spec_count": swagger_files,
                "openapi_operation_count": swagger_operations,
                "order_example_count": order_examples,
                "order_field_observation_count": order_field_total,
                "sensitive_token_hit_count": sensitive_hits,
            },
        },
        domain=domain,
    )
    # Never retain the input path or a source filename.  The shape summary is
    # safe to move to another machine after the source tree is deleted.
    return blueprint


def bootstrap(input_root: str | Path, output_file: str | Path, *, domain: str = "logistics") -> Path:
    blueprint = build_structural_blueprint(input_root, domain=domain)
    return save_blueprint(output_file, blueprint)
