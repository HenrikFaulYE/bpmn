#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
POM Lineage Dashboard — unified, standalone dashboard generator.

Reads outputs of the existing scanners (`pom_lineage_miniapp.py`,
`pom_process_lineage_framework.py`, `pom_bpmn_process_mapper.py`) from the
following folders, in priority order:

    <root>/_bpmn_process_output/process_model.json
    <root>/_process_lineage_output/process_lineage_index.json
    <root>/_lineage_output/lineage_index.json
    (and their CSV companions as fallback)

It merges everything into one enriched model, reconstructs JSON payloads
from DTO field declarations, builds a field-level lineage index, and emits
a single self-contained dashboard HTML with:

    - BPMN-style clickable process flow
    - Sankey-style field data flow
    - Component / integration map
    - Field lineage tracer

Plus four "deep dive" buttons (data mapping, data loader, dataflow,
evidence explorer) and a top-bar field selector that highlights where the
chosen field is produced and where it travels across steps and systems.

The HTML is fully standalone — no CDN, no server, embedded JSON + JS + CSS.

Usage:
    python pom_lineage_dashboard.py --root C:\\work\\mapping\\automation\\pom-repos
    python pom_lineage_dashboard.py --root C:\\work\\mapping\\automation\\pom-repos --open

Outputs are written to:
    <root>/_lineage_output/
        dashboard.html
        dashboard_index.json
        payloads.json
        field_lineage.json

