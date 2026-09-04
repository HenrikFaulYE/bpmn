"""Validation and privacy gates for generated demo source packs."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from parsers.bpmn_parser import parse_bpmn_file

_FORBIDDEN_TERMS = (
    "yettel",
    "2connect",
    "product ordering management",
    "product inventory",
    "customer orchestrator",
    "pom-source",
    "glpat-",
    "ghp_",
    "github_pat_",
    "begin rsa private key",
    "begin openssh private key",
    "authorization: bearer",
)
_SECRET_PATTERNS = (
    re.compile(r"(?i)bearer\s+[a-z0-9._-]{12,}"),
    re.compile(r"(?i)(password|secret|token)\s*[:=]\s*['\"][^'$\"]{8,}['\"]"),
    re.compile(r"(?i)(jdbc|postgres|mysql)://[^\s]+"),
    re.compile(r"[A-Za-z]:\\Users\\[^\\]+"),
)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_files(root: Path) -> list[Path]:
    return sorted(path for path in root.rglob("*.json") if path.name not in {"manifest.json"})


def _text_files(root: Path) -> list[Path]:
    return sorted(path for path in root.rglob("*") if path.is_file() and path.name not in {"manifest.json", "SECURITY_REPORT.md"} and path.suffix.lower() in {".json", ".xml", ".bpmn", ".svg", ".java", ".kt", ".yml", ".yaml", ".properties", ".md", ".xml"})


def _validate_openapi(path: Path) -> list[str]:
    issues: list[str] = []
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - exact parser error varies by Python
        return [f"{path.name}: invalid JSON ({exc})"]
    if not isinstance(document, dict) or not str(document.get("openapi", "")).startswith("3."):
        issues.append(f"{path.name}: missing OpenAPI 3 version")
    if not isinstance(document.get("paths"), dict) or not document["paths"]:
        issues.append(f"{path.name}: no operations")
    if not isinstance(document.get("components", {}).get("schemas"), dict):
        issues.append(f"{path.name}: missing component schemas")
    for server in document.get("servers", []):
        url = str(server.get("url", "")) if isinstance(server, dict) else ""
        if not url.endswith(".demo.invalid"):
            issues.append(f"{path.name}: non-demo server URL")
    return issues


def _validate_orders(root: Path) -> list[str]:
    issues: list[str] = []
    seen: set[str] = set()
    order_dir = root / "orders"
    for path in sorted(order_dir.glob("*.json")) if order_dir.is_dir() else []:
        try:
            order = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            issues.append(f"{path.name}: invalid order JSON ({exc})")
            continue
        human_id = order.get("humanReadableId") if isinstance(order, dict) else None
        if not isinstance(human_id, str) or not human_id.startswith("DEMO-"):
            issues.append(f"{path.name}: missing synthetic humanReadableId")
        if human_id in seen:
            issues.append(f"{path.name}: duplicate humanReadableId")
        if human_id:
            seen.add(human_id)
        if not isinstance(order.get("attributes"), dict):
            issues.append(f"{path.name}: missing attributes object")
    return issues


def _validate_bpmn(root: Path) -> list[str]:
    issues: list[str] = []
    for path in sorted(root.rglob("*.bpmn")):
        try:
            parsed = parse_bpmn_file(str(path))
        except Exception as exc:
            issues.append(f"{path.relative_to(root).as_posix()}: BPMN parse failed ({exc})")
            continue
        processes = parsed.get("processes", [])
        if len(processes) != 1:
            issues.append(f"{path.relative_to(root).as_posix()}: expected one process")
        if processes and (not processes[0].get("steps") or not processes[0].get("flows")):
            issues.append(f"{path.relative_to(root).as_posix()}: process has no steps or flows")
    return issues


def _validate_manifest(root: Path) -> list[str]:
    path = root / "manifest.json"
    if not path.exists():
        return ["manifest.json: missing"]
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"manifest.json: invalid JSON ({exc})"]
    issues: list[str] = []
    if manifest.get("source_free") is not True or manifest.get("raw_source_included") is not False:
        issues.append("manifest.json: source-free flags are not strict")
    listed = {str(item.get("path")): item for item in manifest.get("files", []) if isinstance(item, dict)}
    actual = {}
    for file in root.rglob("*"):
        if file.is_file() and file.name not in {"manifest.json", "SECURITY_REPORT.md"}:
            actual[file.relative_to(root).as_posix()] = file
    if set(listed) != set(actual):
        issues.append("manifest.json: file inventory differs from generated tree")
    for relative, file in actual.items():
        expected = listed.get(relative, {}).get("sha256")
        if expected and expected != _sha256(file.read_bytes()):
            issues.append(f"manifest.json: hash mismatch for {relative}")
    return issues


def validate_dataset(output_dir: str | Path, *, write_report: bool = True) -> dict[str, Any]:
    """Run privacy, structure and cross-file consistency gates."""

    root = Path(output_dir).resolve()
    issues: list[str] = []
    warnings: list[str] = []
    if not root.is_dir():
        return {"status": "FAIL", "output": str(root), "issues": ["output directory does not exist"], "warnings": []}

    for path in _text_files(root):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError as exc:
            issues.append(f"{path.relative_to(root).as_posix()}: unreadable ({exc})")
            continue
        lower = text.lower()
        for term in _FORBIDDEN_TERMS:
            if term in lower:
                issues.append(f"{path.relative_to(root).as_posix()}: forbidden production token {term!r}")
        for pattern in _SECRET_PATTERNS:
            if pattern.search(text):
                issues.append(f"{path.relative_to(root).as_posix()}: secret or private endpoint pattern detected")

    for path in sorted((root / "Swaggers").glob("*.json")) if (root / "Swaggers").is_dir() else []:
        issues.extend(_validate_openapi(path))
    issues.extend(_validate_bpmn(root))
    issues.extend(_validate_orders(root))
    issues.extend(_validate_manifest(root))

    read_model_path = root / "expected_read_model" / "read_model.json"
    if not read_model_path.exists():
        issues.append("expected_read_model/read_model.json: missing")
    else:
        try:
            model = json.loads(read_model_path.read_text(encoding="utf-8"))
            if model.get("scope", {}).get("tenant_id") != "demo-tenant":
                issues.append("read model: missing demo tenant scope")
            if model.get("analysis", {}).get("quality", {}).get("synthetic_only") is not True:
                issues.append("read model: synthetic_only quality flag missing")
            fields = model.get("analysis", {}).get("fields", [])
            field_ids = [field.get("id") for field in fields if isinstance(field, dict)]
            if len(field_ids) != len(set(field_ids)):
                issues.append("read model: duplicate field identity IDs")
            for field in fields:
                if not field.get("origin", {}).get("system") or not field.get("data_owner", {}).get("system"):
                    issues.append(f"read model: unresolved origin/owner for {field.get('id')}")
        except Exception as exc:
            issues.append(f"read model: invalid JSON ({exc})")

    status = "PASS" if not issues else "FAIL"
    report = {
        "schema_version": "demo-security-report/1.0",
        "status": status,
        "output": root.name,
        "source_free": not issues or not any("forbidden" in issue or "secret" in issue for issue in issues),
        "raw_source_included": False,
        "issues": sorted(set(issues)),
        "warnings": sorted(set(warnings)),
        "gates": {"privacy": not any("forbidden" in issue or "secret" in issue for issue in issues), "bpmn": not any("BPMN" in issue for issue in issues), "openapi": not any("OpenAPI" in issue for issue in issues), "orders": not any("order" in issue.lower() for issue in issues), "manifest": not any("manifest" in issue for issue in issues), "read_model": not any("read model" in issue for issue in issues)},
    }
    if write_report:
        lines = ["# Synthetic demo dataset security report", "", f"Status: **{status}**", "", "This report is generated from structural/privacy gates only. It does not contain source excerpts.", "", "## Gates", ""]
        for key, value in report["gates"].items():
            lines.append(f"- {key}: {'PASS' if value else 'FAIL'}")
        lines.extend(["", "## Issues", ""])
        lines.extend([f"- {issue}" for issue in report["issues"]] or ["- None"])
        (root / "SECURITY_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report
