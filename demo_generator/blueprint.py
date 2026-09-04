"""Sanitised structural blueprints for the offline demo generator."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .domains import get_domain_pack

BLUEPRINT_VERSION = "bpmn-lineage-demo-blueprint/1.0"
DEFAULT_GENERATOR_VERSION = "0.1.0"

_DEFAULT_SHAPE = {
    "repository_count": 8,
    "bpmn_file_count": 4,
    "process_count": 4,
    "category_count": 4,
    "steps_per_category": 8,
    "system_count": 8,
    "swagger_spec_count": 8,
    "operations_per_spec": 3,
    "field_count": 9,
    "order_example_count": 8,
    "payload_example_count": 24,
}

_CAPS = {
    "repository_count": 24,
    "bpmn_file_count": 24,
    "process_count": 24,
    "category_count": 24,
    "steps_per_category": 24,
    "system_count": 24,
    "swagger_spec_count": 24,
    "operations_per_spec": 12,
    "field_count": 40,
    "order_example_count": 200,
    "payload_example_count": 400,
}


def _int(value: Any, fallback: int, minimum: int = 1) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return fallback
    return max(minimum, parsed)


def normalise_blueprint(value: dict[str, Any], *, domain: str | None = None) -> dict[str, Any]:
    """Validate and constrain a blueprint without reading any source files."""

    if not isinstance(value, dict):
        raise ValueError("blueprint must be a JSON object")
    chosen_domain = str(domain or value.get("domain") or "logistics").strip().lower()
    get_domain_pack(chosen_domain)  # validate early
    raw_shape = value.get("shape") if isinstance(value.get("shape"), dict) else {}
    shape: dict[str, int] = {}
    for key, fallback in _DEFAULT_SHAPE.items():
        amount = _int(raw_shape.get(key), fallback)
        shape[key] = min(amount, _CAPS[key])
    # Keep the process model internally coherent even if a manually edited
    # blueprint has only one of the related counts.
    shape["bpmn_file_count"] = min(shape["bpmn_file_count"], shape["category_count"])
    shape["process_count"] = min(shape["process_count"], shape["category_count"])
    shape["swagger_spec_count"] = min(shape["swagger_spec_count"], shape["system_count"])
    raw_profile = value.get("source_profile") if isinstance(value.get("source_profile"), dict) else {}
    safe_profile: dict[str, Any] = {
        "kind": str(raw_profile.get("kind") or "generic-shape"),
        "shape_only": True,
    }
    for key in (
        "input_file_count",
        "bpmn_process_count",
        "bpmn_task_count",
        "bpmn_flow_count",
        "openapi_spec_count",
        "openapi_operation_count",
        "order_example_count",
        "order_field_observation_count",
        "sensitive_token_hit_count",
    ):
        try:
            safe_profile[key] = max(0, int(raw_profile.get(key, 0)))
        except (TypeError, ValueError):
            safe_profile[key] = 0
    extension_counts = raw_profile.get("extension_counts")
    if isinstance(extension_counts, dict):
        safe_extensions: dict[str, int] = {}
        for key, amount in extension_counts.items():
            key_text = str(key)
            if not re.fullmatch(r"\.[A-Za-z0-9._-]{1,12}|\[none\]", key_text):
                continue
            try:
                safe_extensions[key_text[:16]] = max(0, int(amount))
            except (TypeError, ValueError):
                continue
        safe_profile["extension_counts"] = dict(sorted(safe_extensions.items()))
    return {
        "blueprint_version": BLUEPRINT_VERSION,
        "generator_version": str(value.get("generator_version") or DEFAULT_GENERATOR_VERSION),
        "domain": chosen_domain,
        "shape": shape,
        "privacy": {
            "raw_content_included": False,
            "source_names_preserved": False,
            "source_values_preserved": False,
            "source_paths_preserved": False,
            "purpose": "fictional demo generation only",
        },
        "source_profile": safe_profile,
    }


def default_blueprint(domain: str = "logistics") -> dict[str, Any]:
    """Create a deterministic, source-free blueprint for a fictional domain."""

    value = {"domain": domain, "shape": dict(_DEFAULT_SHAPE)}
    return normalise_blueprint(value)


def load_blueprint(path: str | Path, *, domain: str | None = None) -> dict[str, Any]:
    source = Path(path)
    try:
        value = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid blueprint JSON: {source}: {exc}") from exc
    return normalise_blueprint(value, domain=domain)


def save_blueprint(path: str | Path, value: dict[str, Any]) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(normalise_blueprint(value), ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target