Python 3.10+, standard library only.
"""

from __future__ import annotations

import argparse
import base64
import csv
import gzip
import io
import json
import os
import re
import sys
import time
import webbrowser
from collections import defaultdict, OrderedDict
from pathlib import Path
from typing import Any, Iterable

# ---------------------------------------------------------------------------
# Shared utilities (logger + IO helpers + CSV limit). Single source of truth in
# _pom_common; see that module. CSV size limit raised here (evidence cells huge).
# ---------------------------------------------------------------------------
from _pom_common import (
    get_logger as _get_logger,
    raise_csv_field_limit as _raise_csv_field_limit,
    read_text_or_empty as _common_read_text,
    safe_json_load as _common_json_load,
)

log = _get_logger("pom.dashboard")
_raise_csv_field_limit()


def _replace_generated_file(temp: Path, target: Path, *, attempts: int = 20) -> None:
    """Atomically publish a generated file despite transient Windows readers.

    Browser previews and antivirus scanners can briefly open a newly written
    multi-megabyte HTML file without delete sharing.  Retrying PermissionError
    keeps the atomic contract; other I/O failures still fail immediately.
    """
    for attempt in range(attempts):
        try:
            os.replace(temp, target)
            return
        except PermissionError:
            if attempt + 1 >= attempts:
                raise
            time.sleep(0.15)


def _write_json_stream(path: Path, value: Any, *, indent: int | None = None) -> None:
    """Write large generated JSON atomically without a second full-size string."""
    temp = path.with_name(path.name + ".tmp")
    encoder = json.JSONEncoder(
        ensure_ascii=False,
        indent=indent,
        separators=None if indent is not None else (",", ":"),
        default=str,
    )
    try:
        with temp.open("w", encoding="utf-8", newline="") as handle:
            for chunk in encoder.iterencode(value):
                handle.write(chunk)
        _replace_generated_file(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


# ---------------------------------------------------------------------------
# Project profile (GENERIC). All domain knowledge below — order/process
# categories, integration names + keywords, URL→integration rules, BPMN task /
# subprocess → component maps and the OpenAPI spec→integration map — is loaded
# from a project profile (config/project.json, or the bundled default that
# reproduces the original reference project). The engine itself is
# project-agnostic: point --config at your profile and drop your sources /
# swaggers / config index into the configured sub-folders. See app_config.py
# and config/README.md.
#
# These module-level globals keep their original names so the rest of this file
# is untouched; main() reloads CONFIG against the actual --root/--config and
# reassigns them before any analysis runs.
# ---------------------------------------------------------------------------
from app_config import load_config as _load_app_config, AppConfig as _AppConfig
from field_excel_export import build_field_export_index, ui_contract
from order_examples import load_order_example_profiles
from product_help import load_product_help

CONFIG: _AppConfig = _load_app_config(verbose=False)

KNOWN_ORDER_CATEGORIES = CONFIG.order_categories
KNOWN_INTEGRATIONS = CONFIG.integrations
INTEGRATION_KEYWORDS = CONFIG.integration_keywords

# Java/Spring class-name → HTTP method hint when no annotation found.
HTTP_METHOD_BY_ANN = {
    "GetMapping": "GET",
    "PostMapping": "POST",
    "PutMapping": "PUT",
    "DeleteMapping": "DELETE",
    "PatchMapping": "PATCH",
    "RequestMapping": "ANY",
}

JAVA_TYPE_PRIMITIVES = {
    "string": '""',
    "char": '""',
    "boolean": "false",
    "byte": "0",
    "short": "0",
    "int": "0",
    "integer": "0",
    "long": "0",
    "float": "0.0",
    "double": "0.0",
    "bigdecimal": "0.0",
    "biginteger": "0",
    "uuid": '"00000000-0000-0000-0000-000000000000"',
    "date": '"1970-01-01"',
    "localdate": '"1970-01-01"',
    "localdatetime": '"1970-01-01T00:00:00"',
    "offsetdatetime": '"1970-01-01T00:00:00Z"',
    "zoneddatetime": '"1970-01-01T00:00:00Z"',
    "instant": '"1970-01-01T00:00:00Z"',
    "object": "{}",
    "void": "null",
}


# ---------------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------------

def safe_read_text(path: Path) -> str:
    # Delegates to the shared encoding-fallback reader (which logs on failure).
    return _common_read_text(path)


def safe_load_json(path: Path) -> Any:
    # Delegates to the shared JSON loader (logs context instead of swallowing).
    return _common_json_load(path)


def safe_load_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    raw = safe_read_text(path)
    if not raw.strip():
        return []
    # Tolerate both semicolon and comma delimiters.
    delim = ";"
    head = raw[:4096]
    if head.strip():
        try:
            delim = csv.Sniffer().sniff(head, delimiters=";,\t").delimiter
        except csv.Error:
            # Sniffer could not decide — fall back to a count heuristic and log it.
            first_line = head.split("\n", 1)[0]
            delim = ";" if first_line.count(";") >= first_line.count(",") else ","
            log.debug("CSV delimiter sniff failed for %s; using '%s'", path, delim)
    reader = csv.DictReader(io.StringIO(raw), delimiter=delim)
    rows: list[dict] = []
    for row in reader:
        rows.append({(k or "").lstrip("\ufeff").strip(): (v if v is not None else "") for k, v in row.items()})
    return rows


# NOTE: this normalization intentionally folds to EMPTY (no spaces) — distinct
# from _pom_common.normalize_token which folds to a single space. Keep it local
# so existing step/field/category matching keys are unchanged.
def normalize_token(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (value or "").lower())


def infer_integration(text: str) -> str:
    norm = normalize_token(text)
    best = ""
    best_score = 0
    for name, keys in INTEGRATION_KEYWORDS.items():
        score = 0
        for key in keys:
            if normalize_token(key) in norm:
                score += len(key)
        if score > best_score:
            best = name
            best_score = score
    return best


def confidence_class(value: float) -> str:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "low"
    if v >= 0.75:
        return "high"
    if v >= 0.5:
        return "med"
    return "low"


# ---------------------------------------------------------------------------
# Unified data model. We use plain dicts to keep JSON serialization trivial.
# ---------------------------------------------------------------------------

_DASHBOARD_VERSION = "1.30.0"


def empty_model() -> dict:
    return {
        "root": "",
        "generated_at": "",
        "schema_issues": [],
        "dashboard_version": _DASHBOARD_VERSION,
        "categories": [],         # list of {name, step_count, confidence_avg}
        "steps": [],              # list of step dicts (see normalize_step)
        "components": [],         # list of {name, integrations, endpoint_count, field_count}
        "integrations": [],       # list of {name, repos, endpoint_count, step_count}
        "endpoints": [],          # list of endpoint dicts
        "fields": [],             # list of field dicts
        "mappings": [],           # list of mapping dicts
        "data_io": [],            # step→field/endpoint association rows
        "artifacts": [],          # list of file/class artifacts
        "payloads": {},           # class_name -> {kind, fields:[{name,type,alias,nested?}]}
        "step_payloads": {},      # step_id -> {endpoints:[…], request:{}, response:{}}
        "field_lineage": {},      # normalized field key -> {occurrences, mapping_in, mapping_out, endpoints, steps}
        "bpmn_svgs": {},          # category_name -> {svg_path, svg_content, annotations:{label_norm:[texts]}}
        "known_categories": KNOWN_ORDER_CATEGORIES,
        "known_integrations": KNOWN_INTEGRATIONS,
    }


def discover_bpmn_svg_pairs(roots: list[Path]) -> dict[str, dict]:
    """Find BPMN files, extract their category + annotation map, and pair them
    with the corresponding SVG render so the dashboard can embed the actual
    visual diagram per category.

    Returns: { category_name: {
        svg_path: str,
        svg_content: str (UTF-8),
        bpmn_path: str,
        annotations: { normalized_label: [annotation_text, ...] },
        labels: [ordered list of subprocess/task names from the BPMN],
    } }
    """
    from xml.etree import ElementTree as ET

    out: dict[str, dict] = {}
    # Build candidate file lists.
    bpmn_files: list[Path] = []
    svg_files: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        for p in root.rglob("*.bpmn"):
            if "_lineage_output" in str(p) or "_bpmn_process_output" in str(p) or "_process_lineage_output" in str(p):
                continue
            bpmn_files.append(p)
        for p in root.rglob("*.svg"):
            if "_lineage_output" in str(p) or "_bpmn_process_output" in str(p) or "_process_lineage_output" in str(p):
                continue
            svg_files.append(p)

    def _stem_norm(p: Path) -> str:
        # Strip extension + common suffix markers + non-alnum, lowercase.
        stem = p.stem.lower()
        stem = re.sub(r"[\s()_\-]+", "", stem)
        stem = re.sub(r"v\d+$", "", stem)  # drop trailing -v2 / _v2
        return stem

    svg_by_stem: dict[str, list[Path]] = defaultdict(list)
    for s in svg_files:
        svg_by_stem[_stem_norm(s)].append(s)

    for bpmn in bpmn_files:
        try:
            raw = bpmn.read_bytes()
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("cp1250", errors="replace")
        try:
            xml_root = ET.fromstring(text)
        except ET.ParseError:
            continue

        # Find process name = category
        category = None
        for el in xml_root.iter():
            tag = el.tag.split("}")[-1].lower()
            if tag == "process":
                nm = (el.attrib.get("name") or "").strip()
                if nm:
                    category = nm
                    break
        if not category:
            # Fall back to filename heuristic.
            for cat in KNOWN_ORDER_CATEGORIES:
                if normalize_token(cat) in normalize_token(bpmn.stem):
                    category = cat
                    break
            if not category:
                continue

        # Extract subprocess/task id→name, annotation id→text, associations.
        named: dict[str, str] = {}
        annotations: dict[str, str] = {}
        assocs: list[tuple[str, str]] = []
        ordered_labels: list[str] = []
        for el in xml_root.iter():
            tag = el.tag.split("}")[-1].lower()
            eid = el.attrib.get("id", "")
            if tag in {"subprocess", "callactivity", "task", "servicetask",
                       "usertask", "scripttask", "sendtask", "receivetask",
                       "businessruletask", "manualtask"}:
                nm = (el.attrib.get("name") or "").strip()
                if eid and nm:
                    named[eid] = nm
                    ordered_labels.append(nm)
            elif tag == "textannotation":
                txt = ""
                for c in el:
                    if c.tag.split("}")[-1].lower() == "text":
                        txt = "".join(c.itertext()).strip()
                if eid and txt:
                    annotations[eid] = txt
            elif tag == "association":
                s = el.attrib.get("sourceRef", "")
                t = el.attrib.get("targetRef", "")
                if s and t:
                    assocs.append((s, t))

        # Build label_norm -> [annotation_texts]
        ann_map: dict[str, list[str]] = defaultdict(list)
        for s, t in assocs:
            ann_id, label_id = (None, None)
            if s in annotations and t in named:
                ann_id, label_id = s, t
            elif t in annotations and s in named:
                ann_id, label_id = t, s
            if ann_id and label_id:
                key = normalize_token(named[label_id])
                if key:
                    ann_map[key].append(annotations[ann_id])

        # Find matching SVG.
        bpmn_stem = _stem_norm(bpmn)
        matched_svgs = svg_by_stem.get(bpmn_stem, [])
        if not matched_svgs:
            # Try fuzzy: any svg stem startswith / endswith bpmn stem
            for stem, svs in svg_by_stem.items():
                if stem and (stem.startswith(bpmn_stem[:20]) or bpmn_stem.startswith(stem[:20])):
                    matched_svgs = svs
                    break
        svg_content = ""
        svg_path = ""
        if matched_svgs:
            svg = sorted(matched_svgs, key=lambda p: -p.stat().st_size)[0]
            svg_path = str(svg)
            try:
                svg_content = svg.read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                svg_content = svg.read_bytes().decode("cp1250", errors="replace")

        # Keep richest entry per category (largest BPMN if duplicates).
        prev = out.get(category)
        if prev and len(prev.get("svg_content") or "") > len(svg_content):
            continue
        out[category] = {
            "svg_path": svg_path,
            "svg_content": svg_content,
            "bpmn_path": str(bpmn),
            "annotations": dict(ann_map),
            "labels": ordered_labels,
        }
    return out


# ---------------------------------------------------------------------------
# Loaders for the three known output formats.
# ---------------------------------------------------------------------------

def _assert_columns(rows: list[dict], required: set[str], source_name: str) -> list[str]:
    """Check that the first non-empty row has all required keys. Returns the
    list of missing column names (empty list means contract satisfied)."""
    if not rows:
        return sorted(required)
    sample = rows[0]
    missing = sorted(c for c in required if c not in sample)
    if missing:
        print(f"  warn: {source_name} missing expected columns: {missing}", file=sys.stderr)
    return missing


def load_miniapp(folder: Path) -> dict | None:
    """Loads `<folder>/lineage_index.json` (output of pom_lineage_miniapp.py)."""
    idx = safe_load_json(folder / "lineage_index.json")
    if idx is None:
        # Fallback to CSVs.
        if not any((folder / n).exists() for n in ("fields.csv", "endpoints.csv", "mappings.csv")):
            return None
        idx = {
            "root": str(folder.parent),
            "artifacts": safe_load_csv(folder / "artifacts.csv"),
            "fields": safe_load_csv(folder / "fields.csv"),
            "endpoints": safe_load_csv(folder / "endpoints.csv"),
            "mappings": safe_load_csv(folder / "mappings.csv"),
            "process_steps": safe_load_csv(folder / "process_steps.csv"),
        }
    return idx


def load_framework(folder: Path) -> dict | None:
    idx = safe_load_json(folder / "process_lineage_index.json")
    if idx is None:
        if not any((folder / n).exists() for n in ("process_steps.csv", "step_data_io.csv")):
            return None
        idx = {
            "root": str(folder.parent),
            "steps": safe_load_csv(folder / "process_steps.csv"),
            "fields": safe_load_csv(folder / "fields.csv"),
            "mappings": safe_load_csv(folder / "mappings.csv"),
            "endpoints": safe_load_csv(folder / "endpoints.csv"),
            "step_data_io": safe_load_csv(folder / "step_data_io.csv"),
            "artifacts": safe_load_csv(folder / "artifacts.csv"),
        }
    return idx


def load_mapper(folder: Path) -> dict | None:
    pm = safe_load_json(folder / "process_model.json")
    if pm is None and not any((folder / n).exists() for n in ("process_steps.csv", "step_io.csv")):
        return None
    return {
        "process_model": pm,
        "process_steps": safe_load_csv(folder / "process_steps.csv"),
        "step_io": safe_load_csv(folder / "step_io.csv"),
        "endpoints": safe_load_csv(folder / "endpoints.csv"),
        "field_candidates": safe_load_csv(folder / "field_candidates.csv"),
        "mappings": safe_load_csv(folder / "mappings.csv"),
        "artifacts": safe_load_csv(folder / "artifacts.csv"),
    }


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------

# Tokens that mark a step as belonging to an error / abort / cancel branch.
# Used by the dashboard's "happy path only" filter to dim or hide them.
ERROR_PATH_TOKENS = (
    "error", "errror", "abort", "cancel", "fail", "failed", "stuck",
    "timeout", "retry", "restart", "reject", "rollback", "compensation",
    "dup-error",
    # The user explicitly excluded these from the establishment / happy path:
    # Terminate/Release belong to abort cleanup; Appointment-change is
    # conditional, not part of the main establishment flow.
    "terminate", "release",
)
ERROR_PATH_EXACT = {"failed", "timeout", "abort", "error"}
# These full-phrase matches mark conditional / optional / cleanup branches
# that should NOT appear in the establishment happy path.
ERROR_PATH_PHRASES = (
    "change appointment",
    "appointment change",
)


def classify_path_kind(name: str) -> str:
    """Heuristic happy-vs-error classification of a BPMN step by name."""
    n = (name or "").lower().strip()
    if not n:
        return "neutral"
    if n in ERROR_PATH_EXACT:
        return "error"
    for phrase in ERROR_PATH_PHRASES:
        if phrase in n:
            return "error"
    for tok in ERROR_PATH_TOKENS:
        if tok in n:
            return "error"
    return "happy"


# BPMN granularity classification:
# - "task"       : individual service / user task — typically named "POM st-..."
# - "event"      : start / success / failed / timeout markers and similar small
#                  flow markers that are not real activities
# - "subprocess" : the top-level subprocess / call-activity boxes that show up
#                  on the rendered BPMN diagram (Customer Administration,
#                  Resource Allocation, Wholesale Partner Order Creation, etc.)
_EVENT_NAMES = {"start", "end", "success", "failed", "timeout", "abort",
                "error", "stop", "ok", "yes", "no", "true", "false"}


def classify_bpmn_kind(name: str) -> str:
    n = (name or "").strip()
    nl = n.lower()
    if not n:
        return "event"
    # Service / user tasks in the POM BPMN files follow the "POM st-..." pattern.
    if nl.startswith("pom st-") or nl.startswith("pom st_") or nl.startswith("pom-st-"):
        return "task"
    # Pure flow markers.
    if nl in _EVENT_NAMES:
        return "event"
    # "Start fulfillment" / "End fulfillment" markers.
    if nl.startswith("start ") or nl.startswith("end ") or nl.endswith(" start") or nl.endswith(" end"):
        if len(n.split()) <= 3:
            return "event"
    return "subprocess"


# A milestone is a happy-path subprocess that represents a real business
# checkpoint — NOT a cleanup / rollback / appointment-change branch. The
# user's mental model for a new B2C-NewAcquisition-WSI sale is exactly
# 19 such milestones.
_MILESTONE_EXCLUDE_TOKENS = (
    "terminate", "release", "rollback", "appointment", "stuck", "cancel",
    "abort", "delete",
)


def is_milestone(name: str, path_kind: str, bpmn_kind: str) -> bool:
    if bpmn_kind != "subprocess" or path_kind == "error":
        return False
    nl = (name or "").lower()
    for tok in _MILESTONE_EXCLUDE_TOKENS:
        if tok in nl:
            return False
    return True


# A business action item is a happy-path service / user task that DOES
# real business work — as opposed to error handlers and timeouts.
def is_business_action(name: str, path_kind: str, bpmn_kind: str) -> bool:
    if bpmn_kind != "task" or path_kind == "error":
        return False
    nl = (name or "").lower()
    # Pure user-task wait-states are not business actions, they are flow
    # waitpoints. (e.g. "POM st-user-task wait-wspo-start")
    if "wait-" in nl or "-wait" in nl or "wspo-pending" in nl:
        return False
    return True


def normalize_step(raw: dict, source: str, idx: int) -> dict:
    """Coerce a step from any of the three formats to the unified shape."""
    sid = raw.get("id") or raw.get("step_id") or f"{source}-step-{idx}"
    name = raw.get("step_name") or raw.get("step") or raw.get("name") or "Unnamed step"
    cat = raw.get("order_category") or raw.get("category") or "Unclassified process"
    seq = raw.get("sequence_index") or raw.get("order_index") or idx
    try:
        seq = int(seq)
    except (TypeError, ValueError):
        seq = idx
    conf = raw.get("confidence", 0.5)
    try:
        conf = float(conf)
    except (TypeError, ValueError):
        conf = 0.5
    integ = raw.get("matched_integration") or raw.get("integration") or ""
    if not integ and isinstance(raw.get("integrations"), list):
        integ = (raw["integrations"] or [""])[0]
    if not integ and isinstance(raw.get("integrations"), str):
        integ = raw["integrations"].split(";")[0].strip()
    comp = raw.get("matched_component") or raw.get("component") or ""
    source_file = raw.get("source_file") or raw.get("file") or ""
    source_type = raw.get("source_type") or raw.get("step_type") or ""
    return {
        "id": str(sid),
        "category": cat,
        "name": name,
        "sequence": seq,
        "confidence": conf,
        "component": comp,
        "integration": integ,
        "source_file": source_file,
        "source_type": source_type,
        "origin": source,
        "path_kind": classify_path_kind(name),
        "bpmn_kind": classify_bpmn_kind(name),
        "is_milestone": is_milestone(name, classify_path_kind(name), classify_bpmn_kind(name)),
        "is_business_action": is_business_action(name, classify_path_kind(name), classify_bpmn_kind(name)),
        # filled later
        "endpoints": [],
        "sent_fields": [],
        "received_fields": [],
        "mappings": [],
        "evidence": [],
    }


def normalize_endpoint(raw: dict) -> dict:
    repo = raw.get("repo") or raw.get("component") or ""
    url = raw.get("url") or ""
    key = raw.get("key") or raw.get("config_key") or ""
    integ = raw.get("integration") or raw.get("system") or infer_integration(f"{repo} {url} {key}")
    method = ""
    for ann, m in HTTP_METHOD_BY_ANN.items():
        if ann in (raw.get("key") or "") or ann in (raw.get("source_type") or ""):
            method = m
            break
    if not method and url:
        method = "GET" if "/get" in url.lower() else "POST" if "/post" in url.lower() else ""
    return {
        "repo": repo,
        "file": raw.get("file") or "",
        "line": int(raw.get("line") or 0) if str(raw.get("line", "")).strip().isdigit() else 0,
        "key": key,
        "url": url,
        "integration": integ,
        "method": method,
        "evidence": raw.get("evidence") or "",
        "source_type": raw.get("source_type") or "",
    }


def normalize_field(raw: dict) -> dict:
    return {
        "repo": raw.get("repo") or raw.get("component") or "",
        "file": raw.get("file") or "",
        "line": int(raw.get("line") or 0) if str(raw.get("line", "")).strip().isdigit() else 0,
        "class_name": raw.get("class_name") or "",
        "field_name": raw.get("field_name") or raw.get("field") or "",
        "field_type": raw.get("field_type") or "",
        "alias": raw.get("alias") or raw.get("json_alias") or "",
        "role": raw.get("role") or raw.get("occurrence_type") or "",
        "normalized": normalize_token(raw.get("field_name") or raw.get("field") or ""),
        "evidence": raw.get("evidence") or "",
    }


def normalize_mapping(raw: dict) -> dict:
    src = raw.get("source_field") or raw.get("source") or ""
    tgt = raw.get("target_field") or raw.get("target") or ""
    return {
        "repo": raw.get("repo") or "",
        "file": raw.get("file") or "",
        "line": int(raw.get("line") or 0) if str(raw.get("line", "")).strip().isdigit() else 0,
        "source_object": raw.get("source_object") or "",
        "target_object": raw.get("target_object") or "",
        "source_field": src,
        "target_field": tgt,
        "source_norm": normalize_token(src),
        "target_norm": normalize_token(tgt),
        "context": raw.get("method_or_context") or raw.get("mapping_type") or "",
        "confidence": float(raw.get("confidence", 0.7)) if str(raw.get("confidence", "")).replace(".", "", 1).isdigit() else 0.7,
        "evidence": raw.get("evidence") or raw.get("excerpt") or "",
    }


_TECHNICAL_MAPPING_PATH_PARTS = (
    "/configuration/", "/config/", "/exception/", "/security/", "/filter/",
    "/i18n/", "/test/", "/tests/", "\\configuration\\", "\\config\\",
    "\\exception\\", "\\security\\", "\\filter\\", "\\test\\",
)
_MAPPING_METHOD_BLOCKLIST = {
    "add", "body", "build", "builder", "collect", "compareto", "contains",
    "debug", "equals", "equalsignorecase", "error", "filter", "formatted",
    "get", "info", "map", "of", "put", "requestmatchers", "resolvehttpstatus",
    "retrieveproductorder", "status", "stream", "tostring", "valueof", "warn",
}
_MAPPING_CONTEXT_HINTS = ("mapper", "converter", "assembler", "composer", "enrich", "transform", "factory", "translator")


def classify_mapping_quality(mapping: dict) -> tuple[bool, str]:
    """Fail closed for mapping candidates that are actually Java utility calls.

    Scanner candidates are retained separately for diagnostics; only records
    passing this evidence gate can influence the product-facing lineage.
    """
    source = str(mapping.get("source_field") or "").strip()
    target = str(mapping.get("target_field") or "").strip()
    file_name = str(mapping.get("file") or "").replace("\\", "/").lower()
    context = " ".join((file_name, str(mapping.get("context") or ""),
                        str(mapping.get("target_object") or ""))).lower()
    evidence = str(mapping.get("evidence") or "").lower()
    if not source or not target:
        return False, "MISSING_SOURCE_OR_TARGET"
    # Same-name field copies (for example ProductOrder.id -> Entity.id) are
    # legitimate lineage edges.  They describe movement without value
    # transformation and must not be discarded merely because the leaf name
    # remains unchanged; utility calls are rejected by the evidence gate below.
    if any(part.replace("\\", "/") in file_name for part in _TECHNICAL_MAPPING_PATH_PARTS):
        return False, "TECHNICAL_CONFIGURATION_OR_TEST_FILE"
    if target.lower() in _MAPPING_METHOD_BLOCKLIST:
        return False, "JAVA_UTILITY_METHOD_FALSE_POSITIVE"
    if any(f".{method}(" in evidence for method in _MAPPING_METHOD_BLOCKLIST):
        return False, "JAVA_UTILITY_CALL_EVIDENCE"
    is_builder = str(mapping.get("target_object") or "").lower() == "builder" or "builder" in str(mapping.get("context") or "").lower()
    is_mapping_context = any(hint in context for hint in _MAPPING_CONTEXT_HINTS)
    confidence = float(mapping.get("confidence") or 0)
    if is_builder and not is_mapping_context:
        return False, "BUILDER_CALL_OUTSIDE_MAPPING_CONTEXT"
    if confidence < 0.82 and not is_mapping_context:
        return False, "LOW_CONFIDENCE_OUTSIDE_MAPPING_CONTEXT"
    return True, "VERIFIED_MAPPING_EVIDENCE"


def _split_list(value: str) -> list[str]:
    if not value:
        return []
    parts = re.split(r"[;|]", value)
    return [p.strip() for p in parts if p.strip()]


def normalize_data_io(raw: dict) -> dict:
    return {
        "category": raw.get("order_category") or raw.get("category") or "",
        "step_id": raw.get("step_id") or "",
        "step_name": raw.get("step_name") or raw.get("step") or "",
        "direction": raw.get("direction") or "",
        "field_name": raw.get("field_name") or raw.get("field") or "",
        "field_type": raw.get("field_type") or "",
        "object_name": raw.get("object_name") or "",
        "repo": raw.get("repo") or raw.get("component") or "",
        "file": raw.get("file") or "",
        "line": raw.get("line") or 0,
        "integration": raw.get("integration") or raw.get("system") or "",
        "confidence": raw.get("confidence", 0.5),
        "evidence": raw.get("evidence") or "",
    }


# ---------------------------------------------------------------------------
# Merge — pick the richest source per record kind.
# ---------------------------------------------------------------------------

def merge_sources(mini: dict | None, framework: dict | None, mapper: dict | None) -> dict:
    model = empty_model()

    # Steps: prefer mapper (always has fallback shells), then framework, then miniapp.
    steps: list[dict] = []
    mapper_models = (mapper or {}).get("process_model") or []
    if isinstance(mapper_models, list):
        seq_counter = 0
        for pm in mapper_models:
            cat = pm.get("category") or "Unclassified process"
            for s in pm.get("steps") or []:
                seq_counter += 1
                if isinstance(s, dict):
                    s = dict(s)
                    s.setdefault("order_category", cat)
                    s.setdefault("category", cat)
                    s.setdefault("step_name", s.get("name") or s.get("step") or "Unnamed step")
                    s.setdefault("sequence_index", s.get("order_index") or seq_counter)
                    steps.append(normalize_step(s, "mapper", seq_counter))
    if not steps and framework:
        for i, s in enumerate(framework.get("steps") or [], start=1):
            steps.append(normalize_step(s, "framework", i))
    if not steps and mini:
        for i, s in enumerate(mini.get("process_steps") or [], start=1):
            steps.append(normalize_step(s, "miniapp", i))

    model["steps"] = steps

    # Endpoints: union across all three (dedupe by repo+url+key).
    endpoints: list[dict] = []
    seen = set()
    for src in (mapper, framework, mini):
        if not src:
            continue
        for raw in src.get("endpoints") or []:
            ep = normalize_endpoint(raw)
            key = (ep["repo"], ep["url"], ep["key"], ep["file"], ep["line"])
            if key in seen:
                continue
            seen.add(key)
            endpoints.append(ep)
    model["endpoints"] = endpoints

    # Fields & mappings: union with dedupe.
    f_seen = set()
    fields: list[dict] = []
    for src in (framework, mini, mapper):
        if not src:
            continue
        raws = src.get("fields") or src.get("field_candidates") or []
        for raw in raws:
            f = normalize_field(raw)
            k = (f["repo"], f["file"], f["class_name"], f["field_name"], f["line"])
            if k in f_seen:
                continue
            f_seen.add(k)
            fields.append(f)
    model["fields"] = fields

    m_seen = set()
    mappings: list[dict] = []
    for src in (framework, mini, mapper):
        if not src:
            continue
        for raw in src.get("mappings") or []:
            m = normalize_mapping(raw)
            k = (m["repo"], m["file"], m["line"], m["source_field"], m["target_field"])
            if k in m_seen:
                continue
            m_seen.add(k)
            mappings.append(m)
    verified_mappings: list[dict] = []
    rejected_mappings: list[dict] = []
    reason_counts: dict[str, int] = defaultdict(int)
    for mapping in mappings:
        accepted, reason = classify_mapping_quality(mapping)
        enriched = dict(mapping)
        enriched["quality_status"] = reason
        if accepted:
            verified_mappings.append(enriched)
        else:
            reason_counts[reason] += 1
            if len(rejected_mappings) < 250:
                rejected_mappings.append(enriched)
    model["mapping_candidates"] = mappings
    model["mappings"] = verified_mappings
    model["mapping_quality_report"] = {
        "raw_candidates": len(mappings),
        "verified_mappings": len(verified_mappings),
        "rejected_candidates": len(mappings) - len(verified_mappings),
        "rejected_by_reason": dict(sorted(reason_counts.items())),
        "rejected_samples": rejected_mappings,
        "policy": "FAIL_CLOSED_VERIFIED_MAPPING_EVIDENCE_V1",
    }

    # Data IO (step↔field/endpoint association rows).
    # Framework's step_data_io is rich (per-row direction, field_name etc.).
    # Mapper's step_io is aggregated (semicolon-delimited fields without direction
    # per row); we explode it into proper rows so it can be matched the same way.
    data_io: list[dict] = []
    if framework:
        for raw in framework.get("step_data_io") or []:
            data_io.append(normalize_data_io(raw))
    if mapper:
        for raw in mapper.get("step_io") or []:
            cat = raw.get("category") or ""
            step_name = raw.get("step") or raw.get("step_name") or ""
            for f in _split_list(raw.get("sent_fields") or ""):
                data_io.append(normalize_data_io({
                    "category": cat, "step_name": step_name, "direction": "sends_field",
                    "field_name": f, "object_name": "", "integration": "",
                }))
            for f in _split_list(raw.get("received_fields") or ""):
                data_io.append(normalize_data_io({
                    "category": cat, "step_name": step_name, "direction": "receives_field",
                    "field_name": f, "object_name": "", "integration": "",
                }))
            for e in _split_list(raw.get("endpoints") or ""):
                # mapper format: "integration url"
                bits = e.split(" ", 1)
                integ, url = (bits[0], bits[1]) if len(bits) > 1 else (e, "")
                data_io.append(normalize_data_io({
                    "category": cat, "step_name": step_name, "direction": "sends_to_endpoint",
                    "object_name": url or integ, "integration": integ, "field_name": "",
                }))
    verified_data_io: list[dict] = []
    rejected_transform_rows = 0
    for row in data_io:
        if str(row.get("direction") or "") != "transforms/maps":
            verified_data_io.append(row)
            continue
        raw_field = str(row.get("field_name") or "")
        source_field, separator, target_field = raw_field.partition("->")
        source_field = source_field.strip()
        target_field = target_field.strip() if separator else ""
        proxy = {
            "source_field": source_field,
            "target_field": target_field,
            "file": row.get("file"),
            "context": row.get("source_type"),
            "target_object": row.get("object_name"),
            "confidence": row.get("confidence"),
            "evidence": row.get("evidence"),
        }
        accepted, reason = classify_mapping_quality(proxy)
        if accepted:
            verified_data_io.append(row)
        else:
            rejected_transform_rows += 1
            reason_counts[f"DATA_IO::{reason}"] += 1
    model["raw_data_io_count"] = len(data_io)
    model["data_io"] = verified_data_io
    model["mapping_quality_report"]["rejected_transform_rows"] = rejected_transform_rows
    model["mapping_quality_report"]["rejected_by_reason"] = dict(sorted(reason_counts.items()))

    # Artifacts (used for client→system inference).
    a_seen = set()
    artifacts: list[dict] = []
    for src in (framework, mini, mapper):
        if not src:
            continue
        for raw in src.get("artifacts") or []:
            a = {
                "repo": raw.get("repo") or raw.get("component") or "",
                "path": raw.get("path") or raw.get("rel_path") or raw.get("file") or "",
                "kind": raw.get("artifact_type") or raw.get("kind") or "",
                "class_name": raw.get("class_name") or "",
                "package": raw.get("package") or "",
                "integration": raw.get("matched_integration") or "",
            }
            k = (a["repo"], a["path"], a["class_name"])
            if k in a_seen:
                continue
            a_seen.add(k)
            artifacts.append(a)
    model["artifacts"] = artifacts

    # Pick first non-empty root.
    model["root"] = (
        (framework or {}).get("root")
        or (mini or {}).get("root")
        or ""
    )
    return model


# ---------------------------------------------------------------------------
# Enrichment: payload reconstruction, step↔code linking, field lineage.
# ---------------------------------------------------------------------------

def java_default(type_str: str) -> Any:
    """Return a JSON-serializable default for a Java type string."""
    if not type_str:
        return ""
    t = re.sub(r"<.*?>", "", type_str).strip()
    is_list = bool(re.search(r"(?i)\b(list|set|collection|iterable|array)\b", type_str)) or t.endswith("[]")
    base = t.rstrip("[]").lower()
    inner = re.search(r"<(.+)>", type_str)
    if is_list:
        item = inner.group(1).split(",")[-1].strip().lower() if inner else "object"
        return [_default_for_base(item)]
    if base in {"map", "hashmap", "linkedhashmap"}:
        return {}
    return _default_for_base(base)


def _default_for_base(base: str) -> Any:
    base = base.lower().strip()
    if base in JAVA_TYPE_PRIMITIVES:
        # Re-parse JSON-ish literal.
        return json.loads(JAVA_TYPE_PRIMITIVES[base])
    if base in {"list", "set", "collection"}:
        return []
    if base in {"map", "hashmap"}:
        return {}
    # Custom class — placeholder object.
    return {"__nested__": base or "object"}


def build_payloads(model: dict) -> dict:
    """For every DTO-like class, build a sample JSON shape from its fields."""
    payloads: dict[str, dict] = {}
    by_class: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for f in model["fields"]:
        if not f["class_name"]:
            continue
        by_class[(f["repo"], f["class_name"])].append(f)

    for (repo, cls), flds in by_class.items():
        if not flds:
            continue
        cls_lc = cls.lower()
        kind = (
            "request" if "request" in cls_lc or "command" in cls_lc else
            "response" if "response" in cls_lc or "event" in cls_lc else
            "entity" if "entity" in cls_lc else
            "dto" if "dto" in cls_lc else
            "model"
        )
        shape: dict[str, Any] = {}
        for f in flds:
            key = f["alias"] or f["field_name"]
            if not key:
                continue
            shape[key] = java_default(f["field_type"]) if f["field_type"] else ""
        payloads[cls] = {
            "class_name": cls,
            "repo": repo,
            "kind": kind,
            "fields": [
                {"name": f["field_name"], "alias": f["alias"], "type": f["field_type"], "file": f["file"], "line": f["line"]}
                for f in flds
            ],
            "sample": shape,
        }
    return payloads


def resolve_nested(sample: Any, payloads: dict, depth: int = 0) -> Any:
    """Recursively replace `{__nested__: 'ClassName'}` placeholders with the
    matching payload sample if known. Caps recursion depth to avoid cycles."""
    if depth > 4:
        return "<...>"
    if isinstance(sample, dict):
        if list(sample.keys()) == ["__nested__"]:
            ref = sample["__nested__"]
            # Try case-insensitive class lookup.
            for k, v in payloads.items():
                if k.lower() == ref.lower():
                    return resolve_nested(v["sample"], payloads, depth + 1)
            return f"<{ref}>"
        return {k: resolve_nested(v, payloads, depth + 1) for k, v in sample.items()}
    if isinstance(sample, list):
        return [resolve_nested(v, payloads, depth + 1) for v in sample]
    return sample


def attach_step_evidence(model: dict) -> None:
    """For each step, attach endpoints / fields / mappings using the data_io rows
    (preferred) and component/integration heuristics (fallback)."""
    steps_by_id = {s["id"]: s for s in model["steps"]}
    io_by_step: dict[str, list[dict]] = defaultdict(list)
    io_by_namecat: dict[tuple[str, str], list[dict]] = defaultdict(list)
    io_by_name: dict[str, list[dict]] = defaultdict(list)
    io_by_catinteg: dict[tuple[str, str], list[dict]] = defaultdict(list)
    io_by_cat: dict[str, list[dict]] = defaultdict(list)
    for r in model["data_io"]:
        io_by_step[r["step_id"]].append(r)
        nm = normalize_token(r["step_name"])
        cat = normalize_token(r["category"])
        intg = normalize_token(r["integration"])
        if nm:
            io_by_name[nm].append(r)
            if cat:
                io_by_namecat[(cat, nm)].append(r)
        if cat:
            io_by_cat[cat].append(r)
            if intg:
                io_by_catinteg[(cat, intg)].append(r)

    endpoints_by_repo: dict[str, list[dict]] = defaultdict(list)
    for ep in model["endpoints"]:
        endpoints_by_repo[ep["repo"]].append(ep)
    endpoints_by_integration: dict[str, list[dict]] = defaultdict(list)
    for ep in model["endpoints"]:
        if ep["integration"]:
            endpoints_by_integration[ep["integration"]].append(ep)

    fields_by_class: dict[str, list[dict]] = defaultdict(list)
    for f in model["fields"]:
        if f["class_name"]:
            fields_by_class[f["class_name"]].append(f)

    for step in model["steps"]:
        eps_seen: set[tuple[str, str, str]] = set()
        sent_seen: set[tuple[str, str]] = set()
        recv_seen: set[tuple[str, str]] = set()
        map_seen: set[tuple[str, str, str]] = set()

        # Union of all matching lookup strategies — gives each step the richest
        # plausible evidence set. Per-row dedupe happens via seen-sets below.
        cat = normalize_token(step["category"])
        nm = normalize_token(step["name"])
        intg = normalize_token(step["integration"])

        row_acc: list[dict] = []
        row_acc.extend(io_by_step.get(step["id"], []))
        row_acc.extend(io_by_namecat.get((cat, nm), []))
        if cat and intg:
            row_acc.extend(io_by_catinteg.get((cat, intg), []))
        if nm:
            row_acc.extend(io_by_name.get(nm, []))
        # Category-only adds the per-category top rows by confidence. Use a
        # smaller cap when we already have specific matches, larger when we
        # don't, but always include some to surface mapping/transform rows
        # that may not match by step name or integration.
        if cat:
            extra_cap = 80 if len(row_acc) < 10 else 30
            top = sorted(io_by_cat.get(cat, []), key=lambda r: -float(r.get("confidence") or 0))
            # Bias toward maps/transforms because endpoints/sent are usually
            # already covered by the specific lookups.
            mt = [r for r in top if "maps" in (r.get("direction") or "") or "transforms" in (r.get("direction") or "")][:extra_cap]
            other = [r for r in top if r not in mt][: max(0, extra_cap - len(mt))]
            row_acc.extend(mt + other)
        rows = row_acc

        # 1) Use direct data_io rows.
        for r in rows:
            d = r["direction"] or ""
            if "sends_to_endpoint" in d:
                key = (r["repo"], r["object_name"], r["file"])
                if key in eps_seen:
                    continue
                eps_seen.add(key)
                step["endpoints"].append({
                    "repo": r["repo"], "file": r["file"], "line": r["line"],
                    "key": r["object_name"], "url": "", "integration": r["integration"],
                    "method": "", "evidence": r["evidence"], "source_type": "data_io",
                })
            elif "sends" in d:
                key = (r["field_name"], r["object_name"])
                if key in sent_seen or not r["field_name"]:
                    continue
                sent_seen.add(key)
                step["sent_fields"].append(r)
            elif "receives" in d:
                key = (r["field_name"], r["object_name"])
                if key in recv_seen or not r["field_name"]:
                    continue
                recv_seen.add(key)
                step["received_fields"].append(r)
            elif "maps" in d or "transforms" in d:
                key = (r["field_name"], r["object_name"], r["file"])
                if key in map_seen:
                    continue
                map_seen.add(key)
                step["mappings"].append(r)

        # 2) Endpoint fallback by integration match.
        if not step["endpoints"] and step["integration"]:
            for ep in endpoints_by_integration.get(step["integration"], [])[:8]:
                key = (ep["repo"], ep["key"], ep["file"])
                if key in eps_seen:
                    continue
                eps_seen.add(key)
                step["endpoints"].append(dict(ep))

        # 3) Endpoint fallback by repo (component match).
        if not step["endpoints"] and step["component"]:
            for ep in endpoints_by_repo.get(step["component"], [])[:8]:
                key = (ep["repo"], ep["key"], ep["file"])
                if key in eps_seen:
                    continue
                eps_seen.add(key)
                step["endpoints"].append(dict(ep))


def _canonical_operation_path(value: object) -> str:
    """Normalize an HTTP path for exact operation comparison.

    Path parameter *names* are documentation details, not route identity, so
    ``/{customerId}`` and ``/{id}`` compare equal.  We deliberately do not use
    substring or token overlap here: a step operation is exact or it is not.
    """
    path = str(value or "").strip()
    if not path:
        return ""
    path = re.sub(r"^[a-z][a-z0-9+.-]*://[^/]+", "", path, flags=re.I)
    path = path.split("?", 1)[0]
    path = re.sub(r"/+", "/", path)
    path = re.sub(r"\{[^{}\/]+\}", "{}", path)
    if len(path) > 1:
        path = path.rstrip("/")
    return path.casefold()


def _code_truth_calls(code_truth: dict) -> list[dict]:
    calls = code_truth.get("calls")
    if isinstance(calls, list) and calls:
        return [dict(call) for call in calls if isinstance(call, dict)]
    if code_truth.get("verb") and code_truth.get("path"):
        return [dict(code_truth)]
    return []


def _verified_schema_rows(fields: list[dict], *, direction: str, dto: str,
                          operation: dict) -> list[dict]:
    """Adapt exact OpenAPI operation fields to the dashboard field-row shape."""
    rows: list[dict] = []
    seen: set[str] = set()
    for field in fields or []:
        path = str(field.get("path") or "").strip()
        if not path or path in seen:
            continue
        seen.add(path)
        rows.append({
            "field_name": path,
            "field_type": str(field.get("type") or ""),
            "object_name": dto or "OpenAPI operation schema",
            "repo": str(operation.get("_integration") or ""),
            "file": str(operation.get("spec_file") or operation.get("_spec_file")
                        or operation.get("spec_title") or operation.get("_spec_title") or "OpenAPI"),
            "line": 0,
            "confidence": 1.0,
            "direction": direction,
            "evidence": "exact method+path OpenAPI operation schema",
            "required": bool(field.get("required")),
            "format": str(field.get("format") or ""),
            "max_length": field.get("max_length"),
        })
    return rows


def _attach_verified_step_evidence(model: dict) -> None:
    """Create the fail-closed step evidence surface consumed by the UI.

    Historical scanner rows remain untouched as candidate/audit data.  They
    are intentionally *not* promoted into a step KPI because many of them are
    category-, same-name- or integration-wide projections.  A step operation
    is verified only when production Java code truth supplies method+path;
    request/response fields are verified only from the exact matching current
    OpenAPI operation.  Missing proof is represented as a gap, never as zero
    candidates pretending to be a measured runtime fact.
    """
    for step in model.get("steps") or []:
        candidate_counts = {
            "endpoints": len(step.get("endpoints") or []),
            "sent_fields": len(step.get("sent_fields") or []),
            "received_fields": len(step.get("received_fields") or []),
            "mappings": len(step.get("mappings") or []),
            "swagger_operations": len(step.get("swagger_ops") or []),
        }
        truth = step.get("code_truth") if isinstance(step.get("code_truth"), dict) else {}
        calls = _code_truth_calls(truth)
        swagger_ops = list(step.get("swagger_ops") or [])
        # The compact per-step candidate list is capped for browser size.  The
        # verifier must search the complete current Swagger catalog so an
        # operation beyond that presentation cap cannot become a false gap.
        relevant_integrations = [str(step.get("integration") or "")]
        relevant_integrations.extend(str(value) for value in (step.get("integrations_touched") or []))
        for integration in dict.fromkeys(value for value in relevant_integrations if value):
            for raw_op in (model.get("swagger_by_integration") or {}).get(integration, []):
                swagger_ops.append({**raw_op, "_integration": integration})
        verified_ops: list[dict] = []
        sent_rows: list[dict] = []
        received_rows: list[dict] = []
        matched_swagger = 0
        seen_ops: set[tuple[str, str]] = set()

        for call in calls:
            method = str(call.get("verb") or "").strip().upper()
            path = str(call.get("path") or "").strip()
            canonical = _canonical_operation_path(path)
            if not method or not canonical:
                continue
            matches = [op for op in swagger_ops
                       if str(op.get("method") or "").strip().upper() == method
                       and _canonical_operation_path(op.get("path")) == canonical]
            source = matches[0] if matches else {}
            signature = (method, canonical)
            if signature in seen_ops:
                continue
            seen_ops.add(signature)
            if matches:
                matched_swagger += 1
            operation = {
                "method": method,
                "path": path,
                "integration": str(source.get("_integration") or call.get("system") or step.get("integration") or ""),
                "operation_id": str(source.get("operationId") or ""),
                "summary": str(source.get("summary") or ""),
                "spec_title": str(source.get("spec_title") or source.get("_spec_title") or ""),
                "spec_version": str(source.get("spec_version") or source.get("_spec_version") or ""),
                "evidence_basis": "JAVA_CODE_TRUTH+EXACT_OPENAPI" if matches else "JAVA_CODE_TRUTH",
                "base_url_key": str(call.get("base_url_key") or truth.get("base_url_key") or ""),
                "base_url": str(call.get("base_url_tst1") or truth.get("base_url_tst1") or ""),
                "request_dto": str(call.get("request_dto") or truth.get("request_dto") or ""),
                "response_dto": str(call.get("response_dto") or truth.get("response_dto") or ""),
            }
            verified_ops.append(operation)
            if source:
                sent_rows.extend(_verified_schema_rows(
                    source.get("request_fields") or [], direction="sends",
                    dto=operation["request_dto"], operation=source,
                ))
                received_rows.extend(_verified_schema_rows(
                    source.get("response_fields") or [], direction="receives",
                    dto=operation["response_dto"], operation=source,
                ))

        if verified_ops:
            status = ("VERIFIED_CODE_AND_OPENAPI" if matched_swagger == len(verified_ops)
                      else "VERIFIED_CODE_OPERATION_SCHEMA_GAP")
            reason = ("A Java kliens method+path hívása és az aktuális Swagger művelet egzakt egyezése."
                      if status == "VERIFIED_CODE_AND_OPENAPI"
                      else "A Java method+path bizonyított, de legalább egy művelethez nincs egzakt Swagger-séma.")
        else:
            status = "UNVERIFIED_STEP_SCOPE"
            reason = ("Nincs egyetlen konkrét Java method+path bizonyíték; a komponens-, kategória- "
                      "és azonos nevű step jelöltek nem lépésszintű tények.")

        step["verified_evidence"] = {
            "status": status,
            "reason": reason,
            "operations": verified_ops,
            "sent_fields": sent_rows,
            "received_fields": received_rows,
            "mappings": [],
            "mapping_status": "NO_EXACT_STEP_MAPPING_PROOF",
            "candidate_counts": candidate_counts,
            "excluded_candidate_count": sum(candidate_counts.values()),
        }


def build_step_payloads(model: dict) -> dict:
    """For each step, infer a likely request/response payload sample by
    grouping the step's sent_fields / received_fields by their owning class.
    Falls back to the strongest class-match heuristic per endpoint."""
    out: dict[str, dict] = {}
    payloads = model["payloads"]
    class_by_norm: dict[str, str] = {normalize_token(k): k for k in payloads.keys()}

    for step in model["steps"]:
        send_classes: list[str] = []
        recv_classes: list[str] = []

        for f in step.get("sent_fields", []):
            obj = f.get("object_name") or ""
            if obj and obj in payloads:
                send_classes.append(obj)
        for f in step.get("received_fields", []):
            obj = f.get("object_name") or ""
            if obj and obj in payloads:
                recv_classes.append(obj)

        # Heuristic: derive from step name + integration via token overlap.
        step_tokens = {t for t in re.split(r"[^a-z0-9]+", (step["name"] + " " + step["integration"]).lower()) if len(t) >= 4}

        def _score(cls_lc: str) -> int:
            return sum(1 for t in step_tokens if t in cls_lc)

        if not send_classes:
            ranked = []
            for k, n in class_by_norm.items():
                lc = n.lower()
                if "request" not in lc and "command" not in lc:
                    continue
                sc = _score(lc)
                if sc > 0:
                    ranked.append((sc, n))
            ranked.sort(reverse=True)
            send_classes.extend([n for _, n in ranked[:2]])
        if not recv_classes:
            ranked = []
            for k, n in class_by_norm.items():
                lc = n.lower()
                if "response" not in lc and "event" not in lc:
                    continue
                sc = _score(lc)
                if sc > 0:
                    ranked.append((sc, n))
            ranked.sort(reverse=True)
            recv_classes.extend([n for _, n in ranked[:2]])

        request_samples = []
        for cls in dict.fromkeys(send_classes):
            p = payloads.get(cls)
            if not p:
                continue
            request_samples.append({
                "class_name": cls,
                "sample": resolve_nested(p["sample"], payloads),
                "fields": p["fields"],
            })
        response_samples = []
        for cls in dict.fromkeys(recv_classes):
            p = payloads.get(cls)
            if not p:
                continue
            response_samples.append({
                "class_name": cls,
                "sample": resolve_nested(p["sample"], payloads),
                "fields": p["fields"],
            })
        out[step["id"]] = {
            "endpoints": step["endpoints"],
            "request": request_samples,
            "response": response_samples,
        }
    return out


def build_field_lineage(model: dict) -> dict:
    """For every distinct field name (normalized), build a lineage record:
    where it is defined, which mappings consume/produce it, which endpoints
    carry it, and which steps touch it (ordered by sequence)."""
    lineage: dict[str, dict] = defaultdict(lambda: {
        "name": "",
        "occurrences": [],
        "mapped_from": [],
        "mapped_to": [],
        "endpoints": [],
        "steps": [],
    })

    for f in model["fields"]:
        key = f["normalized"]
        if not key:
            continue
        rec = lineage[key]
        rec["name"] = rec["name"] or f["field_name"]
        rec["occurrences"].append({
            "repo": f["repo"], "file": f["file"], "line": f["line"],
            "class_name": f["class_name"], "type": f["field_type"], "alias": f["alias"],
        })

    for m in model["mappings"]:
        if m["source_norm"]:
            rec = lineage[m["source_norm"]]
            rec["name"] = rec["name"] or m["source_field"]
            rec["mapped_to"].append({
                "target": m["target_field"], "repo": m["repo"], "file": m["file"], "line": m["line"],
                "context": m["context"], "confidence": m["confidence"],
            })
        if m["target_norm"]:
            rec = lineage[m["target_norm"]]
            rec["name"] = rec["name"] or m["target_field"]
            rec["mapped_from"].append({
                "source": m["source_field"], "repo": m["repo"], "file": m["file"], "line": m["line"],
                "context": m["context"], "confidence": m["confidence"],
            })

    # Connect endpoints (via the request/response payloads they likely carry).
    # OPTIMIZATION: precompute normalized endpoint text once. The previous
    # implementation re-normalized inside the O(payloads × endpoints) loop
    # which scaled to >250M operations with realistic POM repos. Cap endpoint
    # count to top 8000 by URL/key length so we keep the most informative ones
    # without paying O(N) on every config-noise endpoint.
    eps = model.get("endpoints", [])
    if len(eps) > 8000:
        eps = sorted(eps, key=lambda e: -(len(e.get("url") or "") + len(e.get("key") or "")))[:8000]
    ep_texts: list[tuple[str, dict]] = [
        (normalize_token((e.get("key") or "") + " " + (e.get("url") or "") + " " + (e.get("file") or "")), e)
        for e in eps
    ]

    for cls, payload in model["payloads"].items():
        cls_norm = normalize_token(cls)
        if not cls_norm or len(cls_norm) < 6:
            # Too short to anchor a match — would produce too many false hits.
            continue
        field_keys = {normalize_token(f["name"]): f["name"] for f in payload["fields"]}
        if not field_keys:
            continue
        matched = 0
        for ep_text, ep in ep_texts:
            if cls_norm in ep_text:
                for fkey, fname in field_keys.items():
                    if not fkey:
                        continue
                    lineage[fkey]["name"] = lineage[fkey]["name"] or fname
                    lineage[fkey]["endpoints"].append({
                        "repo": ep["repo"], "url": ep["url"], "key": ep["key"],
                        "integration": ep["integration"], "class_carrier": cls,
                    })
                matched += 1
                if matched > 50:
                    # One payload class rarely sits on 50+ endpoints in
                    # practice; bail to keep total work bounded.
                    break

    # Steps that touch the field, ordered by sequence.
    for step in sorted(model["steps"], key=lambda s: (s["category"], s["sequence"])):
        touched_keys: set[str] = set()
        for src_list in (step.get("sent_fields", []), step.get("received_fields", []), step.get("mappings", [])):
            for f in src_list:
                nm = f.get("field_name") or ""
                if "->" in nm:
                    parts = [p.strip() for p in nm.split("->")]
                    for p in parts:
                        touched_keys.add(normalize_token(p))
                else:
                    touched_keys.add(normalize_token(nm))
        for k in touched_keys:
            if not k:
                continue
            rec = lineage[k]
            rec["steps"].append({
                "step_id": step["id"], "step_name": step["name"], "category": step["category"],
                "sequence": step["sequence"], "integration": step["integration"], "confidence": step["confidence"],
            })

    # Dedupe lists.
    for rec in lineage.values():
        rec["occurrences"] = _dedupe(rec["occurrences"], lambda o: (o["repo"], o["file"], o["line"], o["class_name"]))
        rec["mapped_from"] = _dedupe(rec["mapped_from"], lambda o: (o["source"], o["repo"], o["file"], o["line"]))
        rec["mapped_to"] = _dedupe(rec["mapped_to"], lambda o: (o["target"], o["repo"], o["file"], o["line"]))
        rec["endpoints"] = _dedupe(rec["endpoints"], lambda o: (o["repo"], o["url"], o["key"]))
        rec["steps"] = _dedupe(rec["steps"], lambda o: o["step_id"])

    return dict(lineage)


def _dedupe(items: list[dict], key) -> list[dict]:
    seen = set()
    out = []
    for it in items:
        k = key(it)
        if k in seen:
            continue
        seen.add(k)
        out.append(it)
    return out


def summarize_facets(model: dict) -> None:
    """Populate model['categories'], model['components'], model['integrations']."""
    cats: dict[str, dict] = OrderedDict()
    for s in model["steps"]:
        c = s["category"]
        d = cats.setdefault(c, {"name": c, "step_count": 0, "confidence_sum": 0.0, "integrations": set()})
        d["step_count"] += 1
        d["confidence_sum"] += s["confidence"]
        if s["integration"]:
            d["integrations"].add(s["integration"])
    for d in cats.values():
        d["confidence_avg"] = round(d["confidence_sum"] / d["step_count"], 3) if d["step_count"] else 0
        d["integrations"] = sorted(d["integrations"])
        d.pop("confidence_sum", None)
    model["categories"] = list(cats.values())

    comps: dict[str, dict] = OrderedDict()
    for ep in model["endpoints"]:
        c = comps.setdefault(ep["repo"], {"name": ep["repo"], "integrations": set(), "endpoint_count": 0, "field_count": 0})
        c["endpoint_count"] += 1
        if ep["integration"]:
            c["integrations"].add(ep["integration"])
    for f in model["fields"]:
        if f["repo"] in comps:
            comps[f["repo"]]["field_count"] += 1
        else:
            comps.setdefault(f["repo"], {"name": f["repo"], "integrations": set(), "endpoint_count": 0, "field_count": 1})
    for c in comps.values():
        c["integrations"] = sorted(c["integrations"])
    model["components"] = list(comps.values())

    integs: dict[str, dict] = OrderedDict()
    for ep in model["endpoints"]:
        if not ep["integration"]:
            continue
        i = integs.setdefault(ep["integration"], {"name": ep["integration"], "repos": set(), "endpoint_count": 0, "step_count": 0})
        i["repos"].add(ep["repo"])
        i["endpoint_count"] += 1
    for s in model["steps"]:
        if s["integration"]:
            i = integs.setdefault(s["integration"], {"name": s["integration"], "repos": set(), "endpoint_count": 0, "step_count": 0})
            i["step_count"] += 1
    for i in integs.values():
        i["repos"] = sorted(i["repos"])
    model["integrations"] = list(integs.values())


# URL → external integration system classifier. Each rule maps a URL substring
# (host or path fragment, case-insensitive) to a canonical integration name.
# Order matters: more specific rules first. Rules are evaluated against the
# pre-normalized URL (lowercased, query/fragment stripped).
# URL → external integration system classifier (loaded from the project profile;
# order matters, more specific rules first). See config/project.json.
URL_INTEGRATION_RULES: list[tuple[str, str]] = CONFIG.url_integration_rules


def classify_url_integration(url: str) -> str:
    if not url:
        return ""
    u = url.lower()
    for needle, label in URL_INTEGRATION_RULES:
        if needle in u:
            return label
    # Generic external HTTPS catch-all (label is configurable).
    if u.startswith("https://") or u.startswith("http://"):
        return CONFIG.external_https_fallback_label
    return ""


def load_config_endpoints(root: Path) -> list[dict]:
    """Load the pre-parsed config endpoints index from the configured configs sub-dir.

    The configs sub-dir name and the index relative path come from the project
    profile (CONFIG.configs_subdir / CONFIG.config_endpoints_relpath), defaulting
    to "pom-configs" / "_config_index/config_endpoints.json" for back-compat.

    Returns a list of dicts: {component, environment, file, line, key, value, url, integration}.
    Integration is classified via classify_url_integration().
    """
    rel = CONFIG.config_endpoints_relpath
    cfg_dir = CONFIG.configs_subdir
    # De-duplicated candidate list: configured sub-dir first, then legacy fallbacks.
    raw_candidates = [
        root / cfg_dir / rel,
        root / rel,
        root.parent / cfg_dir / rel,
        root / "pom-configs" / "_config_index" / "config_endpoints.json",
        root / "_config_index" / "config_endpoints.json",
        root.parent / "pom-configs" / "_config_index" / "config_endpoints.json",
    ]
    seen: set[str] = set()
    candidates: list[Path] = []
    for c in raw_candidates:
        key = str(c)
        if key not in seen:
            seen.add(key)
            candidates.append(c)
    for p in candidates:
        if not p.exists():
            continue
        try:
            rows = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError, UnicodeError) as exc:
            log.warning("cannot parse config endpoints %s: %s", p, exc)
            continue
        # Annotate every row with its integration classification.
        for r in rows:
            r["integration"] = classify_url_integration(r.get("url") or r.get("value") or "")
        print(f"  loaded {len(rows)} config endpoints from {p}")
        return rows
    print(f"  warn: no config endpoints index found under '{cfg_dir}/{rel}'", file=sys.stderr)
    return []


# Holds the BPMN-DERIVED mapping {(category_name, normalized subprocess name) ->
# sorted list of components}. Populated at dashboard generation time by
# _derive_subprocess_components_from_bpmn(). Empty until populated.
_BPMN_DERIVED_SUBPROCESS_COMPONENTS: dict[tuple[str, str], list[str]] = {}


# Map service-task name token -> component repo (loaded from the project profile).
# Used to derive subprocess → component mapping from BPMN content rather than from
# hand-curated hints. See config/project.json.
_POM_TASK_PREFIX_TO_COMPONENT = CONFIG.task_prefix_to_component


def _derive_subprocess_components_from_bpmn(root_dir: Path) -> None:
    """Walk BPMN files under <root>/pom-repos/, parse each <subProcess> /
    <callActivity>, and record the set of components whose POM st-* tasks
    appear as direct children. Result populates the module-level
    `_BPMN_DERIVED_SUBPROCESS_COMPONENTS` map keyed by (category, normalized
    subprocess name). The framework's hand-curated hints are kept as
    fallback for subprocesses not visible in the BPMN."""
    import re as _re
    bpmn_root = root_dir / "pom-repos"
    if not bpmn_root.exists():
        return
    # Find <subProcess>/<callActivity name="X">...</> block content per BPMN file.
    SUBPROC_RE = _re.compile(
        r'<bpmn2?:(?:subProcess|callActivity)[^>]*\sname="([^"]+)"[^>]*>',
        _re.S,
    )
    SUBPROC_END_RE = _re.compile(r'</bpmn2?:(?:subProcess|callActivity)>', _re.S)
    TASK_RE = _re.compile(r'<bpmn2?:(?:serviceTask|userTask)[^>]*\sname="POM\s+st-([a-z0-9\-]+)', _re.S)
    PROCESS_RE = _re.compile(r'<bpmn2?:process[^>]*\sname="([^"]+)"')

    for bpmn in bpmn_root.rglob("*.bpmn"):
        try:
            text = bpmn.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            log.debug("skip unreadable BPMN %s: %s", bpmn, exc)
            continue
        proc_m = PROCESS_RE.search(text)
        category = proc_m.group(1) if proc_m else bpmn.stem
        # Match subprocesses and naively slice from opening to next closing
        # (Activiti BPMN tends not to deeply nest subProcess with the same tag).
        for m in SUBPROC_RE.finditer(text):
            name = m.group(1)
            end = SUBPROC_END_RE.search(text, m.end())
            if not end:
                continue
            body = text[m.end():end.start()]
            comps: set[str] = set()
            for tm in TASK_RE.finditer(body):
                token = tm.group(1).lower()
                # Match the longest known prefix.
                best = ""
                for prefix, comp in _POM_TASK_PREFIX_TO_COMPONENT.items():
                    if token.startswith(prefix) and len(prefix) > len(best):
                        best = prefix
                        comps.add(comp)
                # Bare st-* with no match still falls back to the framework
                # heuristic in infer_components_for_step.
            if not comps:
                continue
            key = (category, normalize_token(name))
            existing = set(_BPMN_DERIVED_SUBPROCESS_COMPONENTS.get(key, []))
            existing |= comps
            # Drop st-user-task — it's a control-flow waitstate, not a
            # business integration component.
            existing.discard("st-user-task")
            # Drop st-email if the subprocess has ANY other business component.
            # In every business subprocess (Customer Administration, Yettel
            # Account Finalization, Resource Allocation, Wholesale Partner
            # Order Creation, ...) the BPMN body ALSO contains a child
            # `POM st-notification Stuck Order` task that fires only on
            # error-handling escalation. Including st-email there pollutes
            # the happy-path integrations list shown on the dashboard.
            # Pure-notification subprocesses (e.g. "Customer Notification
            # Stuck Order", "Order Preparation Customer Notification") only
            # contain st-email, so they still keep it as their primary
            # component.
            non_email = existing - {"st-email"}
            if non_email:
                existing = non_email
            if existing:
                _BPMN_DERIVED_SUBPROCESS_COMPONENTS[key] = sorted(existing)


# Step name → component (repo) inference for cross-linking step ↔ config endpoint.
# BPMN tasks follow "POM st-<component> <action>" naming. Subprocesses use
# canonical business names that map to one or two components via this table.
# (FALLBACK only — the BPMN-derived map takes precedence.)
# Hand-curated fallback subprocess → component hints (loaded from the project
# profile; used only when the BPMN-derived map has no entry). See config/project.json.
_SUBPROCESS_COMPONENT_HINTS = CONFIG.subprocess_component_hints


def infer_components_for_step(step_name: str, category: str = "") -> list[str]:
    if not step_name:
        return []
    nl = step_name.lower().strip()
    # Task naming "POM st-<component> <action>" — extract the component token.
    m = re.match(r"pom\s+(st-[a-z0-9\-]+)\b", nl)
    if m:
        comp = m.group(1)
        # Normalize common shorthand forms.
        comp = comp.replace("st-2connect", "st-2-connect").replace("st-tmsmta", "st-tms-mta")
        # st-agreement-update / st-agreement-orch-document-create → st-agreement
        if comp.startswith("st-agreement"):
            comp = "st-agreement"
        if comp.startswith("st-notification"):
            comp = "st-email"
        if comp.startswith("st-user-task"):
            comp = "st-user-task"
        return [comp]
    # Subprocess: prefer BPMN-derived mapping when available (authoritative),
    # otherwise fall back to the hand-curated hint table.
    derived_key = (category, normalize_token(step_name))
    if derived_key in _BPMN_DERIVED_SUBPROCESS_COMPONENTS:
        return list(_BPMN_DERIVED_SUBPROCESS_COMPONENTS[derived_key])
    return list(_SUBPROCESS_COMPONENT_HINTS.get(nl, []))


# Internal / catch-all integration labels — preferred only when no external
# integration is available for a step (loaded from the project profile).
_NON_PRIMARY_INTEGRATIONS = CONFIG.non_primary_integrations


def _calibrate_step_integration(step: dict) -> None:
    """The BPMN mapper sometimes guesses the wrong integration for a step
    (e.g. labels 'Activate Resources' as '2Connect SOM' when in fact it
    calls the real SOM TMF641 + Resource Inventory). Re-derive the step's
    PRIMARY integration from config_endpoints, which are the canonical
    source-of-truth: prefer the most-frequent external integration; fall
    back to whatever was originally there."""
    eps = step.get("config_endpoints") or []
    if not eps:
        return
    from collections import Counter
    counts = Counter(e.get("integration", "") for e in eps if e.get("integration"))
    # Strip internal/catch-all labels for primary-pick consideration.
    external = Counter({k: v for k, v in counts.items() if k not in _NON_PRIMARY_INTEGRATIONS})
    if external:
        primary = external.most_common(1)[0][0]
        # Only override if the current label is wrong/missing.
        current = step.get("integration", "")
        if current != primary and (not current or current in _NON_PRIMARY_INTEGRATIONS or primary != current):
            # Preserve original guess for diagnostic visibility.
            step["_integration_guess"] = current
            step["integration"] = primary
    # Always expose the full set of touched integrations so the UI / Swagger
    # attachment can use them.
    step["integrations_touched"] = sorted({e.get("integration", "") for e in eps if e.get("integration")})


def attach_config_endpoints_to_steps(model: dict, config_rows: list[dict]) -> None:
    """For each step in the model, attach the URL endpoints that its executing
    component declares in the active environment configs (preferring tst1)."""
    # Preferred environment order — tst1 first because that's where the user
    # validated his sample payloads.
    env_priority = ["tst1", "uat15", "uat13", "uat8", "prod", "tst2", "dev"]
    env_order = {e: i for i, e in enumerate(env_priority)}
    by_component_env: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in config_rows:
        by_component_env[(r["component"], r["environment"])].append(r)

    def best_env_rows(comp: str) -> list[dict]:
        envs = [(env_order.get(e, 99), e) for (c, e) in by_component_env if c == comp]
        if not envs:
            return []
        envs.sort()
        best_env = envs[0][1]
        return by_component_env[(comp, best_env)]

    for step in model["steps"]:
        comps = infer_components_for_step(step["name"], step.get("category", ""))
        if not comps:
            continue
        step_eps: list[dict] = []
        seen = set()
        for comp in comps:
            for r in best_env_rows(comp):
                if not r.get("url"):
                    continue
                # Skip noise: only keep URL-key configs, not feature flags.
                k = (r["key"] or "").upper()
                if not (k.endswith("_URL") or k.endswith("_HOST") or k.endswith("_ENDPOINT")
                        or k.endswith("_URI") or k.endswith("_BASE_URL")):
                    continue
                sig = (r["component"], r["key"])
                if sig in seen:
                    continue
                seen.add(sig)
                step_eps.append({
                    "component": r["component"],
                    "environment": r["environment"],
                    "key": r["key"],
                    "url": r["url"],
                    "integration": r.get("integration") or "",
                    "config_file": r.get("file") or "",
                    "line": r.get("line") or 0,
                })
        if step_eps:
            step["config_endpoints"] = step_eps
        # Also persist the inferred component hint so the UI can display it.
        if comps and not step.get("component"):
            step["component"] = comps[0]
        # Re-derive the step's PRIMARY integration from the canonical
        # config endpoints (overrides BPMN-mapper heuristic mislabels).
        _calibrate_step_integration(step)


# --------------------------------------------------------------------------
# String-literal name extraction.
#
# A huge number of "fields" in the POM domain are NOT Java member declarations
# but rather string-constants used as TMF characteristic-names (e.g. the
# constant `SUBSCRIPTION_ID_NAME = "SubscriptionID"` in
# CreateProductOrderService.java). These do not appear in the regular field
# scanner because that scanner only captures `private String foo;` style
# declarations. Without them, searching the dashboard for `SubscriptionID`,
# `correlationId`, `tvId`, `ShoppingCartId` etc. returns nothing — even
# though they drive critical business behaviour.
#
# This extractor walks every .java file under <root>/pom-repos/ and harvests
# string literals that look like business identifiers, attaching them to
# model['fields'] before field_lineage is built.
# --------------------------------------------------------------------------

# `static final String FOO_NAME = "Value";` (or FOO_KEY / FOO_TYPE / FOO_ID etc.)
_CONST_NAME_RE = re.compile(
    r'(?:public|private|protected)?\s*(?:static\s+)?(?:final\s+)?\s*String\s+'
    r'([A-Z][A-Z0-9_]*?(?:_NAME|_KEY|_ID|_TYPE|_ROLE|_FIELD|_PARAM|_CHARACTERISTIC|_PARAMETER|_CATEGORY|_OWNER|_ACTION))\s*=\s*'
    r'"([^"]{1,200})"'
)
# Camunda / Activiti runtime service: variable name literals.
_RUNTIME_VAR_RE = re.compile(r'setVariable\s*\(\s*"([A-Za-z][A-Za-z0-9_]{2,80})"\s*,')
# JSON-style "name": "Value" inside Java string literals (TMF characteristics).
_JSON_NAME_RE = re.compile(r'"name"\s*:\s*"([A-Za-z][A-Za-z0-9_]{2,80})"')
# Builder / setter literal-named characteristic: .name("Foo") / .setName("Foo")
_BUILDER_NAME_RE = re.compile(r'\.(?:set)?[Nn]ame\s*\(\s*"([A-Za-z][A-Za-z0-9_]{2,80})"\s*\)')
# put("FieldName", value) — common for ParameterMap / CharacteristicMap.
_MAP_PUT_RE = re.compile(r'\.put\s*\(\s*"([A-Za-z][A-Za-z0-9_]{2,80})"\s*,')


def _line_no(text: str, pos: int) -> int:
    return text.count("\n", 0, max(pos, 0)) + 1


def _java_class_at(text: str, pos: int) -> str:
    """Best-effort class name detection for the position in `text`."""
    head = text[: pos]
    m = list(re.finditer(r"\bclass\s+([A-Z][A-Za-z0-9_]+)", head))
    if not m:
        return ""
    return m[-1].group(1)


# Whitelist of literal values that we consider "real" business field names.
# These come from the user's payload samples plus general TMF/POM idioms.
# Anything matching is always kept; everything else still needs to pass the
# regex shape filter.
_FIELD_LITERAL_HINTS = {
    "subscriptionid", "shoppingcartid", "humanreadableid", "correlationid",
    "tvid", "caid", "alice", "aliceid", "ban", "msisdn", "iccid", "imsi",
    "productid", "providerid", "packagename", "ottcoupon", "streamingexternalid",
    "vlanid", "wsfootprint", "pppcredentialuser", "pppcredentialsecret",
    "connectionmediumtype", "billingpriceplancode", "agreementid", "orderid",
    "orderitemid", "productofferid", "productofferingid", "characteristic",
    "ftrinfo", "parameterinfo", "buyer", "seller", "subscriber",
    "fulfillmentuser", "agreementtype", "salesChannel", "saleschannel",
    "signaturetype", "documenttype", "documenttemplate", "agreementperiod",
    "agreementitem", "engagedparty", "externalidentifier", "consentid",
    "consenttype", "stbgrouptype", "footprint", "termtype", "termunit",
    "action", "actiontype", "productcategory", "tvpackage",
}


def extract_string_field_names(root_dir: Path, repos_subdir: str = "pom-repos") -> list[dict]:
    """Walk Java files under <root>/<repos_subdir>/, harvest string-literal field
    names, return them as field records ready to merge into model['fields'].
    """
    repos_root = root_dir / repos_subdir
    if not repos_root.exists():
        return []

    new_fields: list[dict] = []
    seen: set[tuple[str, str]] = set()  # (repo, normalized value) — dedupe across files
    scanned = 0

    SKIP_DIRS = {".git", "target", "build", "node_modules", "out", ".idea", ".gradle",
                 "_lineage_output", "_bpmn_process_output", "_process_lineage_output"}

    for dirpath, dirnames, filenames in os.walk(repos_root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".java"):
                continue
            p = Path(dirpath) / fn
            scanned += 1
            try:
                text = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                try:
                    text = p.read_text(encoding="cp1250", errors="replace")
                except (OSError, UnicodeError) as exc:
                    log.debug("skip unreadable java %s: %s", p, exc)
                    continue
            except OSError as exc:
                log.debug("skip unreadable java %s: %s", p, exc)
                continue
            try:
                rel = str(p.relative_to(repos_root)).replace("\\", "/")
            except ValueError as exc:
                log.debug("skip path outside repos root %s: %s", p, exc)
                continue
            repo = rel.split("/", 1)[0]

            def _emit(value: str, kind: str, alias: str, line: int, excerpt: str) -> None:
                # Tightening: skip very generic / noisy literals so the field
                # selector stays useful. Keep anything that resembles a
                # TMF/POM identifier (mixed case alnum, no spaces) OR that's
                # explicitly whitelisted.
                v = value.strip()
                if not v or len(v) > 80:
                    return
                if not re.match(r"^[A-Za-z][A-Za-z0-9_]*$", v):
                    # Allow only some hyphenated category-like names.
                    if not re.match(r"^[A-Z][A-Za-z0-9\-]+$", v):
                        return
                vn = normalize_token(v)
                if (repo, vn) in seen:
                    return
                # Skip ultra-common single-letter / 2-letter alphabet noise.
                if len(vn) < 3:
                    return
                # Skip Java-keyword-like literals.
                if vn in {"null", "true", "false", "yes", "no", "and", "or"}:
                    return
                seen.add((repo, vn))
                new_fields.append({
                    "repo": repo,
                    "file": rel,
                    "line": line,
                    "class_name": _java_class_at(text, m_start),
                    "field_name": v,
                    "field_type": kind,
                    "alias": alias,
                    "role": "string_constant",
                    "normalized": vn,
                    "evidence": excerpt[:240],
                })

            # 1) static-final-String constants named with field-name suffixes.
            for m in _CONST_NAME_RE.finditer(text):
                m_start = m.start()
                _emit(m.group(2), "constant", m.group(1), _line_no(text, m.start()), m.group(0))
            # 2) Camunda runtime variable names.
            for m in _RUNTIME_VAR_RE.finditer(text):
                m_start = m.start()
                _emit(m.group(1), "runtimeVariable", "", _line_no(text, m.start()), m.group(0))
            # 3) JSON-style characteristic names.
            for m in _JSON_NAME_RE.finditer(text):
                m_start = m.start()
                _emit(m.group(1), "characteristic", "", _line_no(text, m.start()), m.group(0))
            # 4) Builder/setter literal name args.
            for m in _BUILDER_NAME_RE.finditer(text):
                m_start = m.start()
                _emit(m.group(1), "builderName", "", _line_no(text, m.start()), m.group(0))
            # 5) put("Key", value) — characteristic-map style.
            for m in _MAP_PUT_RE.finditer(text):
                m_start = m.start()
                # Map keys are sometimes generic ("type", "value"); require
                # CamelCase OR whitelist OR length>=6 to filter out pure noise.
                v = m.group(1)
                if (re.match(r"^[a-z]+[A-Z]", v) or len(v) >= 6
                        or normalize_token(v) in _FIELD_LITERAL_HINTS):
                    _emit(v, "mapKey", "", _line_no(text, m.start()), m.group(0))

    print(f"  scanned {scanned} java files; harvested {len(new_fields)} string-literal field names")
    return new_fields


def load_payload_samples(out_dir: Path) -> tuple[dict, dict]:
    """Load curated real payload samples from <out>/payload_samples/_index.json.

    Returns:
        (samples_by_step_norm, milestone_aliases)

    Each sample folder may declare which BPMN step names it applies to and
    optionally a list of POM milestone aliases (e.g. "DocumentGenerationCompleted").
    """
    samples_root = out_dir / "payload_samples"
    idx_path = samples_root / "_index.json"
    if not idx_path.exists():
        return {}, {}
    try:
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError, UnicodeError) as exc:
        log.warning("cannot parse payload sample index %s: %s", idx_path, exc)
        return {}, {}

    samples_by_step: dict[str, list[dict]] = defaultdict(list)
    for entry in idx.get("samples", []):
        loaded_files: list[dict] = []
        any_generated = False
        any_mandatory: list[str] = []
        for fdef in entry.get("files", []):
            p = samples_root / fdef["path"]
            if not p.exists():
                continue
            try:
                content = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                content = p.read_text(encoding="cp1250", errors="replace")
            # Peek into JSON to detect generated/mandatory metadata.
            generated = False
            mandatory: list[str] = []
            if fdef.get("format", "json") == "json":
                try:
                    parsed = json.loads(content)
                    meta = (parsed or {}).get("_meta") if isinstance(parsed, dict) else None
                    if meta:
                        generated = bool(meta.get("generated"))
                        mandatory = list(meta.get("mandatory_fields") or [])
                except (json.JSONDecodeError, ValueError, TypeError) as exc:
                    log.debug("payload _meta peek failed for %s: %s", p, exc)
            if generated:
                any_generated = True
            if mandatory:
                for m in mandatory:
                    if m not in any_mandatory:
                        any_mandatory.append(m)
            loaded_files.append({
                "kind": fdef.get("kind", "request"),
                "format": fdef.get("format", "json"),
                "path": fdef["path"],
                "content": content,
                "generated": generated,
                "mandatory_fields": mandatory,
            })
        # Entry-level mandatory_fields override — for REAL samples (no _meta)
        # we still want to display the required field list, so the _index.json
        # can declare it explicitly per folder.
        entry_mandatory = list(entry.get("mandatory_fields") or [])
        merged_mandatory = list(dict.fromkeys(any_mandatory + entry_mandatory))
        # Sidecar `_meta.json` — for REAL samples we don't embed _meta inside
        # request.json (we want the JSON to stay byte-for-byte the captured
        # production payload). Instead a sibling `_meta.json` describes the
        # sample's provenance. Pick it up here so the dashboard's right panel
        # can render the same per-sample info as for generated samples.
        sidecar = {}
        sidecar_path = samples_root / entry.get("folder", "") / "_meta.json"
        if sidecar_path.exists():
            try:
                sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
                if not merged_mandatory:
                    merged_mandatory = list(sidecar.get("mandatory_fields") or [])
            except (json.JSONDecodeError, OSError, UnicodeError) as exc:
                log.warning("cannot parse sidecar %s: %s", sidecar_path, exc)
        sample = {
            "integration": entry.get("integration", ""),
            "system": entry.get("system", ""),
            "endpoint": entry.get("endpoint", ""),
            "folder": entry.get("folder", ""),
            "files": loaded_files,
            "milestone_aliases": entry.get("milestone_aliases", []),
            "generated": any_generated,
            "mandatory_fields": merged_mandatory,
            "meta_sidecar": sidecar,
        }
        # Index by every step name listed.
        for step_name in entry.get("step_names", []):
            samples_by_step[normalize_token(step_name)].append(sample)
        # Also index by milestone alias so we can match aliased BPMN names.
        for ms in entry.get("milestone_aliases", []):
            samples_by_step[normalize_token(ms)].append(sample)

    milestone_aliases = idx.get("milestone_aliases", {}) or {}
    return dict(samples_by_step), milestone_aliases


def _tier_for_step(step: dict) -> str:
    """Trust-tier for a process step.

    HIGH:   real BPMN element with explicit name and a config endpoint attached.
    MEDIUM: real BPMN element with name (no config endpoint), OR mapper-fallback
            shell with milestone alias.
    LOW:    synthesized / unnamed / generated-fallback step.
    """
    origin = (step.get("origin") or "").lower()
    has_cfg = bool(step.get("config_endpoints"))
    has_alias = bool(step.get("milestone_alias"))
    name = (step.get("name") or "").strip()
    source_file = (step.get("source_file") or "").lower()
    if not name or "synthesized" in (step.get("source_type") or "").lower():
        return "LOW"
    if origin == "framework" and has_cfg:
        return "HIGH"
    if origin == "mapper" and has_cfg:
        return "HIGH"
    if "generated fallback" in source_file:
        return "LOW" if not has_alias else "MED"
    if has_alias or has_cfg:
        return "MED"
    return "LOW"


def _tier_for_payload_sample(sample: dict) -> str:
    """HIGH = user-provided real example; MED = code-derived generated placeholder."""
    return "MED" if sample.get("generated") else "HIGH"


def _tier_for_config_endpoint(ep: dict) -> str:
    """Config endpoints from pom-configs are always HIGH (canonical source-of-truth)."""
    return "HIGH"


def _tier_for_field(f: dict) -> str:
    """Field trust tier based on extraction provenance."""
    role = (f.get("role") or "").lower()
    if role == "string_constant":
        ftype = (f.get("field_type") or "").lower()
        if ftype in {"constant", "characteristic"}:
            return "MED"
        return "LOW"
    if f.get("class_name") and ("Dto" in f["class_name"] or "Request" in f["class_name"] or "Response" in f["class_name"]):
        return "HIGH"
    if f.get("file") and f.get("line"):
        return "MED"
    return "LOW"


# Curated business-flow order for B2C-NewAcquisition-WSI milestones.
# The BPMN XML element order does NOT match the actual order of operations
# (subprocesses appear in document order, not execution order). This list
# encodes the order an architect would draw on a whiteboard for the
# establishment happy path. Items are normalized via normalize_token() to
# tolerate minor name drift.
_B2C_WSI_MILESTONE_ORDER = [
    # Prologue (pre-BPMN, in api-source)
    "Order Capture & Cart Submit",
    "Data Enrichment (EPC Product Catalog)",
    # Fulfillment start (DELIVERY lane bottom-left)
    "Wholesale Partner Order Fulfillment Start",
    # PREPARATION lane (parallel — MUST BE DONE before WS activation)
    "Customer Administration",                  # Promote2Customer
    "Yettel Account Finalization",              # DUP activate
    "Activate Full Discount",
    "Resource Allocation",
    "Creating Products in Product Inventory",
    "Wholesale Partner Order Creation",
    "Order Preparation Customer Notification",
    # Wholesale partner provisions the physical line (long wait state)
    "Wholesale Partner Order Pending",
    "Wholesale Internet Activation",
    # ACTIVATION lane (post-physical-install)
    "Activate Resources",
    "Activate Products in Product Inventory",
    "Product Overlay Administration",
    "Consent Administration",
    "Agreement Administration",
    "SAP Goods Issue",
    "Create Documents",
    # Completion + close-out notification
    "Wholesale Partner Order Fulfillment Completed",
    "Successful Order Customer Notification",
]


def _reorder_milestones_for_business_flow(model: dict) -> None:
    """Override sequence_index of B2C-NewAcquisition-WSI milestones to match
    the curated business-flow order — overrides the BPMN XML document order
    (which is layout-driven, not execution-driven)."""
    target_cat = "B2C-NewAcquisition-WSI"
    order_map = {normalize_token(name): i * 10 for i, name in enumerate(_B2C_WSI_MILESTONE_ORDER, start=1)}
    for s in model["steps"]:
        if s.get("category") != target_cat:
            continue
        key = normalize_token(s.get("name") or "")
        if key in order_map:
            # Prologue keeps its negative ordering; everything else gets the
            # curated sequence so the box-flow / Sankey render in the right
            # order. Original sequence_index is preserved as a separate field
            # for diagnostic purposes.
            new_seq = order_map[key]
            if s.get("sequence", 0) >= 0:
                s["_bpmn_sequence"] = s.get("sequence")
                s["sequence"] = new_seq


def _inject_prologue_milestones(model: dict) -> None:
    """The Activiti BPMN file describes the fulfillment phase only — it starts
    with `Start fulfillment` and assumes the product order has already been
    captured + enriched by the api-source service. For the architect-facing
    design baseline the user expects to SEE the prologue too:

        Order Capture/Cart Submit   ─► POM api-source ─► TMF622 productOrder
        Data Enrichment (EPC)       ─► EPC Product Catalog
        ... then the BPMN flow begins ...

    We inject these as 2 synthetic milestones with sequence -2 and -1 so that
    they sort to the front of every category-by-category view. Trust tier is
    MED (deduced from code + config, not from a BPMN element)."""
    prologue_specs = [
        {
            "id": "prologue-order-capture",
            "name": "Order Capture & Cart Submit",
            "sequence": -2,
            "component": "api-source",
            "integration": "POM Product Ordering API (api-source)",
            "milestone_alias": "OrderCaptured",
            "notes": "POST /productOrder against POM api-source. Cart finalized, ShoppingCartId + SubscriptionID populated, customer party-role attached.",
        },
        {
            "id": "prologue-epc-enrichment",
            "name": "Data Enrichment (EPC Product Catalog)",
            "sequence": -1,
            "component": "api-source",
            "integration": "EPC / Product Catalog",
            "milestone_alias": "EpcDataEnrichmentCompleted",
            "notes": "api-source resolves the product offering against EPC product-catalog (productSpec, characteristic schema, validators). Required before fulfillment can launch.",
        },
    ]

    # Order capture and the unconditional CreateProductOrderService enrichment
    # happen before every BPMN fulfillment flow.  Restricting the prologue to a
    # single WSI category hid valid inbound/EPC lineage for the other current
    # order categories, so derive the scope from the generated snapshot.
    target_cats = {str(s.get("category") or "") for s in model["steps"] if s.get("category")}
    existing_step_ids = {s["id"] for s in model["steps"]}
    for cat in target_cats:
        if not any(s["category"] == cat for s in model["steps"]):
            continue
        for spec in prologue_specs:
            if spec["id"] in existing_step_ids:
                continue
            step = {
                "id": spec["id"],
                "category": cat,
                "name": spec["name"],
                "sequence": spec["sequence"],
                "confidence": 0.9,
                "component": spec["component"],
                "integration": spec["integration"],
                "source_file": "<synthetic prologue — POM api-source pre-fulfillment>",
                "source_type": "synthetic_prologue",
                "origin": "prologue",
                "path_kind": "happy",
                "bpmn_kind": "subprocess",
                "is_milestone": True,
                "is_business_action": False,
                "milestone_alias": spec["milestone_alias"],
                "trust_tier": "MED",
                "endpoints": [],
                "sent_fields": [],
                "received_fields": [],
                "mappings": [],
                "evidence": [],
                "notes": spec["notes"],
            }
            # Attach config endpoints if we know the URL key on api-source.
            # The config-index calls this repo "api" (not "api-source"). We
            # also accept "api-source" + "api-config" for forward compatibility.
            api_component_names = {"api", "api-source", "api-config"}
            seen_cfg = set()
            # Preferred env order (mirror attach_config_endpoints_to_steps).
            env_priority = {"tst1": 0, "uat15": 1, "uat13": 2, "uat8": 3, "prod": 4, "tst2": 5, "dev": 6}
            for r in sorted(
                model.get("config_endpoints") or [],
                key=lambda x: env_priority.get(x.get("environment", ""), 99),
            ):
                if r.get("component") not in api_component_names:
                    continue
                key_upper = (r.get("key") or "").upper()
                if not (key_upper.endswith("_URL") or key_upper.endswith("_ENDPOINT")
                        or key_upper.endswith("_HOST") or key_upper.endswith("_URI")
                        or key_upper.endswith("_BASE_URL")):
                    continue
                # Dedupe by (component, key) — pick best env only.
                sig = (r.get("component"), r.get("key"))
                if sig in seen_cfg:
                    continue
                seen_cfg.add(sig)
                if spec["integration"] == "EPC / Product Catalog" and r.get("integration") == "EPC / Product Catalog":
                    step["config_endpoints"] = step.get("config_endpoints", []) + [r]
                if spec["integration"] == "POM Product Ordering API (api-source)" and key_upper.startswith("POM_API"):
                    step["config_endpoints"] = step.get("config_endpoints", []) + [r]
            # Order Capture sits ON the api-source service itself — the inbound
            # URL is the api-source's own service URL. The "api" config doesn't
            # declare it (the service can't have a config that points to
            # itself), so pull POM_API_API_URL from any other component that
            # references it.
            if spec["integration"] == "POM Product Ordering API (api-source)" and not step.get("config_endpoints"):
                for r in (model.get("config_endpoints") or []):
                    if (r.get("environment") == "tst1"
                            and (r.get("key") or "").upper() == "POM_API_API_URL"):
                        synthetic = dict(r)
                        synthetic["integration"] = "POM Product Ordering API (api-source)"
                        step["config_endpoints"] = [synthetic]
                        break
            # Populate integrations_touched from the attached config endpoints so
            # downstream UI / Swagger lookup sees the prologue as a fully-fledged
            # step. Without this the BPMN-view detail panel was empty.
            step["integrations_touched"] = sorted({
                e.get("integration", "") for e in (step.get("config_endpoints") or [])
                if e.get("integration")
            })
            # Attach Swagger operations for the prologue's integration so the
            # right-side panel shows the EPC GET productOffering / specification
            # / offeringPrice operations the api-source actually calls.
            sw_by_int = model.get("swagger_by_integration") or {}
            relevant = []
            primary = step.get("integration") or ""
            if primary and primary in sw_by_int:
                relevant.append(primary)
            for ig in step["integrations_touched"]:
                if ig and ig in sw_by_int and ig not in relevant:
                    relevant.append(ig)
            collected = []
            for ig in relevant:
                for o in sw_by_int.get(ig, []):
                    collected.append({
                        "path": o["path"],
                        "method": o["method"],
                        "operationId": o["operationId"],
                        "summary": o["summary"],
                        "spec_title": o["_spec_title"],
                        "spec_version": o["_spec_version"],
                        "request_required": o["request_required"],
                        "request_sample": o["request_sample"],
                        "request_fields": o.get("request_fields") or [],
                        "response_fields": o.get("response_fields") or [],
                        "response_codes": list((o.get("responses") or {}).keys()),
                        "_integration": ig,
                    })
                    if len(collected) >= 40:
                        break
                if len(collected) >= 40:
                    break
            if collected:
                step["swagger_ops"] = collected
            # Attach curated real payload samples for this prologue step so the
            # right-side payload panel is populated (the main sample-attachment
            # loop runs BEFORE prologue injection and would otherwise miss this).
            samples_by_step = model.get("_samples_by_step", {})
            keys = [normalize_token(step["name"])]
            if step.get("milestone_alias"):
                keys.append(normalize_token(step["milestone_alias"]))
            hits = []
            seen_folders = set()
            for k in keys:
                for s in samples_by_step.get(k, []):
                    if s["folder"] in seen_folders:
                        continue
                    seen_folders.add(s["folder"])
                    hits.append(s)
            if hits:
                model["step_payloads"].setdefault(step["id"], {
                    "endpoints": step["endpoints"], "request": [], "response": [],
                })
                model["step_payloads"][step["id"]]["real_examples"] = hits
            model["steps"].append(step)


def _attach_trust_tiers(model: dict) -> None:
    """Decorate every step, payload sample, config endpoint and field with a
    `trust_tier` enum ('HIGH' | 'MED' | 'LOW'). This is what the UI uses for
    the colored confidence badge."""
    for s in model["steps"]:
        s["trust_tier"] = _tier_for_step(s)
    for ep in model["endpoints"]:
        # Code-scanned endpoint without explicit config URL is MED at best.
        ep["trust_tier"] = "MED" if ep.get("integration") else "LOW"
    for f in model["fields"]:
        f["trust_tier"] = _tier_for_field(f)
    for sp in (model.get("step_payloads") or {}).values():
        for ex in sp.get("real_examples", []) or []:
            ex["trust_tier"] = _tier_for_payload_sample(ex)
    for row in model.get("config_endpoints", []) or []:
        row["trust_tier"] = _tier_for_config_endpoint(row)


def enrich(model: dict, out_dir: Path | None = None, root_dir: Path | None = None) -> dict:
    # Harvest string-literal characteristic / variable / map-key names so the
    # field selector and field-lineage tracer surface business identifiers
    # like "SubscriptionID" that don't appear as Java member fields.
    if root_dir is not None:
        literal_fields = extract_string_field_names(root_dir)
        existing_keys = {(f["repo"], f["normalized"]) for f in model["fields"]}
        added = 0
        for f in literal_fields:
            k = (f["repo"], f["normalized"])
            if k in existing_keys:
                continue
            existing_keys.add(k)
            model["fields"].append(f)
            added += 1
        print(f"  string-literal fields added: {added}")

    model["payloads"] = build_payloads(model)
    attach_step_evidence(model)
    model["step_payloads"] = build_step_payloads(model)
    model["field_lineage"] = build_field_lineage(model)
    summarize_facets(model)

    # Derive subprocess-to-component mapping FROM the BPMN itself (rather
    # than from hand-curated heuristic tables, which were error-prone — e.g.
    # 'Activate Resources' was wrongly mapping to st-som). Authoritative.
    if root_dir is not None:
        _derive_subprocess_components_from_bpmn(root_dir)
        if _BPMN_DERIVED_SUBPROCESS_COMPONENTS:
            print(f"  BPMN-derived subprocess->component map: {len(_BPMN_DERIVED_SUBPROCESS_COMPONENTS)} entries")

    # Config-derived endpoint enrichment — the canonical source for which
    # external URL each component is configured to call in each env.
    if root_dir is not None:
        config_rows = load_config_endpoints(root_dir)
        if config_rows:
            attach_config_endpoints_to_steps(model, config_rows)
            model["config_endpoints"] = config_rows
            with_cfg = sum(1 for s in model["steps"] if s.get("config_endpoints"))
            print(f"  steps with config-derived endpoints: {with_cfg} / {len(model['steps'])}")
            # Build a compact components map keyed off the config rows for
            # the Endpoint-Map view.
            comp_index: dict[str, dict] = {}
            for r in config_rows:
                c = r["component"]
                if c not in comp_index:
                    comp_index[c] = {"name": c, "envs": set(), "integrations": defaultdict(set), "url_count": 0}
                comp_index[c]["envs"].add(r["environment"])
                if r.get("integration") and r.get("url"):
                    comp_index[c]["integrations"][r["integration"]].add(r["url"])
                    comp_index[c]["url_count"] += 1
            comp_list = []
            for c, d in sorted(comp_index.items()):
                comp_list.append({
                    "name": c,
                    "envs": sorted(d["envs"]),
                    "url_count": d["url_count"],
                    "integrations": [
                        {"name": ig, "urls": sorted(urls)[:10]}
                        for ig, urls in sorted(d["integrations"].items())
                    ],
                })
            model["config_components"] = comp_list

    # Curated real payload samples — these take visual priority in the
    # dashboard's right detail panel because they are ground-truth examples
    # from production traffic, not heuristic reconstructions.
    if out_dir is not None:
        samples_by_step, milestone_aliases = load_payload_samples(out_dir)
        # Stash for use by _inject_prologue_milestones (runs later).
        model["_samples_by_step"] = samples_by_step
        # Attach milestone alias to each step by normalized name lookup.
        for step in model["steps"]:
            alias = milestone_aliases.get(step["name"], "")
            step["milestone_alias"] = alias
        # Attach real samples to step_payloads.
        for step in model["steps"]:
            keys = [normalize_token(step["name"])]
            if step.get("milestone_alias"):
                keys.append(normalize_token(step["milestone_alias"]))
            hits = []
            seen_folders = set()
            for k in keys:
                for s in samples_by_step.get(k, []):
                    if s["folder"] in seen_folders:
                        continue
                    seen_folders.add(s["folder"])
                    hits.append(s)
            if hits:
                model["step_payloads"].setdefault(step["id"], {
                    "endpoints": step["endpoints"], "request": [], "response": [],
                })
                model["step_payloads"][step["id"]]["real_examples"] = hits
        model["milestone_aliases"] = milestone_aliases

    # Load OpenAPI / Swagger specs and attach matching operations to steps.
    if root_dir is not None:
        swagger_dir = root_dir / CONFIG.swaggers_subdir
        if not swagger_dir.exists() and (root_dir / "Swaggers").exists():
            swagger_dir = root_dir / "Swaggers"  # legacy fallback
        sw = load_all_swaggers(swagger_dir, evidence_root=root_dir)
        model["swagger_specs"] = sw["specs"]
        model["swagger_by_integration"] = sw["by_integration"]
        if sw.get("reload_report") is not None and out_dir is not None:
            model["swagger_reload_report"] = _write_swagger_reload_report(
                sw["reload_report"],
                out_dir / "swagger_reload_report.json",
                out_dir / "swagger_reload_report.md",
            )
        if sw["specs"]:
            discovered = len(sw.get("discovered_specs") or sw["specs"])
            print(f"  Swagger relevance audit: {discovered} candidate, "
                  f"{len(sw['specs'])} active, {discovered - len(sw['specs'])} skipped")
            print(f"  loaded {len(sw['specs'])} relevant Swagger specs, "
                  f"{sum(len(ops) for ops in sw['by_integration'].values())} operations across "
                  f"{len(sw['by_integration'])} integrations")
        # Attach matching operations to each step. A step may touch SEVERAL
        # external integrations (e.g. Activate Resources hits both Resource
        # Inventory + Service Order Management). We gather ops from ALL the
        # integrations that show up in the step's config endpoints.
        by_int = sw["by_integration"]
        for step in model["steps"]:
            relevant: list[str] = []
            primary = step.get("integration") or ""
            if primary and primary in by_int:
                relevant.append(primary)
            for ig in (step.get("integrations_touched") or []):
                if ig and ig in by_int and ig not in relevant:
                    relevant.append(ig)
            if not relevant:
                continue
            collected: list[dict] = []
            for ig in relevant:
                for o in by_int.get(ig, []):
                    collected.append({
                        "path": o["path"],
                        "method": o["method"],
                        "operationId": o["operationId"],
                        "summary": o["summary"],
                        "spec_title": o["_spec_title"],
                        "spec_version": o["_spec_version"],
                        "request_required": o["request_required"],
                        "request_sample": o["request_sample"],
                        "request_fields": o.get("request_fields") or [],
                        "response_fields": o.get("response_fields") or [],
                        "response_codes": list((o.get("responses") or {}).keys()),
                        "_integration": ig,
                    })
                    if len(collected) >= 40:
                        break
                if len(collected) >= 40:
                    break
            step["swagger_ops"] = collected

    # Discover evidence-backed inbound caller systems before building the
    # catalog/export.  Reusable OpenAPI request examples are the authority.
    discover_source_participants(model)

    # Inject the prologue milestones (Order Capture + EPC enrichment) that
    # exist in the api-source codebase but predate the Activiti BPMN file.
    _inject_prologue_milestones(model)

    # Attach code-source-of-truth (5-iteration audit findings) — this is the
    # authoritative canonical call per milestone, derived directly from Java
    # client code + OpenAPI-generated API methods + tst1 config base URLs.
    # See _lineage_output/code_source_of_truth.json for full provenance.
    if out_dir is not None:
        cs_path = out_dir / "code_source_of_truth.json"
        if cs_path.exists():
            try:
                cs = json.loads(cs_path.read_text(encoding="utf-8"))
                milestones = cs.get("milestones") or {}
                attached = 0
                for s in model["steps"]:
                    if s.get("name") in milestones:
                        s["code_truth"] = milestones[s["name"]]
                        attached += 1
                print(f"  code_source_of_truth attached to {attached} steps")
            except (json.JSONDecodeError, OSError, UnicodeError, KeyError, TypeError) as exc:
                log.warning("cannot apply code_source_of_truth.json: %s", exc)

    _attach_verified_step_evidence(model)

    # Override BPMN document-order sequence with curated business-flow order
    # for the B2C-NewAcquisition-WSI establishment happy path.
    _reorder_milestones_for_business_flow(model)

    # Trust-tier decoration — UI uses this to render HIGH/MED/LOW badges.
    _attach_trust_tiers(model)

    # Convert set-typed fields to lists for JSON.
    for c in model["categories"]:
        if isinstance(c.get("integrations"), set):
            c["integrations"] = sorted(c["integrations"])
    return model


def _canon_integration_key(name: str) -> str:
    """Canonical integration identity: lowercase alnum tokens, sorted — matches
    the front-end _canonKey() so 'SOM'=='som', 'Customer / BAN'=='ban / customer'."""
    toks = re.findall(r"[a-z0-9]+", (name or "").lower())
    return " ".join(sorted(toks)) if toks else ""


def _participant_identity(value: str) -> str:
    """Normalize spelling variants such as CartToOrder and Cart2Order."""
    text = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", str(value or ""))
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    tokens = ["2" if token == "to" else token for token in tokens]
    return "".join(tokens)


def _walk_example_strings(value: object, path: str = ""):
    if isinstance(value, dict):
        for key, child in value.items():
            next_path = f"{path}.{key}" if path else str(key)
            if isinstance(child, str):
                yield next_path, str(key), child
            yield from _walk_example_strings(child, next_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _walk_example_strings(child, f"{path}[{index}]")


def _flatten_example_fields(value: object, path: str = ""):
    if isinstance(value, dict):
        for key, child in value.items():
            next_path = f"{path}.{key}" if path else str(key)
            yield str(key), next_path, child
            yield from _flatten_example_fields(child, next_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            # Keep the concrete occurrence for evidence traceability; callers
            # separately canonicalise it to [] when building field identity.
            yield from _flatten_example_fields(child, f"{path}[{index}]")


def _example_value_profile(value: object) -> tuple[str, int | None]:
    if value is None:
        return "null", None
    if isinstance(value, bool):
        return "boolean", None
    if isinstance(value, int):
        return "integer", len(str(abs(value)))
    if isinstance(value, float):
        return "number", len(str(value))
    if isinstance(value, str):
        return "string", len(value)
    if isinstance(value, list):
        return "array", len(value)
    if isinstance(value, dict):
        return "object", len(value)
    return type(value).__name__.lower(), None


def _canonical_payload_path(value: str) -> str:
    return re.sub(r"\[\d+\]", "[]", str(value or ""))


def discover_source_participants(model: dict) -> None:
    """Discover explicit callers of POM-served APIs from current OpenAPI examples.

    This intentionally uses evidence-bearing owner/source markers only.  It is
    not a static alias table: source names, categories and fields are rebuilt
    from the active Swagger snapshot on every generation.
    """
    marker_keys = {
        "owner", "source", "sourcesystem", "originatingsystem", "sender",
        "clientapplication", "sourceapplication", "channelowner",
    }
    grouped: dict[str, dict] = {}
    for spec in model.get("swagger_specs", []) or []:
        integration = str(spec.get("integration") or "")
        if not integration.startswith("POM "):
            continue
        for operation in spec.get("operations", []) or []:
            if str(operation.get("method") or "").upper() not in {"POST", "PUT", "PATCH"}:
                continue
            request_examples = operation.get("request_examples", []) or []
            schema_fields = operation.get("request_fields", []) or []
            schema_by_path = {
                _canonical_payload_path(str(field.get("path") or "")): field
                for field in schema_fields if field.get("path")
            }
            schema_by_leaf: dict[str, list[dict]] = {}
            for field in schema_fields:
                schema_by_leaf.setdefault(str(field.get("name") or ""), []).append(field)
            known_identities: set[str] = set()
            for example in request_examples:
                payload = example.get("value")
                for _field_path, key, raw in _walk_example_strings(payload):
                    if re.sub(r"[^a-z0-9]", "", key.lower()) in marker_keys:
                        identity = _participant_identity(raw)
                        if identity and not any(blocked in identity for blocked in ("pom", "grip", "tmf")):
                            known_identities.add(identity)
            for example in request_examples:
                payload = example.get("value")
                if not isinstance(payload, (dict, list)):
                    continue
                strings = list(_walk_example_strings(payload))
                candidates = []
                for field_path, key, raw in strings:
                    if re.sub(r"[^a-z0-9]", "", key.lower()) not in marker_keys:
                        continue
                    identity = _participant_identity(raw)
                    if not identity or len(identity) < 4:
                        continue
                    if any(blocked in identity for blocked in ("pom", "grip", "tmf")):
                        continue
                    candidates.append((identity, raw, field_path))
                # Once a source identity is established by a structural marker
                # in this operation, equivalent explicit strings elsewhere
                # (for example note.text="Cart2Order") are valid aliases and
                # source evidence for that example/category as well.
                for field_path, _key, raw in strings:
                    identity = _participant_identity(raw)
                    if identity in known_identities and not any(item[0] == identity for item in candidates):
                        candidates.append((identity, raw, field_path))
                for identity, raw, marker_path in candidates:
                    item = grouped.setdefault(identity, {
                        "name_variants": set(), "categories": set(), "fields": {},
                        "operations": set(), "evidence": set(), "role": "INBOUND_PAYLOAD_SOURCE",
                    })
                    item["name_variants"].add(raw)
                    for _p, _k, text in strings:
                        if _participant_identity(text) == identity:
                            item["name_variants"].add(text)
                    category = str(payload.get("category") or "") if isinstance(payload, dict) else ""
                    if category:
                        item["categories"].add(category)
                    operation_key = f"{operation.get('method') or ''} {operation.get('path') or ''}".strip()
                    item["operations"].add(operation_key)
                    evidence = (
                        str(spec.get("file") or ""), str(operation.get("operationId") or ""),
                        str(example.get("name") or ""), marker_path, category,
                    )
                    item["evidence"].add(evidence)
                    for field_name, field_path, value in _flatten_example_fields(payload):
                        canonical_path = _canonical_payload_path(field_path)
                        bucket = item["fields"].setdefault((field_name, canonical_path), {
                            "evidence": set(), "observed_types": set(), "observed_lengths": [],
                            "schema": {},
                        })
                        # Preserve both the source marker and the exact field
                        # occurrence.  Participant-level evidence proves who
                        # sent the example; field-level evidence proves where
                        # this particular value shape was observed.
                        bucket["evidence"].add((*evidence, field_path))
                        observed_type, observed_length = _example_value_profile(value)
                        bucket["observed_types"].add(observed_type)
                        if observed_length is not None:
                            bucket["observed_lengths"].append(observed_length)
                        schema = schema_by_path.get(canonical_path)
                        if not schema and len(schema_by_leaf.get(field_name, [])) == 1:
                            schema = schema_by_leaf[field_name][0]
                        if schema:
                            bucket["schema"] = dict(schema)
    participants = []
    for identity, item in sorted(grouped.items()):
        variants = sorted(item.pop("name_variants"), key=lambda value: ("2" not in value, len(value), value.casefold()))
        name = variants[0] if variants else identity
        fields = []
        for (field_name, field_path), profile in sorted(item.pop("fields").items()):
            evidence = profile["evidence"]
            schema = profile.get("schema") or {}
            fields.append({
                "name": field_name, "path": field_path,
                "evidence_count": len(evidence),
                "categories": sorted({e[4] for e in evidence if e[4]}),
                "evidence": [
                    {
                        "spec": e[0], "operation_id": e[1], "example": e[2],
                        "source_marker_path": e[3], "category": e[4], "field_path": e[5],
                    }
                    for e in sorted(evidence)
                ],
                "observed_types": sorted(profile["observed_types"]),
                "observed_max_length": max(profile["observed_lengths"], default=None),
                "declared_type": str(schema.get("type") or ""),
                "declared_type_candidates": list(schema.get("type_candidates") or []),
                "declared_format": str(schema.get("format") or ""),
                "declared_min_length": schema.get("min_length"),
                "declared_max_length": schema.get("max_length"),
                "declared_minimum": schema.get("minimum"),
                "declared_maximum": schema.get("maximum"),
                "declared_min_items": schema.get("min_items"),
                "declared_max_items": schema.get("max_items"),
                "required": bool(schema.get("required", False)),
                "nullable": bool(schema.get("nullable", False)),
                "enum": list(schema.get("enum") or []),
                "enum_domain_candidates": list(schema.get("enum_domain_candidates") or []),
                "pattern": str(schema.get("pattern") or ""),
                "schema_composition_modes": list(schema.get("schema_composition_modes") or []),
            })
        participants.append({
            "key": identity, "name": name, "aliases": variants,
            "role": item["role"], "categories": sorted(item["categories"]),
            "operations": sorted(item["operations"]), "fields": fields,
            "evidence": [
                {"spec": e[0], "operation_id": e[1], "example": e[2], "marker_path": e[3], "category": e[4]}
                for e in sorted(item["evidence"])
            ],
        })
    model["source_participants"] = participants
    print(f"  explicit inbound source participants: {len(participants)}")


def build_systems_catalog(model: dict) -> None:
    """Aggregate a per-system catalog (Systems Catalog modal) from everything the
    model already knows: swagger specs (title/version/description/file), config
    endpoints (canonical URLs per env), steps (which categories/steps touch the
    system), components, and field traffic. Curated descriptions come from the
    project profile (CONFIG.system_descriptions). Purely additive."""
    curated: dict[str, dict] = {}
    for name, entry in CONFIG.system_descriptions.items():
        k = _canon_integration_key(name)
        if k:
            curated[k] = {"display": name, **entry}

    cat: dict[str, dict] = {}

    def entry_for(name: str) -> dict | None:
        k = _canon_integration_key(name)
        if not k or k in {"unknown", "integration unknown", "config endpoint",
                          "endpoint external https"}:
            return None
        e = cat.get(k)
        if e is None:
            e = cat[k] = {
                "key": k, "name": name, "_name_votes": {},
                "description": "", "data_stored": "", "notes": "",
                "specs": [], "_spec_files": set(),
                "config_urls": [], "_cfg_seen": set(),
                "components": set(),
                "steps_by_category": {},
                "sent_fields": 0, "received_fields": 0, "ops_count": 0,
                "main_resources": [],
            }
        e["_name_votes"][name] = e["_name_votes"].get(name, 0) + 1
        return e

    # Steps → categories, components, field traffic.
    for s in model.get("steps", []) or []:
        ig = s.get("integration") or ""
        e = entry_for(ig)
        if e is not None:
            label = s.get("milestone_alias") or s.get("name") or ""
            e["steps_by_category"].setdefault(s.get("category") or "?", [])
            lst = e["steps_by_category"][s.get("category") or "?"]
            if label and label not in lst and len(lst) < 12:
                lst.append(label)
            if s.get("component"):
                e["components"].add(s["component"])
            e["sent_fields"] += len(s.get("sent_fields") or [])
            e["received_fields"] += len(s.get("received_fields") or [])
        # Config endpoints attached to steps also vote for their integration.
        for ce in s.get("config_endpoints") or []:
            e2 = entry_for(ce.get("integration") or "")
            if e2 is not None and ce.get("component"):
                e2["components"].add(ce["component"])

    # Global config endpoints → canonical URLs (dedup by component+key+env).
    for ce in model.get("config_endpoints", []) or []:
        e = entry_for(ce.get("integration") or "")
        if e is None:
            continue
        sig = (ce.get("component") or "", ce.get("key") or "", ce.get("environment") or "")
        if sig in e["_cfg_seen"]:
            continue
        e["_cfg_seen"].add(sig)
        if len(e["config_urls"]) < 40:
            e["config_urls"].append({
                "key": ce.get("key") or "", "url": ce.get("url") or ce.get("value") or "",
                "env": ce.get("environment") or "", "component": ce.get("component") or "",
            })
        if ce.get("component"):
            e["components"].add(ce["component"])

    # Swagger specs → title/version/description/file + ops count + main resources.
    for sp in model.get("swagger_specs", []) or []:
        e = entry_for(sp.get("integration") or "")
        if e is None:
            continue
        fname = sp.get("file") or ""
        if fname and fname not in e["_spec_files"]:
            e["_spec_files"].add(fname)
            e["specs"].append({
                "title": sp.get("title") or fname, "version": sp.get("version") or "",
                "file": fname, "ops": sp.get("operation_count") or len(sp.get("operations") or []),
            })
            if not e["description"] and sp.get("description"):
                e["description"] = sp["description"]
        e["ops_count"] += sp.get("operation_count") or len(sp.get("operations") or [])
        roots: dict[str, int] = {}
        for op in sp.get("operations") or []:
            segs = [t for t in (op.get("path") or "").split("/") if t and not t.startswith("{")]
            if segs:
                root = "/" + segs[0]
                roots[root] = roots.get(root, 0) + 1
        for root in sorted(roots, key=lambda r: -roots[r])[:5]:
            if root not in e["main_resources"]:
                e["main_resources"].append(root)

    # Explicit inbound callers discovered from request examples are systems in
    # their own right even though they do not own a Swagger or outbound URL.
    for participant in model.get("source_participants", []) or []:
        e = entry_for(participant.get("name") or "")
        if e is None:
            continue
        e["description"] = e["description"] or (
            "A POM által kiszolgált API explicit, OpenAPI-példával bizonyított "
            "bejövő forrásrendszere."
        )
        e["data_stored"] = e["data_stored"] or "A bejövő ProductOrder request aktuális payloadmezői."
        e["notes"] = e["notes"] or "A forrásazonosság owner/source markerből származik; nem endpointnév-heurisztika."
        e["received_fields"] += len(participant.get("fields") or [])
        for category in participant.get("categories") or ["?"]:
            e["steps_by_category"].setdefault(category, [])
            if "Order Capture & Cart Submit" not in e["steps_by_category"][category]:
                e["steps_by_category"][category].append("Order Capture & Cart Submit")
        e["components"].add("api-source")

    # Curated profile descriptions override/extend the derived ones.
    for k, cur in curated.items():
        e = cat.get(k)
        if e is None:
            e = cat[k] = {
                "key": k, "name": cur.get("display") or k, "_name_votes": {},
                "description": "", "data_stored": "", "notes": "",
                "specs": [], "_spec_files": set(), "config_urls": [], "_cfg_seen": set(),
                "components": set(), "steps_by_category": {},
                "sent_fields": 0, "received_fields": 0, "ops_count": 0, "main_resources": [],
            }
        if cur.get("description"):
            e["description"] = cur["description"]
        if cur.get("data_stored"):
            e["data_stored"] = cur["data_stored"]
        if cur.get("notes"):
            e["notes"] = cur["notes"]
        if cur.get("display"):
            e["_name_votes"][cur["display"]] = e["_name_votes"].get(cur["display"], 0) + 100

    out = []
    for e in cat.values():
        votes = e.pop("_name_votes")
        if votes:
            e["name"] = sorted(votes.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        e.pop("_spec_seen", None)
        e["components"] = sorted(e.pop("components"))
        e.pop("_cfg_seen", None)
        e.pop("_spec_files", None)
        e["steps_by_category"] = [
            {"category": c, "steps": names}
            for c, names in sorted(e["steps_by_category"].items())
        ]
        out.append(e)
    out.sort(key=lambda e: e["name"].lower())
    model["systems_catalog"] = out
    print(f"  systems catalog: {len(out)} systems "
          f"({sum(1 for e in out if e['description'])} with descriptions)")


def cap_for_html(model: dict, *, max_step_rows: int = 40, max_top_rows: int = 8000,
                 max_field_lineage_subrows: int = 30) -> dict:
    """Produce a slimmed copy of the model safe to embed in HTML.

    The original `dashboard_index.json` keeps full fidelity for downstream
    tooling, but a 200MB+ JSON embedded in a single HTML file is unusable in
    browsers. This trim caps per-step evidence lists, drops empty-field rows,
    and limits the global arrays.
    """
    slim = dict(model)

    def _trim_evidence_list(rows: list[dict], cap: int) -> list[dict]:
        # Drop rows with no field_name (mostly endpoint/config noise that already
        # surfaces under .endpoints), then keep top-N by confidence.
        cleaned = [r for r in rows if (r.get("field_name") or "").strip()]
        cleaned.sort(key=lambda r: -float(r.get("confidence") or 0))
        return cleaned[:cap]

    slim_steps = []
    for s in model["steps"]:
        s2 = dict(s)
        s2["sent_fields"] = _trim_evidence_list(s.get("sent_fields", []), max_step_rows)
        s2["received_fields"] = _trim_evidence_list(s.get("received_fields", []), max_step_rows)
        s2["mappings"] = _trim_evidence_list(s.get("mappings", []), max_step_rows)
        s2["endpoints"] = (s.get("endpoints") or [])[:max_step_rows]
        slim_steps.append(s2)
    slim["steps"] = slim_steps

    # Top-level arrays — keep only top-by-confidence for the heavy ones.
    def _top(rows: list[dict], cap: int, key=None) -> list[dict]:
        if key is None:
            return rows[:cap]
        return sorted(rows, key=key)[:cap]

    slim["data_io"] = _top(
        model.get("data_io", []), max_top_rows,
        key=lambda r: -float(r.get("confidence") or 0),
    )
    slim["endpoints"] = _top(
        model.get("endpoints", []), max_top_rows,
        key=lambda e: (not bool(e.get("url") or e.get("key")), -len(e.get("evidence") or "")),
    )
    slim["mappings"] = _top(
        model.get("mappings", []), max_top_rows,
        key=lambda m: -float(m.get("confidence") or 0),
    )
    # Raw candidates remain in dashboard_index.json for audit, while the
    # standalone UI only needs the compact quality report and samples.
    slim["mapping_candidates"] = []
    # Keep ALL string-literal field names (they are critical business
    # identifiers and rarely exceed a few thousand), then fill the remainder
    # with DTO-class fields prioritized by class type.
    all_fields = model.get("fields", []) or []
    keep_constants = [f for f in all_fields if (f.get("role") == "string_constant"
                                                or f.get("field_type") in {"constant", "characteristic", "runtimeVariable", "builderName", "mapKey"})]
    other = [f for f in all_fields if f not in keep_constants]
    other.sort(key=lambda f: (
        0 if f.get("class_name") and ("Dto" in f["class_name"] or "Request" in f["class_name"] or "Response" in f["class_name"]) else 1,
        -len(f.get("evidence", ""))
    ))
    remaining = max(0, max_top_rows - len(keep_constants))
    slim["fields"] = keep_constants + other[:remaining]
    slim["artifacts"] = model.get("artifacts", [])[:2000]

    # field_lineage: cap sub-lists per record; drop records with no real signal.
    fl_slim: dict[str, dict] = {}
    for k, rec in model.get("field_lineage", {}).items():
        if not (rec.get("occurrences") or rec.get("steps") or rec.get("endpoints")
                or rec.get("mapped_from") or rec.get("mapped_to")):
            continue
        fl_slim[k] = {
            "name": rec.get("name", ""),
            "occurrences": (rec.get("occurrences") or [])[:max_field_lineage_subrows],
            "mapped_from": (rec.get("mapped_from") or [])[:max_field_lineage_subrows],
            "mapped_to": (rec.get("mapped_to") or [])[:max_field_lineage_subrows],
            "endpoints": (rec.get("endpoints") or [])[:max_field_lineage_subrows],
            "steps": rec.get("steps") or [],
        }
    slim["field_lineage"] = fl_slim

    # Payloads: keep only those actually referenced by any step_payload.
    used_classes = set()
    for sp in (model.get("step_payloads") or {}).values():
        for p in sp.get("request", []) + sp.get("response", []):
            if p.get("class_name"):
                used_classes.add(p["class_name"])
    slim["payloads"] = {k: v for k, v in model.get("payloads", {}).items() if k in used_classes}

    # Carry over BPMN-SVG pairs, but only for categories that actually have
    # steps in the merged model — avoids embedding orphan diagrams for which
    # the user has no entry point.
    step_cats = {s["category"] for s in slim["steps"]}
    slim["bpmn_svgs"] = {
        k: v for k, v in (model.get("bpmn_svgs") or {}).items()
        if k in step_cats and (v.get("svg_content") or v.get("annotations"))
    }

    # Config-derived endpoints + component summary go through verbatim — they
    # are small (a few hundred rows) and we need them in the Sankey + Map views.
    slim["config_endpoints"] = model.get("config_endpoints", [])
    slim["config_components"] = model.get("config_components", [])
    slim["schema_issues"] = model.get("schema_issues", [])
    slim["dashboard_version"] = model.get("dashboard_version", "")
    slim["generated_at"] = model.get("generated_at", "")

    # KPI snapshot for the footer/banner — counts of real vs generated payload
    # samples, component coverage, BPMN-SVG-paired categories.
    real_count = 0
    gen_count = 0
    for sp in (model.get("step_payloads") or {}).values():
        for ex in sp.get("real_examples", []):
            if ex.get("generated"): gen_count += 1
            else: real_count += 1
    # Carry swagger specs through to the HTML. Keep a compact form: per spec
    # only title/version/integration/operation_count; per-step swagger_ops is
    # already attached to step dicts.
    sw_specs = model.get("swagger_specs", []) or []
    slim["swagger_specs"] = [
        {
            "file": s.get("file", ""),
            "title": s.get("title", ""),
            "version": s.get("version", ""),
            "integration": s.get("integration", ""),
            "operation_count": s.get("operation_count", 0),
            "servers": s.get("servers", []),
        } for s in sw_specs
    ]

    slim["kpis"] = {
        "categories": len(slim["categories"]),
        "steps": len(slim["steps"]),
        "milestones": sum(1 for s in slim["steps"] if s.get("is_milestone")),
        "config_endpoints": len(slim["config_endpoints"]),
        "config_components": len(slim["config_components"]),
        "payload_samples_real": real_count,
        "payload_samples_generated": gen_count,
        "field_lineage_entries": len(slim.get("field_lineage", {})),
        "bpmn_svgs_embedded": len(slim["bpmn_svgs"]),
        "string_constants": sum(1 for f in slim.get("fields", []) if f.get("role") == "string_constant"),
        "swagger_specs": len(slim["swagger_specs"]),
        "swagger_operations": sum(s["operation_count"] for s in slim["swagger_specs"]),
    }

    return slim


# ---------------------------------------------------------------------------
# CSV outputs (in addition to JSON) — keep a few key ones in _lineage_output.
# ---------------------------------------------------------------------------

def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore", delimiter=";")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})


def write_csv_companions(model: dict, output: Path) -> None:
    write_csv(output / "process_steps.csv", model["steps"], [
        "id", "category", "name", "sequence", "component", "integration",
        "source_file", "source_type", "confidence", "origin",
    ])
    write_csv(output / "endpoints.csv", model["endpoints"], [
        "repo", "integration", "method", "url", "key", "file", "line", "evidence", "source_type",
    ])
    write_csv(output / "fields.csv", model["fields"], [
        "repo", "class_name", "field_name", "field_type", "alias", "role", "file", "line", "evidence",
    ])
    write_csv(output / "mappings.csv", model["mappings"], [
        "repo", "source_object", "source_field", "target_object", "target_field", "context",
        "confidence", "file", "line", "evidence",
    ])
    write_csv(output / "data_io.csv", model["data_io"], [
        "category", "step_id", "step_name", "direction", "field_name", "field_type",
        "object_name", "repo", "file", "line", "integration", "confidence", "evidence",
    ])
    write_csv(output / "artifacts.csv", model["artifacts"], [
        "repo", "path", "kind", "class_name", "package", "integration",
    ])
    write_csv(output / "components.csv", model["components"], [
        "name", "endpoint_count", "field_count", "integrations",
    ])
    write_csv(output / "integrations.csv", model["integrations"], [
        "name", "endpoint_count", "step_count", "repos",
    ])


# ---------------------------------------------------------------------------
# HTML template — imported as a string from a sibling file.
# Kept inline to preserve the "standalone" constraint.
# ---------------------------------------------------------------------------

from _dashboard_template import HTML_TEMPLATE
from _swagger_loader import (
    load_all as load_all_swaggers,
    set_integration_map as _set_swagger_map,
    write_reload_report as _write_swagger_reload_report,
)
try:
    from _dashboard_enhancements import (
        ENHANCEMENTS_CSS, ENHANCEMENTS_JS, ENHANCEMENTS_CSS_ALT,
        ENHANCEMENTS_CSS_PRO, ENHANCEMENTS_CSS_CTRL,
    )
except Exception as _enh_exc:  # enhancements are optional & must never block output
    log.warning("enhancement layer unavailable (%s); base dashboard only", _enh_exc)
    ENHANCEMENTS_CSS = ""
    ENHANCEMENTS_JS = ""
    ENHANCEMENTS_CSS_ALT = ""
    ENHANCEMENTS_CSS_PRO = ""
    ENHANCEMENTS_CSS_CTRL = ""


def render_html(model: dict, output_file: Path, *, css: str | None = None,
                payload_json: str | None = None) -> str:
    """Render the dashboard HTML with a chosen skin. `css` selects the visual
    theme (defaults to the premium light skin). `payload_json` is the historical
    parameter name; it now carries a deterministic gzip+base64 payload so every
    skin can reuse one expensive serialization/compression pass.  The browser
    decodes it with the native DecompressionStream API.  Returns the encoded
    payload for reuse."""
    skin = ENHANCEMENTS_CSS if css is None else css
    if payload_json is None:
        raw_payload = json.dumps(
            model,
            ensure_ascii=False,
            default=str,
            separators=(",", ":"),
        ).encode("utf-8")
        compressed = gzip.compress(raw_payload, compresslevel=9, mtime=0)
        payload_json = base64.b64encode(compressed).decode("ascii")
    # Inject the additive enhancement layer. Placeholders are present in the
    # template; if absent (older template) fall back to tag-anchored insertion.
    prepared = HTML_TEMPLATE
    design_tokens_path = Path(__file__).with_name("ui") / "design-tokens.css"
    design_tokens = design_tokens_path.read_text(encoding="utf-8")
    if "__DESIGN_TOKENS__" not in prepared:
        raise ValueError("Dashboard template is missing the __DESIGN_TOKENS__ placeholder")
    prepared = prepared.replace("__DESIGN_TOKENS__", design_tokens)
    top_scroll_path = Path(__file__).with_name("ui") / "top-scrollbar-controller.js"
    top_scroll_controller = top_scroll_path.read_text(encoding="utf-8")
    if "__TOP_SCROLL_CONTROLLER__" not in prepared:
        raise ValueError("Dashboard template is missing the __TOP_SCROLL_CONTROLLER__ placeholder")
    prepared = prepared.replace("__TOP_SCROLL_CONTROLLER__", top_scroll_controller)
    if "__ENH_CSS__" in prepared:
        prepared = prepared.replace("__ENH_CSS__", skin)
    else:
        prepared = prepared.replace("</style>", skin + "\n</style>", 1)
    if "__ENH_JS__" in prepared:
        prepared = prepared.replace("__ENH_JS__", ENHANCEMENTS_JS)
    else:
        prepared = prepared.replace("</script>\n</body>", ENHANCEMENTS_JS + "\n</script>\n</body>", 1)
    if "__DATA_JSON__" not in prepared:
        raise ValueError("Dashboard template is missing the __DATA_JSON__ placeholder")
    prefix, suffix = prepared.split("__DATA_JSON__", 1)
    temp = output_file.with_name(output_file.name + ".tmp")
    try:
        with temp.open("w", encoding="utf-8", newline="") as handle:
            handle.write(prefix)
            handle.write(payload_json)
            handle.write(suffix)
        _replace_generated_file(temp, output_file)
    finally:
        if temp.exists():
            temp.unlink()
    return payload_json


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Lineage unified dashboard generator (generic)")
    parser.add_argument("--root", required=False, default=str(Path.cwd()),
                        help="Folder containing the existing _lineage_output / _process_lineage_output / _bpmn_process_output subfolders. "
                             "Default: current directory.")
    parser.add_argument("--output", default="", help="Output folder. Default: <root>/<output_subdir>")
    parser.add_argument("--config", default="",
                        help="Path to a project profile JSON (integrations, categories, repo layout, ...). "
                             "Default: <root>/config/project.json, else the bundled default profile.")
    parser.add_argument("--project-name", default="",
                        help="Override the dashboard title / project name (otherwise from the profile).")
    parser.add_argument("--log-level", default="INFO",
                        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                        help="Logging verbosity (shared _pom_common logger). Default: INFO.")
    parser.add_argument("--open", action="store_true", help="Open dashboard.html in browser after generation")
    args = parser.parse_args()

    import logging as _logging
    _logging.getLogger().setLevel(getattr(_logging, args.log_level.upper(), _logging.INFO))

    root = Path(args.root).expanduser().resolve()
    if not root.exists():
        print(f"ERROR: root folder does not exist: {root}", file=sys.stderr)
        return 2

    # Reload the project profile against the real --root/--config and re-bind the
    # module-level domain globals so all downstream analysis uses this project.
    global CONFIG, KNOWN_ORDER_CATEGORIES, KNOWN_INTEGRATIONS, INTEGRATION_KEYWORDS
    global URL_INTEGRATION_RULES, _POM_TASK_PREFIX_TO_COMPONENT
    global _SUBPROCESS_COMPONENT_HINTS, _NON_PRIMARY_INTEGRATIONS
    CONFIG = _load_app_config(root=root, explicit_path=(args.config or None))
    KNOWN_ORDER_CATEGORIES = CONFIG.order_categories
    KNOWN_INTEGRATIONS = CONFIG.integrations
    INTEGRATION_KEYWORDS = CONFIG.integration_keywords
    URL_INTEGRATION_RULES = CONFIG.url_integration_rules
    _POM_TASK_PREFIX_TO_COMPONENT = CONFIG.task_prefix_to_component
    _SUBPROCESS_COMPONENT_HINTS = CONFIG.subprocess_component_hints
    _NON_PRIMARY_INTEGRATIONS = CONFIG.non_primary_integrations
    _set_swagger_map(CONFIG.swagger_title_to_integration)
    project_name = args.project_name or CONFIG.project_name
    print(f"Project: {project_name}  (repos='{CONFIG.repos_subdir}', "
          f"configs='{CONFIG.configs_subdir}', swaggers='{CONFIG.swaggers_subdir}')")

    out = Path(args.output).expanduser().resolve() if args.output else root / CONFIG.output_subdir
    out.mkdir(parents=True, exist_ok=True)

    repos_dir = CONFIG.repos_subdir
    out_sub = CONFIG.output_subdir
    # Try multiple plausible source folders. Scanning code is expected to have
    # produced one or more of these already. Configured layout first, with the
    # legacy "pom-repos" name kept as a fallback.
    candidates = [
        # Repository-local scanner outputs are authoritative.  The dashboard
        # output folder can contain a previous copied lineage index and must
        # never shadow freshly scanned code.
        ("mini", root / repos_dir / out_sub),
        ("mini", root / "pom-repos" / "_lineage_output"),
        ("framework", root / repos_dir / "_process_lineage_output"),
        ("framework", root / "pom-repos" / "_process_lineage_output"),
        ("mapper", root / repos_dir / "_bpmn_process_output"),
        ("mapper", root / "pom-repos" / "_bpmn_process_output"),
        ("mini", root / out_sub),
        ("framework", root / "_process_lineage_output"),
        ("mapper", root / "_bpmn_process_output"),
    ]
    mini = framework = mapper = None
    print(f"Looking for upstream scanner outputs under {root} ...")
    for kind, folder in candidates:
        if not folder.exists():
            continue
        print(f"  found {kind} folder: {folder}")
        if kind == "mini" and mini is None:
            mini = load_miniapp(folder)
        elif kind == "framework" and framework is None:
            framework = load_framework(folder)
        elif kind == "mapper" and mapper is None:
            mapper = load_mapper(folder)

    if not any((mini, framework, mapper)):
        print("ERROR: no scanner output found. Run pom_lineage_miniapp.py, "
              "pom_process_lineage_framework.py or pom_bpmn_process_mapper.py first.",
              file=sys.stderr)
        return 3

    print("Merging sources ...")
    model = merge_sources(mini, framework, mapper)
    # The upstream scanner indexes may have been copied from another workspace.
    # The freshly generated dashboard must always identify the actual analyzed
    # repository root selected by --root, never a stale absolute path embedded
    # in an older intermediate JSON file.
    model["root"] = str((root / repos_dir).resolve())
    mapping_quality = model.get("mapping_quality_report") or {}
    print(f"  steps: {len(model['steps'])}, endpoints: {len(model['endpoints'])}, "
          f"fields: {len(model['fields'])}, mappings: {len(model['mappings'])} verified "
          f"/ {mapping_quality.get('raw_candidates', len(model['mappings']))} raw candidates")

    # Schema contract: assert the expected column shape from each scanner. If a
    # column is missing the dashboard surfaces a yellow banner so the user
    # knows the data may be partial.
    schema_issues: list[dict] = []
    if mini is not None:
        miss = _assert_columns(mini.get("fields") or [], {"field", "class_name", "file", "line"}, "miniapp.fields")
        if miss: schema_issues.append({"source": "miniapp.fields", "missing": miss})
        miss = _assert_columns(mini.get("endpoints") or [], {"url", "config_key", "file"}, "miniapp.endpoints")
        if miss: schema_issues.append({"source": "miniapp.endpoints", "missing": miss})
    if framework is not None:
        miss = _assert_columns(framework.get("steps") or [], {"id", "order_category", "step_name"}, "framework.steps")
        if miss: schema_issues.append({"source": "framework.steps", "missing": miss})
        miss = _assert_columns(framework.get("step_data_io") or [], {"step_id", "direction", "field_name"}, "framework.step_data_io")
        if miss: schema_issues.append({"source": "framework.step_data_io", "missing": miss})
    if mapper is not None:
        miss = _assert_columns(mapper.get("endpoints") or [], {"repo", "integration", "url"}, "mapper.endpoints")
        if miss: schema_issues.append({"source": "mapper.endpoints", "missing": miss})
    model["schema_issues"] = schema_issues
    if schema_issues:
        print(f"  schema contract issues: {len(schema_issues)}")
    else:
        print("  schema contract OK")

    print("Enriching: payload reconstruction + step linking + field lineage + real payload samples + config endpoints ...")
    enrich(model, out_dir=out, root_dir=root)
    real_count = sum(1 for sp in model["step_payloads"].values() if sp.get("real_examples"))
    print(f"  steps with real payload samples: {real_count} / {len(model['steps'])}")

    print("Pairing BPMN files with rendered SVGs for embedded diagram view ...")
    bpmn_roots = [root, root / repos_dir]
    if repos_dir != "pom-repos":
        bpmn_roots.append(root / "pom-repos")  # legacy fallback
    model["bpmn_svgs"] = discover_bpmn_svg_pairs(bpmn_roots)
    paired = sum(1 for v in model["bpmn_svgs"].values() if v.get("svg_content"))
    annotated = sum(len(v.get("annotations") or {}) for v in model["bpmn_svgs"].values())
    print(f"  categories with embedded SVG: {paired} / {len(model['bpmn_svgs'])}; "
          f"annotation links: {annotated}")
    print(f"  payloads: {len(model['payloads'])}, step_payloads: {len(model['step_payloads'])}, "
          f"field_lineage entries: {len(model['field_lineage'])}")

    # Stamp generation timestamp so the dashboard footer can show freshness.
    from datetime import datetime, timezone
    model["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    model["dashboard_version"] = _DASHBOARD_VERSION

    # One governed help contract feeds both the master dashboard and the
    # portable export.  Version mismatch is fail-fast so a UI/data change can
    # never silently ship with stale operating instructions.
    model["help_content"] = load_product_help(expected_version=_DASHBOARD_VERSION)

    # Systems Catalog (🧭 Rendszerek modal): per-system descriptions aggregated
    # from swagger specs + config endpoints + steps + curated profile entries.
    print("Building systems catalog ...")
    build_systems_catalog(model)

    # User-provided ProductOrder examples are re-read on every generation.
    # Only aggregate, value-free observations enter the generated model; they
    # remain lower-priority evidence than explicit OpenAPI/Java declarations.
    print("Profiling local ProductOrder examples (aggregate evidence only) ...")
    model["order_example_profiles"], model["order_example_summary"] = load_order_example_profiles(root / "orders")
    order_summary = model["order_example_summary"]
    print(f"  order examples: documents={order_summary['documents']} "
          f"profiles={order_summary['profiles']} observations={order_summary['field_observations']} "
          f"raw_values_embedded={order_summary['raw_values_embedded']}")

    # Dual-format export contract: derive every selectable row and drill-down facet
    # from this freshly generated model.  The heavy records remain in a sibling
    # JSON consumed by the local XLSX service; only the small UI contract is
    # embedded into the standalone HTML.
    print("Building current-snapshot dual-format export index ...")
    field_export_index = build_field_export_index(model)
    model["field_export"] = ui_contract(field_export_index)
    # Candidate-level diagnostics are intentionally a sibling artifact.  They
    # are not part of the business export payload and must not multiply the
    # memory/file size of every Excel/HTML export consumer.
    source_candidate_audit = field_export_index.pop("source_candidate_audit", [])
    field_export_index["source_candidate_audit_file"] = "qa/field_source_candidate_audit.json"
    field_export_index["source_candidate_audit_summary"] = {
        "records": len(source_candidate_audit),
        "published_support": sum(1 for item in source_candidate_audit if item.get("decision") == "PUBLISHED_SUPPORT"),
        "accepted_chain_support": sum(1 for item in source_candidate_audit if item.get("decision") == "ACCEPTED_CHAIN_SUPPORT"),
        "rejected": sum(1 for item in source_candidate_audit if item.get("decision") == "REJECTED"),
        "blocked_conflicting_scope": sum(1 for item in source_candidate_audit if item.get("decision") == "BLOCKED_CONFLICTING_SCOPE"),
        "raw_values_embedded": 0,
    }
    print(f"  field export: details={len(field_export_index['records'])} "
          f"system_rows={len(field_export_index['system_records'])} "
          f"columns={len(field_export_index['columns'])}")

    # Stamp generic project metadata so the (project-agnostic) front-end can brand
    # itself and resolve file paths without any hard-coded project name.
    project_meta = CONFIG.as_template_meta()
    if args.project_name:
        project_meta["name"] = args.project_name
    model["project"] = project_meta

    print("Writing outputs ...")
    _write_json_stream(out / "dashboard_index.json", model, indent=2)
    _write_json_stream(out / "payloads.json", model["payloads"], indent=2)
    _write_json_stream(out / "field_lineage.json", model["field_lineage"], indent=2)
    _write_json_stream(out / "field_export_index.json", field_export_index)
    candidate_audit_path = out / "qa" / "field_source_candidate_audit.json"
    candidate_audit_path.parent.mkdir(parents=True, exist_ok=True)
    _write_json_stream(candidate_audit_path, {
        "schema_version": "bpmn-lineage-field-source-candidate-audit/1.0",
        "generated_at": model["generated_at"],
        "scope": "CURRENT_STATIC_MULTI_SOURCE_SNAPSHOT_NOT_RUNTIME_CERTAINTY",
        "raw_values_embedded": 0,
        "records": source_candidate_audit,
    }, indent=2)
    write_csv_companions(model, out)

    html_file = out / "dashboard.html"
    alt_file = out / "dashboard_alt.html"
    pro_file = out / "dashboard_pro.html"
    ctrl_file = out / "dashboard_control.html"
    os_file = out / "dashboard_os.html"
    slim = cap_for_html(model)
    print(f"  HTML-embed slim: steps={len(slim['steps'])} data_io={len(slim['data_io'])} "
          f"endpoints={len(slim['endpoints'])} fields={len(slim['fields'])} "
          f"mappings={len(slim['mappings'])} field_lineage={len(slim['field_lineage'])} "
          f"payloads={len(slim['payloads'])}")
    # Four parallel skins over the SAME data/logic: (1) premium light dashboard,
    # (2) a dark "neon command center", (3) a calm "SaaS analytics studio",
    # (4) a "graphite + amber control plane" (shared design DNA with the sibling
    # product). Share one (expensive) payload serialization across all of them.
    payload = render_html(slim, html_file, css=ENHANCEMENTS_CSS)
    if ENHANCEMENTS_CSS_ALT:
        render_html(slim, alt_file, css=ENHANCEMENTS_CSS_ALT, payload_json=payload)
    if ENHANCEMENTS_CSS_PRO:
        render_html(slim, pro_file, css=ENHANCEMENTS_CSS_PRO, payload_json=payload)
    if ENHANCEMENTS_CSS_CTRL:
        render_html(slim, ctrl_file, css=ENHANCEMENTS_CSS_CTRL, payload_json=payload)
    # The Lineage OS carrier is a separate, additive UI variant built from the
    # completed Classic/pro carrier.  It intentionally reuses the exact same
    # compressed payload and DOM/event contract; no second truth resolver or
    # data copy is introduced.
    if pro_file.exists():
        from os_ui_variant import build_os_ui_variant
        os_ui_result = build_os_ui_variant(
            pro_file,
            os_file,
            theme_file=Path(__file__).with_name("ui") / "os-ui-theme.css",
            runtime_file=Path(__file__).with_name("ui") / "os-ui-runtime.js",
        )
        print(f"  dashboard(OS):       {os_file}  payload={str(os_ui_result['payload_sha256'])[:16]}")
    print(f"  dashboard:           {html_file}")
    print(f"  dashboard(alt):      {alt_file}")
    print(f"  dashboard(pro):      {pro_file}")
    print(f"  dashboard(control):  {ctrl_file}")
    print(f"  index:      {out / 'dashboard_index.json'}")
    print(f"  payloads:   {out / 'payloads.json'}")
    print(f"  lineage:    {out / 'field_lineage.json'}")
    print(f"  export data: {out / 'field_export_index.json'}")
    print(f"  source candidate audit: {candidate_audit_path}")

    if args.open:
        webbrowser.open(html_file.as_uri())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
