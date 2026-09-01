"""Build a current-snapshot index shared by the Excel and portable HTML exporters.

The module does not author a workbook.  It converts the freshly generated
dashboard model into a compact, filterable contract consumed by the local
artifact-tool XLSX service.  No business row is hard-coded: every record comes
from the current BPMN/code/config/OpenAPI-derived model.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
from pathlib import Path
import re
from typing import Any, Iterable

from codegen_contract_truth import scan_codegen_contract_truth


EXPORT_SCHEMA_VERSION = "3.0"
TRUTH_SCOPE = "CURRENT_STATIC_MULTI_SOURCE_SNAPSHOT_NOT_RUNTIME_CERTAINTY"


def norm(value: Any) -> str:
    return "".join(ch.lower() for ch in str(value or "") if ch.isalnum())


def _uniq(values: Iterable[Any]) -> list[str]:
    return sorted({str(value).strip() for value in values if str(value or "").strip()}, key=str.casefold)


def _join(values: Iterable[Any], separator: str = " | ") -> str:
    return separator.join(_uniq(values))


def _split_joined(values: Any) -> list[str]:
    """Expand the export's canonical multi-value separator safely."""
    return _uniq(part for part in str(values or "").split(" | "))


def _endpoint_signature(value: Any) -> str:
    """Return a comparison-only HTTP path signature.

    Parameter names are intentionally normalized (``{id}`` and
    ``{productOrderId}`` identify the same path shape), while path segments and
    HTTP methods still have to match.  This is only used for binding exact code
    truth to one OpenAPI operation; it is never shown as evidence itself.
    """
    raw = str(value or "").strip().split("?", 1)[0]
    raw = re.sub(r"^https?://[^/]+", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\{[^}/]+\}", "{}", raw)
    return re.sub(r"/+", "/", raw).rstrip("/").casefold()


def _truth_paths(value: Any) -> list[str]:
    return [
        part.strip()
        for part in re.split(r"\s+(?:AND|OR)\s+|\s*\|\s*", str(value or ""), flags=re.IGNORECASE)
        if part.strip()
    ]


def _truth_operations(truth: dict) -> list[tuple[str, str]]:
    """Expand a code-truth record into explicit HTTP method/path pairs.

    Some scanner records describe a compound client method as ``POST + PATCH``
    and repeat the verbs inside the path text.  Treating that as one synthetic
    HTTP method loses the otherwise exact OpenAPI binding.  This parser keeps
    only standard HTTP verbs and emits one independently provable operation per
    path; SOAP/free-text descriptions remain unbound by design.
    """
    raw_method = str(truth.get("verb") or truth.get("method") or "").upper()
    methods = re.findall(r"\b(?:GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\b", raw_method)
    paths = _truth_paths(truth.get("path"))
    result: list[tuple[str, str]] = []
    for index, raw_path in enumerate(paths):
        explicit = re.match(
            r"^\s*(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+(.+?)\s*$",
            raw_path,
            flags=re.IGNORECASE,
        )
        if explicit:
            method, path = explicit.group(1).upper(), explicit.group(2)
        elif len(methods) == 1:
            method, path = methods[0], raw_path
        elif len(methods) == len(paths):
            method, path = methods[index], raw_path
        else:
            continue
        if _endpoint_signature(path):
            result.append((method, path))
    return result


def _compact_schema_field(field: dict) -> dict:
    """Keep only evidence-bearing, non-value OpenAPI field metadata."""
    keys = (
        "path", "name", "type", "format", "required", "nullable",
        "min_length", "max_length", "minimum", "maximum", "min_items",
        "max_items", "pattern", "enum", "description", "status",
        "type_candidates", "format_candidates", "pattern_candidates",
        "min_length_candidates", "max_length_candidates", "minimum_candidates",
        "maximum_candidates", "min_items_candidates", "max_items_candidates",
        "required_candidates", "nullable_candidates", "enum_domain_candidates",
    )
    return {key: field.get(key) for key in keys if field.get(key) not in (None, "", [], {})}


def _scan_client_operation_calls(model: dict, operation_ids: set[str]) -> dict[str, list[dict]]:
    """Find exact generated-client operation calls in current production Java.

    A Swagger operation becomes a downstream response source only when current
    production code contains a dotted method invocation with the exact
    ``operationId`` (for example ``serviceOrderApi.createServiceOrder(...)``).
    Declarations, tests and plain text mentions are deliberately ignored.
    """
    valid_ids = sorted({
        value for value in operation_ids
        if re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_$]*", str(value or ""))
    }, key=lambda value: (-len(value), value.casefold()))
    root = Path(str(model.get("root") or ""))
    if not valid_ids or not root.is_dir():
        return {}
    pattern = re.compile(r"\.\s*(" + "|".join(re.escape(value) for value in valid_ids) + r")\s*\(")
    calls: dict[str, list[dict]] = defaultdict(list)
    for path in root.rglob("*.java"):
        relative = path.relative_to(root).as_posix()
        if re.search(r"(?:^|/)src/test/|(?:^|/)test/", relative, re.I):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for match in pattern.finditer(text):
            operation_id = match.group(1)
            calls[operation_id].append({
                "file": relative,
                "line": text.count("\n", 0, match.start()) + 1,
                "repo": relative.split("/", 1)[0],
            })
    return {
        operation_id: sorted(rows, key=lambda row: (row["file"].casefold(), row["line"]))
        for operation_id, rows in calls.items()
    }


def _build_operation_catalog(model: dict) -> list[dict]:
    """Build a deterministic operation-granular payload truth catalog.

    One catalog row is always one HTTP method + one OpenAPI path.  Unlike the
    legacy exporter this function never groups pipe-joined DTO, method or path
    labels into a synthetic payload.  Explicit example values are deliberately
    omitted: the portable exporter later creates a clearly-labelled structural
    schema template from the field definitions, so secrets and personal sample
    values cannot leak into an artefact.
    """
    operation_ids = {
        str(operation.get("operationId") or "")
        for spec in model.get("swagger_specs") or []
        for operation in spec.get("operations") or []
        if str(operation.get("operationId") or "")
    }
    client_calls = _scan_client_operation_calls(model, operation_ids)
    system_resolver = _SystemResolver(model.get("systems_catalog") or [])
    operation_steps: dict[tuple[str, str], list[dict]] = defaultdict(list)
    truth_refs: list[dict] = []
    for step in model.get("steps") or []:
        truth = step.get("code_truth") or {}
        for method, truth_path in _truth_operations(truth):
            signature = _endpoint_signature(truth_path)
            ref = {
                "id": str(step.get("id") or ""),
                "category": str(step.get("category") or ""),
                "name": str(step.get("name") or ""),
                "milestone": str(step.get("milestone_alias") or step.get("name") or ""),
                "sequence": int(step.get("sequence") or 0),
                "integration": str(step.get("integration") or truth.get("integration") or ""),
                "component": str(step.get("component") or truth.get("component") or ""),
                "request_dto": str(truth.get("request_dto") or ""),
                "response_dto": str(truth.get("response_dto") or ""),
                "evidence": "CODE_TRUTH_EXACT_METHOD_PATH",
                "binding_confidence": 1.0,
                "_method": method,
                "_signature": signature,
            }
            operation_steps[(method, signature)].append(ref)
            truth_refs.append(ref)

    catalog: list[dict] = []
    seen: set[tuple[str, str, str]] = set()
    for spec in model.get("swagger_specs") or []:
        spec_file = str(spec.get("file") or "")
        integration = str(spec.get("integration") or "")
        for operation in spec.get("operations") or []:
            method = str(operation.get("method") or "").upper()
            op_path = str(operation.get("path") or "").strip()
            signature = _endpoint_signature(op_path)
            if not method or not signature:
                continue
            dedup_key = (integration.casefold(), method, signature)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            digest = hashlib.sha256(
                "\x1f".join((integration, spec_file, method, signature)).encode("utf-8")
            ).hexdigest()[:20]
            response_groups: dict[str, list[dict]] = defaultdict(list)
            for field in operation.get("response_fields") or []:
                response_groups[str(field.get("status") or "default")].append(_compact_schema_field(field))
            response_meta = operation.get("responses") or {}
            response_statuses = sorted(
                set(response_groups) | {str(status) for status in response_meta},
                key=str.casefold,
            )
            step_refs = list(operation_steps.get((method, signature), []))
            if not step_refs:
                suffix_candidates = [
                    ref for ref in truth_refs
                    if ref["_method"] == method
                    and norm(ref.get("integration")) == norm(integration)
                    and (ref["_signature"].endswith(signature) or signature.endswith(ref["_signature"]))
                ]
                if len({ref["_signature"] for ref in suffix_candidates}) == 1:
                    step_refs = [
                        {**ref, "evidence": "CODE_TRUTH_UNIQUE_INTEGRATION_PATH_SUFFIX", "binding_confidence": 0.85}
                        for ref in suffix_candidates
                    ]
            operation_id = str(operation.get("operationId") or "")
            if not step_refs and operation_id and client_calls.get(operation_id):
                canonical_integration = system_resolver.resolve(integration)
                matching_calls = []
                for call in client_calls[operation_id]:
                    if system_resolver.component_belongs_to(canonical_integration, call["repo"]):
                        matching_calls.append(call)
                matching_steps = [
                    step for step in model.get("steps") or []
                    if norm(system_resolver.resolve(
                        step.get("integration") or "", step.get("component") or "", step.get("name") or ""
                    )) == norm(canonical_integration)
                ]
                if matching_calls and matching_steps:
                    for step in matching_steps:
                        truth = step.get("code_truth") or {}
                        call = matching_calls[0]
                        step_refs.append({
                            "id": str(step.get("id") or ""),
                            "category": str(step.get("category") or ""),
                            "name": str(step.get("name") or ""),
                            "milestone": str(step.get("milestone_alias") or step.get("name") or ""),
                            "sequence": int(step.get("sequence") or 0),
                            "integration": canonical_integration,
                            "component": str(step.get("component") or call.get("repo") or ""),
                            "request_dto": str(truth.get("request_dto") or ""),
                            "response_dto": str(truth.get("response_dto") or ""),
                            "evidence": "CODE_CLIENT_OPERATION_ID_CALL",
                            "evidence_path": f"{call['file']}:{call['line']}",
                            "binding_confidence": 0.95,
                        })
            public_step_refs = [
                {key: value for key, value in ref.items() if not key.startswith("_")}
                for ref in step_refs
            ]
            catalog.append({
                "id": f"op-{digest}",
                "integration": integration,
                "spec_file": spec_file,
                "spec_title": str(spec.get("title") or spec_file),
                "spec_version": str(spec.get("version") or ""),
                "method": method,
                "path": op_path,
                "operation_id": operation_id,
                "summary": str(operation.get("summary") or ""),
                "description": str(operation.get("description") or ""),
                "tags": [str(tag) for tag in operation.get("tags") or []],
                "request": {
                    "content_type": str(operation.get("request_content_type") or ""),
                    "required_properties": [str(name) for name in operation.get("request_required") or []],
                    "fields": [_compact_schema_field(field) for field in operation.get("request_fields") or []],
                    "template_kind": "STRUCTURAL_OPENAPI_TEMPLATE",
                },
                "responses": [
                    {
                        "status": status,
                        "description": str((response_meta.get(status) or {}).get("description") or ""),
                        "fields": response_groups.get(status, []),
                        "template_kind": "STRUCTURAL_OPENAPI_TEMPLATE",
                    }
                    for status in response_statuses
                ],
                "step_refs": sorted(
                    public_step_refs,
                    key=lambda row: (row["category"].casefold(), row["sequence"], row["name"].casefold()),
                ),
                "evidence": {
                    "authority": "CURRENT_RELEVANT_OPENAPI",
                    "source": spec_file,
                    "operation": f"{method} {op_path}",
                    "value_policy": "NO_RAW_EXAMPLE_VALUES",
                },
            })
    return sorted(catalog, key=lambda row: (row["integration"].casefold(), row["path"].casefold(), row["method"]))


def _successful_response_fields(operation: dict) -> list[tuple[str, dict]]:
    """Return terminal value declarations from current 2xx response schemas.

    Container nodes remain available in the payload explorer, while the field
    lineage index receives only terminal value paths.  This avoids reporting
    an object and every child as redundant business fields.
    """
    fields: dict[str, tuple[str, dict]] = {}
    for response in operation.get("responses") or []:
        status = str(response.get("status") or "")
        if not re.fullmatch(r"2\d\d", status):
            continue
        for field in response.get("fields") or []:
            path = str(field.get("path") or field.get("name") or "").strip()
            key = _path_key(path)
            if key and key not in fields:
                fields[key] = (status, field)
    keys = set(fields)
    terminal_keys = [
        key for key in fields
        if not any(
            candidate != key and (candidate.startswith(key + ".") or candidate.startswith(key + "[]"))
            for candidate in keys
        )
    ]
    return [fields[key] for key in sorted(terminal_keys, key=str.casefold)]


def _is_external_response_provider(system: str) -> bool:
    """Exclude APIs implemented by this POM product from external origins."""
    value = str(system or "").strip().casefold()
    return bool(value) and not value.startswith("pom ") and value != "pom internal service"


def _response_usage_index(model: dict, resolver: _SystemResolver) -> dict[str, set[tuple[str, str]]]:
    """Index object+getter evidence by current external adapter system.

    The OpenAPI payload explorer keeps the full schema.  Field lineage is more
    restrictive: a response path becomes a received business field only when
    production Java in that system's adapter reads the matching object member.
    """
    result: dict[str, set[tuple[str, str]]] = defaultdict(set)
    systems = [name for name, *_rest in resolver.entries if _is_external_response_provider(name)]
    for row in model.get("data_io") or []:
        if str(row.get("direction") or "") != "transforms/maps":
            continue
        source_field, _target_field = _mapping_parts(row.get("field_name"))
        source_object, _target_object = _mapping_parts(row.get("object_name"))
        leaf = norm(_leaf_name(source_field))
        object_key = norm(source_object)
        if not leaf or not object_key:
            continue
        repo = str(row.get("repo") or str(row.get("file") or "").replace("\\", "/").split("/", 1)[0])
        for system in systems:
            if resolver.component_belongs_to(system, repo):
                result[system].add((object_key, leaf))

    root = Path(str(model.get("root") or ""))
    getter_pattern = re.compile(
        r"\b([A-Za-z_$][A-Za-z0-9_$]*)\s*\.\s*(?:get|is)([A-Z][A-Za-z0-9_$]*)\s*\("
    )
    if root.is_dir():
        for path in root.rglob("*.java"):
            relative = path.relative_to(root).as_posix()
            if re.search(r"(?:^|/)src/test/|(?:^|/)test/", relative, re.I):
                continue
            repo = relative.split("/", 1)[0]
            owners = [system for system in systems if resolver.component_belongs_to(system, repo)]
            if not owners:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for match in getter_pattern.finditer(text):
                pair = (norm(match.group(1)), norm(match.group(2)))
                if pair[0] and pair[1]:
                    for system in owners:
                        result[system].add(pair)
    return result


def _response_field_is_used(operation: dict, field: dict, usage: set[tuple[str, str]]) -> bool:
    """Match one response path to exact object-member reads in current code."""
    path = str(field.get("path") or field.get("name") or "")
    raw_segments = [segment.replace("[]", "") for segment in path.split(".") if segment]
    segments = [norm(segment) for segment in raw_segments if norm(segment)]
    if not segments:
        return False
    leaf = segments[-1]
    object_candidates = set(segments[:-1])
    for ref in operation.get("step_refs") or []:
        response_dto = norm(ref.get("response_dto") or "")
        if response_dto:
            object_candidates.add(response_dto)
    operation_root = re.sub(
        r"^(?:create|retrieve|list|patch|update|delete|promote|check|record|return|cancel|register|unregister|document)",
        "", norm(operation.get("operation_id") or ""), flags=re.I,
    )
    if operation_root:
        object_candidates.add(operation_root)
    if not object_candidates:
        return False

    def same_object(observed: str, candidate: str) -> bool:
        if observed == candidate:
            return True
        # Variable qualifiers such as ``ctnResource`` and DTO suffixes such as
        # ``ServiceOrderExt`` remain acceptable only when the semantic object
        # token is at least four characters and is a complete suffix/prefix.
        return min(len(observed), len(candidate)) >= 4 and (
            observed.endswith(candidate) or candidate.endswith(observed)
        )

    return any(
        observed_leaf == leaf and any(same_object(observed_object, candidate) for candidate in object_candidates)
        for observed_object, observed_leaf in usage
    )


_NON_PAYLOAD_MAPPING_TARGETS = frozenset({
    "containskey", "create", "failedtoparsejsonpatch", "findbykey",
    "isempty", "ofnullable", "requirenonnull", "resolve",
})


def _mapping_parts(value: Any) -> tuple[str, str]:
    text = str(value or "").strip()
    if "->" not in text:
        return text, ""
    source, target = text.split("->", 1)
    source, target = source.strip(), target.strip()
    # A JavaBean setter names an operation; its suffix is the actual target
    # member.  This exact transformation aligns code mappings with DTO and
    # OpenAPI paths without fuzzy matching.
    setter = re.fullmatch(r"set([A-Z][A-Za-z0-9_]*)", target)
    if setter and not setter.group(1).casefold().startswith("mdc"):
        member = setter.group(1)
        target = member[0].lower() + member[1:]
    return source, target


def _lineage_exclusion_reason(row: dict) -> str:
    """Exclude evidence that cannot represent a production payload field."""
    file_name = str(row.get("file") or "").replace("\\", "/")
    object_name = str(row.get("object_name") or "")
    field_name = str(row.get("field_name") or "")
    field_type = str(row.get("field_type") or "")
    evidence = str(row.get("evidence") or "").strip()
    if re.search(r"(?:^|/)src/test/|(?:^|/)test/|(?:Test|Tests|IT)\.java$", file_name, re.I):
        return "TEST_SOURCE_NOT_PRODUCTION_LINEAGE"
    if re.search(r"(?:Test|Tests|IT)$", object_name) and file_name.lower().endswith(".java"):
        return "TEST_CLASS_NOT_PRODUCTION_LINEAGE"
    if field_name and re.fullmatch(r"[A-Z][A-Z0-9_]*", field_name) and re.search(r"\bstatic\b.*\bfinal\b|\bfinal\b.*\bstatic\b", field_type, re.I):
        return "STATIC_CONSTANT_NOT_PAYLOAD_FIELD"
    # A member declaration proves type/constraints and is consumed separately
    # by ``_FieldProfileResolver``.  It does not prove that the field entered,
    # left or moved through every BPMN step to which the scanner attached the
    # containing class.
    if evidence.startswith("Field definition in "):
        return "JAVA_DECLARATION_NOT_MOVEMENT_EVIDENCE"
    if (
        not evidence and not str(row.get("file") or "").strip()
        and not str(row.get("repo") or "").strip()
        and not str(row.get("object_name") or "").strip()
        and float(row.get("confidence") or 0) <= 0.5
    ):
        return "UNEVIDENCED_SYNTHETIC_FIELD_ASSOCIATION"
    if str(row.get("direction") or "") == "transforms/maps" and "->" in field_name:
        raw_target = field_name.split("->", 1)[1].strip()
        target_key = norm(raw_target)
        if target_key in _NON_PAYLOAD_MAPPING_TARGETS:
            return "UTILITY_METHOD_NOT_PAYLOAD_FIELD"
        if target_key.startswith("mdc") or target_key.startswith("setmdc"):
            return "DIAGNOSTIC_CONTEXT_NOT_PAYLOAD_FIELD"
    return ""


def _field_semantic_class(direction: str) -> str:
    if direction == "receives_field":
        return "RECEIVED_PAYLOAD_FIELD"
    if direction in {"sends_field", "sends_to_endpoint"}:
        return "SENT_PAYLOAD_FIELD"
    if direction == "transforms/maps":
        return "MAPPING_FIELD"
    if direction == "touches_field":
        return "CODE_FIELD_REFERENCE"
    return "FIELD_EVIDENCE"


def _system_tokens(value: Any) -> tuple[str, ...]:
    return tuple(sorted(re.findall(r"[a-z0-9]+", str(value or "").lower())))


def _context_tokens(value: Any) -> set[str]:
    text = str(value or "")
    text = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", text)
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return set(re.findall(r"[a-z0-9]+", text.lower()))


class _SystemResolver:
    """Resolve raw integration labels through the current generated catalog.

    The exporter deliberately has no static system alias table.  Exact canonical
    token matches and unambiguous subset matches are derived from
    ``model.systems_catalog`` on every generation.
    """

    def __init__(self, catalog: Iterable[dict]):
        self.entries: list[tuple[str, tuple[str, ...], set[str], set[str], set[str]]] = []
        self.exact: dict[tuple[str, ...], str] = {}
        self.anchors: dict[str, set[str]] = {}
        self.component_owners: dict[str, set[str]] = defaultdict(set)
        generic = {
            "api", "application", "customer", "internal", "management", "order",
            "product", "service", "source", "system", "inventory", "overlay",
        }
        for entry in catalog or []:
            name = str(entry.get("name") or "").strip()
            tokens = _system_tokens(entry.get("key") or name)
            if not name or not tokens:
                continue
            token_set = set(tokens)
            components = {norm(component) for component in entry.get("components") or [] if norm(component)}
            context_parts = [
                entry.get("key"), name, entry.get("description"), entry.get("data_stored"), entry.get("notes"),
                *(entry.get("main_resources") or []), *(entry.get("components") or []),
            ]
            for config_url in entry.get("config_urls") or []:
                context_parts.extend((config_url.get("key"), config_url.get("url"), config_url.get("component")))
            for spec in entry.get("specs") or []:
                context_parts.extend((spec.get("title"), spec.get("file")))
            for group in entry.get("steps_by_category") or []:
                context_parts.append(group.get("category"))
                context_parts.extend(group.get("steps") or [])
            evidence_tokens = _context_tokens(" ".join(str(value or "") for value in context_parts))
            self.entries.append((name, tokens, token_set, components, evidence_tokens))
            self.exact[tokens] = name
            anchors = {token for token in evidence_tokens if len(token) >= 3 and token not in generic}
            self.anchors[name] = anchors
            for component in components:
                self.component_owners[component].add(name)

    def resolve(self, value: Any, component: Any = "", context: Any = "") -> str:
        raw = str(value or "").strip()
        tokens = _system_tokens(raw)
        if not tokens:
            return ""
        if tokens in self.exact:
            return self.exact[tokens]
        raw_set = set(tokens)
        candidates = [entry for entry in self.entries if raw_set < entry[2]]
        if len(candidates) == 1:
            return candidates[0][0]
        component_key = norm(component)
        component_matches = [entry for entry in candidates if component_key and component_key in entry[3]]
        if len(component_matches) == 1:
            return component_matches[0][0]
        if component_matches:
            candidates = component_matches
        context_tokens = _context_tokens(context)
        if candidates and context_tokens:
            contextual = [
                (
                    100 * len((entry[2] - raw_set) & context_tokens)
                    + len((entry[4] - raw_set) & context_tokens),
                    entry,
                )
                for entry in candidates
            ]
            best_score = max(score for score, _entry in contextual)
            best = [entry for score, entry in contextual if score == best_score and score > 0]
            if len(best) == 1:
                return best[0][0]
        # A merely shorter catalog label is not evidence.  When component and
        # current code/config context cannot select exactly one candidate, keep
        # the identity unresolved instead of manufacturing precision.
        return f"UNRESOLVED_SYSTEM::{raw}"

    def is_canonical(self, value: Any) -> bool:
        return _system_tokens(value) in self.exact

    def component_match(self, component: Any) -> str:
        """Return the unique current-catalog owner of a repository/component."""
        raw = str(component or "")
        keys = [norm(raw)]
        if raw.casefold().endswith("-source"):
            keys.append(norm(raw[:-7]))
        for key in keys:
            owners = self.component_owners.get(key, set())
            if len(owners) == 1:
                return next(iter(owners))
        return ""

    def component_belongs_to(self, system: Any, component: Any) -> bool:
        """Check a component against one already selected catalog system.

        This is intentionally different from ``component_match``: a POM
        internal catalog row can list every adapter, so global ownership may be
        non-unique.  Once an OpenAPI integration selected a system, membership
        in that system's own component set is exact evidence.
        """
        raw = str(component or "")
        keys = {norm(raw)}
        if raw.casefold().endswith("-source"):
            keys.add(norm(raw[:-7]))
        return any(
            norm(name) == norm(system) and bool(keys & components)
            for name, _tokens, _token_set, components, _evidence_tokens in self.entries
        )

    def mapping_target_component_match(
        self, component: Any, integration: Any = "", context: Any = "",
    ) -> str:
        """Resolve an outbound adapter's mapping target without guessing.

        ``POM internal service`` intentionally lists most adapters as components,
        so it is not a business target when an ``st-*`` adapter has another exact
        catalog owner.  A unique non-internal owner is accepted; multiple owners
        require the mapping row's current integration/context to select one.
        Non-adapter repositories fail closed because a local DTO mapping does not
        by itself prove an external destination.
        """
        raw = str(component or "")
        if not raw.casefold().startswith("st-"):
            return ""
        keys = {norm(raw)}
        if raw.casefold().endswith("-source"):
            keys.add(norm(raw[:-7]))
        owners: set[str] = set()
        for key in keys:
            owners.update(self.component_owners.get(key, set()))
        external = {owner for owner in owners if norm(owner) != norm("POM internal service")}
        if len(external) == 1:
            return next(iter(external))
        resolved = self.resolve(integration, component, context)
        return resolved if resolved in external else ""

    def evidence_match(self, context: Any) -> str:
        """Resolve a system from strong file/object evidence, independent of step.

        A unique non-generic anchor (for example ``epc`` in a Java package or
        ``cart2order`` in an OpenAPI marker) outranks a broad BPMN step label.
        """
        tokens = _context_tokens(context)
        if not tokens:
            return ""
        scored = []
        for name, anchors in self.anchors.items():
            hits = anchors & tokens
            if hits:
                scored.append((len(hits), max((len(hit) for hit in hits), default=0), name))
        if not scored:
            return ""
        best = max((count, width) for count, width, _name in scored)
        names = [name for count, width, name in scored if (count, width) == best]
        return names[0] if len(names) == 1 else ""


def _system(row: dict, step: dict, resolver: _SystemResolver) -> str:
    """Prefer a canonical step label, then resolve row-level evidence labels."""
    step_value = str(step.get("integration") or "").strip()
    row_value = str(row.get("integration") or "").strip()
    component = step.get("component") or row.get("repo") or ""
    context = " ".join(str(value or "") for value in (
        step.get("category"), row.get("category"), step.get("name"), row.get("step_name"),
        step.get("milestone_alias"), row.get("object_name"),
        row.get("field_name"), row.get("file"), row.get("evidence"),
    ))
    evidence_context = " ".join(str(value or "") for value in (
        row.get("repo"), row.get("file"), row.get("object_name"), row.get("evidence"),
    ))
    evidence_system = resolver.evidence_match(evidence_context)
    if evidence_system:
        return evidence_system
    component_system = resolver.component_match(row.get("repo") or component)
    if component_system:
        return component_system
    if step_value and resolver.is_canonical(step_value):
        return resolver.resolve(step_value, component, context)
    resolved_row = resolver.resolve(row_value, component, context)
    if resolved_row and (not step_value or resolver.is_canonical(resolved_row)):
        return resolved_row
    return resolver.resolve(step_value, component, context) or resolved_row


def _trust_rank(value: str) -> int:
    return {"LOW": 1, "MED": 2, "HIGH": 3}.get(str(value or "").upper(), 0)


def _canonical_path(value: Any) -> str:
    return re.sub(r"\[\d+\]", "[]", str(value or "").strip())


def _path_key(value: Any) -> str:
    """Return a delimiter-preserving canonical field path.

    ``norm`` is intentionally suitable for fuzzy labels, but it is unsafe for
    field identity: ``category.name`` and ``CATEGORY_NAME`` both collapse to
    ``categoryname``.  The export truth model must preserve DTO/path segment
    boundaries so unrelated Swagger declarations can never cross-contaminate a
    Java field merely because their alphanumeric characters happen to match.
    """
    text = _canonical_path(value)
    segments = []
    for raw_segment in text.split("."):
        array_depth = raw_segment.count("[]")
        segment = norm(raw_segment.replace("[]", ""))
        if segment:
            segments.append(segment + "[]" * array_depth)
    return ".".join(segments)


def _single_parent_array_element_variant(value: Any) -> str:
    """Return the only safe DTO-to-array-element identity variant.

    Java mapper code commonly operates on one element DTO (``item.id``), while
    the inbound OpenAPI/order contract describes the same scoped element as
    ``item[].id``.  We bridge only that one explicit boundary.  Nested paths,
    already array-aware paths and unscoped leaf names deliberately abstain so
    the resolver can never turn a generic leaf-name match into provenance.
    """
    key = _path_key(value)
    segments = key.split(".") if key else []
    if len(segments) != 2 or any("[]" in segment for segment in segments):
        return ""
    parent, leaf = segments
    return f"{parent}[].{leaf}" if parent and leaf else ""


def _field_identity(display: str, row: dict, mapping_side: str = "") -> str:
    """Build a stable DTO/path-scoped identity instead of merging leaf names."""
    display = _canonical_path(display)
    if not display:
        return ""
    if "." in display or "[]" in display:
        return display
    object_name = str(row.get("object_name") or "").strip()
    if "->" in object_name and mapping_side in {"source", "target"}:
        source_object, target_object = _mapping_parts(object_name)
        object_name = source_object if mapping_side == "source" else target_object
    if object_name:
        return f"{object_name}.{display}"
    file_name = Path(str(row.get("file") or "")).stem
    if file_name:
        return f"{file_name}.{display}"
    return f"UNSCOPED.{display}"


def _leaf_name(value: Any) -> str:
    text = _canonical_path(value).removesuffix("[]")
    return re.split(r"\.|\[\]", text)[-1] if text else ""


def _canonical_data_type(value: Any) -> str:
    raw = str(value or "").strip()
    if not raw:
        return ""
    # Scanner declarations can include Java modifiers and annotations.  They
    # describe the member, not its data type, and must never surface as a type.
    cleaned = re.sub(r"@[A-Za-z0-9_.]+(?:\([^)]*\))?", " ", raw)
    cleaned = re.sub(
        r"\b(?:public|protected|private|static|final|volatile|transient|synchronized|abstract)\b",
        " ", cleaned, flags=re.I,
    )
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if not cleaned:
        return ""
    if "[]" in cleaned or re.search(r"\b(?:List|Set|Collection|Iterable|ArrayList|HashSet)\s*<", cleaned):
        return "array"
    simple = re.sub(r"<.*>", "", cleaned).split(".")[-1].replace("[]", "").strip().casefold()
    if simple in {"string", "char", "character", "charsequence"}: return "string"
    if simple in {"uuid"}: return "string"
    if simple in {"boolean", "bool"}: return "boolean"
    if simple in {"byte", "short", "integer", "int", "long", "biginteger"}: return "integer"
    if simple in {"number", "float", "double", "bigdecimal", "decimal"}: return "number"
    if simple in {"instant", "offsetdatetime", "zoneddatetime", "localdatetime", "datetime"}: return "date-time"
    if simple in {"localdate", "date"}: return "date"
    if simple in {"list", "set", "collection", "iterable", "array"} or "[]" in raw: return "array"
    if simple in {"map", "object", "jsonnode"}: return "object"
    if simple == "any": return "any"
    if simple in {"constant", "characteristic", "runtimevariable", "buildername", "mapkey"}: return ""
    return cleaned


def _logical_profile_type(profile: dict) -> str:
    """Resolve one declaration into a contract-level logical type."""
    canonical = _canonical_data_type(profile.get("type"))
    data_format = str(profile.get("format") or "").strip().casefold()
    if canonical == "string" and data_format in {"date", "date-time"}:
        return data_format
    return canonical


def _standard_length(value: int) -> int:
    for boundary in (8, 16, 20, 32, 36, 64, 128, 255, 512, 1024, 2048, 4000, 8192):
        if value <= boundary:
            return boundary
    return int(value * 1.25) + 1


class _FieldProfileResolver:
    """Resolve current type/length evidence from OpenAPI, Java and examples."""

    def __init__(self, model: dict, codegen_truth: dict | None = None):
        self.root = Path(str(model.get("root") or ""))
        self.order_document_count = int((model.get("order_example_summary") or {}).get("documents") or 0)
        self.exact: dict[str, list[dict]] = defaultdict(list)
        self.leaf: dict[str, list[dict]] = defaultdict(list)
        self.java_exact: dict[tuple[str, str], list[dict]] = defaultdict(list)
        self._file_cache: dict[Path, list[str]] = {}
        for field in (codegen_truth or {}).get("profiles", []) or []:
            self._add_profile(dict(field))
        for spec in model.get("swagger_specs", []) or []:
            spec_file = str(spec.get("file") or "")
            integration = str(spec.get("integration") or "")
            for operation in spec.get("operations", []) or []:
                op_label = f"{spec_file}#{operation.get('operationId') or operation.get('method')}"
                for scope, fields in (
                    ("REQUEST", operation.get("request_fields") or []),
                    ("RESPONSE", operation.get("response_fields") or []),
                ):
                    for field in fields:
                        profile = dict(field)
                        profile.update({
                            "source_kind": "OPENAPI_DECLARATION",
                            "integration": integration,
                            "operation_method": str(operation.get("method") or "").upper(),
                            "operation_path": str(operation.get("path") or ""),
                            "payload_scope": scope,
                            "spec_file": spec_file,
                        })
                        profile["evidence"] = f"OPENAPI_{scope}:{op_label}:{field.get('path') or ''}"
                        self._add_profile(profile)
        for participant in model.get("source_participants", []) or []:
            for field in participant.get("fields") or []:
                profile = {
                    "path": field.get("path"), "name": field.get("name"),
                    "type": field.get("declared_type"), "format": field.get("declared_format"),
                    "type_candidates": field.get("declared_type_candidates") or [],
                    "min_length": field.get("declared_min_length"),
                    "max_length": field.get("declared_max_length"),
                    "minimum": field.get("declared_minimum"),
                    "maximum": field.get("declared_maximum"),
                    "min_items": field.get("declared_min_items"),
                    "max_items": field.get("declared_max_items"),
                    "observed_max_length": field.get("observed_max_length"),
                    "observed_min_length": field.get("observed_min_length"),
                    "observed_p95_length": field.get("observed_p95_length"),
                    "observed_p99_length": field.get("observed_p99_length"),
                    "observed_types": field.get("observed_types") or [],
                    "enum": field.get("enum") or [],
                    "enum_domain_candidates": field.get("enum_domain_candidates") or [],
                    "pattern": field.get("pattern") or "",
                    "schema_composition_modes": field.get("schema_composition_modes") or [],
                    "required": field.get("required"), "nullable": field.get("nullable"),
                    "integration": participant.get("name") or "",
                    "categories": field.get("categories") or participant.get("categories") or [],
                    "source_kind": "OPENAPI_EXAMPLE_SCHEMA",
                    "payload_scope": "REQUEST",
                    "evidence": f"OPENAPI_EXAMPLE:{participant.get('name')}:{field.get('path')}",
                }
                self._add_profile(profile)
        for field in model.get("order_example_profiles", []) or []:
            profile = dict(field)
            profile["source_kind"] = "ORDER_EXAMPLE"
            profile["payload_scope"] = "RUNTIME_PRODUCT_ORDER_SNAPSHOT"
            self._add_profile(profile)
        for field in model.get("fields", []) or []:
            class_name, field_name = str(field.get("class_name") or ""), str(field.get("field_name") or "")
            if class_name and field_name:
                self.java_exact[(norm(class_name), norm(field_name))].append(field)

    def _add_profile(self, profile: dict) -> None:
        path_key = _path_key(profile.get("path"))
        leaf_key = norm(profile.get("name") or _leaf_name(profile.get("path")))
        if path_key:
            self.exact[path_key].append(profile)
        if leaf_key:
            self.leaf[leaf_key].append(profile)

    def _resolve_file(self, raw: Any) -> Path | None:
        path = Path(str(raw or ""))
        candidates = [path] if path.is_absolute() else [self.root / path, self.root.parent / path]
        if self.root.name.lower() != "pom-repos":
            candidates.append(self.root / "pom-repos" / path)
        return next((candidate for candidate in candidates if candidate.is_file()), None)

    def _java_profile(self, field: dict) -> dict:
        result = {
            "type": field.get("field_type") or "", "format": "", "min_length": None,
            "max_length": None, "observed_max_length": None, "observed_types": [],
            "minimum": None, "maximum": None, "min_items": None, "max_items": None,
            "enum": [], "pattern": "", "required": None, "nullable": None,
            "source_kind": "JAVA_DECLARATION",
            "evidence": f"JAVA:{field.get('file') or ''}:{field.get('line') or 0}",
        }
        path = self._resolve_file(field.get("file"))
        line_no = int(field.get("line") or 0)
        if not path or not line_no:
            return result
        if path not in self._file_cache:
            self._file_cache[path] = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        lines = self._file_cache[path]
        context = "\n".join(lines[max(0, line_no - 10):min(len(lines), line_no + 1)])
        for pattern, key in (
            (r"@(?:Size|Length)\s*\([^)]*?min\s*=\s*(\d+)", "min_length"),
            (r"@(?:Size|Length)\s*\([^)]*?max\s*=\s*(\d+)", "max_length"),
            (r"@Column\s*\([^)]*?length\s*=\s*(\d+)", "max_length"),
        ):
            match = re.search(pattern, context, re.I | re.S)
            if match:
                result[key] = int(match.group(1))
        pattern_match = re.search(r"@Pattern\s*\([^)]*?regexp\s*=\s*\"([^\"]+)", context, re.S)
        if pattern_match:
            result["pattern"] = pattern_match.group(1)
        for pattern, key in (
            (r"@(?:Min|DecimalMin)\s*\(\s*(?:value\s*=\s*)?\"?(-?\d+(?:\.\d+)?)", "minimum"),
            (r"@(?:Max|DecimalMax)\s*\(\s*(?:value\s*=\s*)?\"?(-?\d+(?:\.\d+)?)", "maximum"),
        ):
            match = re.search(pattern, context, re.I | re.S)
            if match:
                raw_value = match.group(1)
                result[key] = float(raw_value) if "." in raw_value else int(raw_value)
        if re.search(r"@NotNull\b|@NotBlank\b|@NotEmpty\b", context):
            result["required"] = True
            result["nullable"] = False
        elif re.search(r"@Nullable\b", context):
            result["nullable"] = True
        return result

    def _context_score(self, profile: dict, life: dict, category: str) -> int:
        """Score a contract declaration only against evidence in this lifecycle."""
        categories = {str(value) for value in profile.get("categories") or [] if str(value)}
        if categories and category and category not in categories:
            return -1
        kind = str(profile.get("source_kind") or "")
        contract_scoped = kind.startswith("OPENAPI") or kind == "CODEGEN_LOCAL_OPENAPI_DECLARATION"
        if not contract_scoped:
            return 1
        if (
            kind == "CODEGEN_LOCAL_OPENAPI_DECLARATION"
            and _path_key(profile.get("path"))
            == _path_key(life.get("identity") or life.get("display"))
        ):
            # The Maven binding already supplies the complete generated
            # package + schema + member identity.  Requiring the downstream
            # integration label to equal the contract owner would reject
            # precisely the mapper edges this evidence is meant to type.
            consumer_repo = str(profile.get("consumer_repo") or "")
            if consumer_repo and life.get("repos") and consumer_repo not in life.get("repos", set()):
                return -1
            return 300
        expected_payload_scopes = set()
        source_roles = {
            str(candidate.get("role") or "")
            for candidate in life.get("source_candidates") or []
        }
        if "SUCCESS_RESPONSE_SOURCE" in source_roles:
            expected_payload_scopes.add("RESPONSE")
        if "INBOUND_PAYLOAD_SOURCE" in source_roles:
            expected_payload_scopes.add("REQUEST")
        payload_scope = str(profile.get("payload_scope") or "").upper()
        if expected_payload_scopes and payload_scope and payload_scope not in expected_payload_scopes:
            return -1
        response_statuses = {str(value) for value in life.get("response_statuses", set()) if str(value)}
        profile_status = str(profile.get("status") or "")
        if payload_scope == "RESPONSE" and response_statuses and profile_status and profile_status not in response_statuses:
            return -1
        systems = {
            str(value) for value in (
                *life.get("system_contexts", {}).keys(),
                *life.get("source_systems", set()),
                *life.get("targets", {}).keys(),
            ) if str(value) and not str(value).startswith("UNRESOLVED_SYSTEM::")
        }
        score = 0
        integration = str(profile.get("integration") or "")
        if integration:
            if any(norm(integration) == norm(system) for system in systems):
                score += 200
            elif systems:
                return -1
        method = str(profile.get("operation_method") or "").upper()
        operation_path = _endpoint_signature(profile.get("operation_path"))
        life_methods = {
            token
            for value in life.get("methods", set())
            for token in re.findall(r"\b(?:GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\b", str(value).upper())
        }
        life_paths = {
            _endpoint_signature(path)
            for value in life.get("paths", set())
            for path in _truth_paths(value)
            if _endpoint_signature(path)
        }
        if method and life_methods:
            if method in life_methods:
                score += 60
            else:
                return -1
        if operation_path and life_paths:
            if operation_path in life_paths or any(
                operation_path.endswith(path) or path.endswith(operation_path) for path in life_paths
            ):
                score += 140
            else:
                return -1
        return score

    def _scoped_profiles(self, rows: list[dict], life: dict, category: str) -> list[dict]:
        if not rows:
            return []
        scored = [(self._context_score(row, life, category), row) for row in rows]
        matched = [(score, row) for score, row in scored if score > 1]
        if matched:
            best = max(score for score, _row in matched)
            # Preserve exact implementation/observation rows beside the best
            # context-bound contract. Otherwise a matching order observation
            # disappears as soon as an OpenAPI operation is selected.
            return [
                row for score, row in scored
                if score == best or (
                    score == 1
                    and not (
                        str(row.get("source_kind") or "").startswith("OPENAPI")
                        or str(row.get("source_kind") or "") == "CODEGEN_LOCAL_OPENAPI_DECLARATION"
                    )
                )
            ]
        # Unscoped fixtures, Java and observational rows are eligible; scoped
        # OpenAPI declarations from a different system/operation are not.
        return [
            row for score, row in scored
            if score == 1 or (
                score == 0
                and not row.get("integration")
                and not row.get("operation_method")
                and not row.get("operation_path")
            )
        ]

    def profile(self, identity: str, field_name: str, life: dict, category: str = "") -> dict:
        profiles: list[dict] = []
        scopes: list[tuple[str, float]] = []
        identity_key = _path_key(identity)
        exact_profiles = self._scoped_profiles(self.exact.get(identity_key, []), life, category)
        if exact_profiles:
            profiles.extend(exact_profiles)
            scopes.append(("EXACT_DELIMITER_PRESERVED_PATH", 1.0))

        bridged_profiles: list[dict] = []
        for alias in life.get("profile_aliases") or []:
            alias_key = _path_key(alias.get("path"))
            if not alias_key:
                continue
            alias_category = str(alias.get("category") or category)
            for profile in self._scoped_profiles(self.exact.get(alias_key, []), life, alias_category):
                if profile not in bridged_profiles:
                    bridged_profiles.append(profile)
        if bridged_profiles:
            profiles.extend(profile for profile in bridged_profiles if profile not in profiles)
            scopes.append(("MAPSTRUCT_EXACT_PROFILE_BRIDGE", 0.98))

        leaf_key = norm(_leaf_name(field_name or identity))
        object_keys: list[tuple[str, str]] = []
        type_objects = life.get("type_objects") or life.get("objects", set())
        for value in type_objects:
            for side in str(value or "").split("->"):
                side = side.strip()
                if not side:
                    continue
                object_keys.append((norm(side.rsplit(".", 1)[-1]), side))
        java_profiles = []
        for object_key, object_identity in object_keys:
            candidates = self.java_exact.get((object_key, leaf_key), [])
            if "." in object_identity and "::" not in object_identity:
                # A simple Java class name is not a safe match for an imported
                # FQCN: several repositories legitimately contain ProductOrder,
                # Error or Note classes with different member types.  Require
                # the declaration file path to encode the same full package.
                expected_suffix = object_identity.replace(".", "/").casefold() + ".java"
                candidates = [
                    row for row in candidates
                    if str(row.get("file") or "").replace("\\", "/").casefold().endswith(expected_suffix)
                ]
            java_profiles.extend(self._java_profile(row) for row in candidates)
        if java_profiles:
            profiles.extend(java_profiles)
            scopes.append(("JAVA_OBJECT_FIELD", 0.95))

        # OpenAPI payloads often omit the DTO root from flattened paths.  A
        # suffix is accepted only when current integration/operation context
        # selects it; global ``id``/``name`` agreement is never enough.
        if not exact_profiles and not bridged_profiles and "." in identity_key and not identity_key.startswith("unscoped."):
            identity_segments = identity_key.split(".")
            suffix_keys = []
            if len(identity_segments) > 2:
                suffix_keys.append(".".join(identity_segments[-2:]))
            suffix_keys.append(identity_segments[-1])
            for suffix_key in suffix_keys:
                suffix_profiles = self._scoped_profiles(self.exact.get(suffix_key, []), life, category)
                scoped_suffix = [
                    row for row in suffix_profiles
                    if (
                        self._context_score(row, life, category) > 1
                        or (
                            not str(row.get("source_kind") or "").startswith("OPENAPI")
                            and str(row.get("source_kind") or "") != "ORDER_EXAMPLE"
                        )
                    )
                ]
                if scoped_suffix:
                    profiles.extend(scoped_suffix)
                    scopes.append(("CONTEXT_BOUND_OPENAPI_SUFFIX", 0.9))
                    break

        if not profiles and not identity_key.startswith("unscoped."):
            # Runtime ProductOrder samples are exact structural observations.
            # A globally unique leaf is not enough to attach them to an
            # unrelated DTO, builder or enrichment service field.
            leaf_profiles = [
                row for row in self.leaf.get(leaf_key, [])
                if str(row.get("source_kind") or "") != "ORDER_EXAMPLE"
            ]
            distinct_paths = {_path_key(row.get("path")) for row in leaf_profiles if _path_key(row.get("path"))}
            canonical_types = {
                _logical_profile_type({**row, "type": value})
                for row in leaf_profiles
                for value in [row.get("type"), *(row.get("observed_types") or [])]
            } - {"", "null"}
            if len(distinct_paths) == 1 and len(canonical_types) == 1:
                profiles.extend(self._scoped_profiles(leaf_profiles, life, category))
                if profiles:
                    scopes.append(("UNIQUE_GLOBAL_FIELD_PATH_CONSENSUS", 0.7))

        for raw_type in life.get("types", set()):
            profiles.append({
                "type": raw_type, "source_kind": "DATA_IO_DECLARATION",
                "evidence": "DATA_IO_FIELD_TYPE",
            })
            scopes.append(("DATA_IO_DECLARATION", 0.8))

        def split_types(value: Any, profile: dict) -> set[str]:
            result = set()
            for part in re.split(r"\s*\|\s*", str(value or "")):
                logical = _logical_profile_type({**profile, "type": part})
                if logical:
                    result.add(logical)
            return result

        declared_types_by_kind: dict[str, set[str]] = defaultdict(set)
        alternative_declared_types: set[str] = set()
        strict_authoritative_types: set[str] = set()
        for row in profiles:
            source_kind = str(row.get("source_kind") or "")
            row_types: set[str] = set()
            for raw in [row.get("type"), *(row.get("type_candidates") or [])]:
                row_types.update(split_types(raw, row))
            declared_types_by_kind[source_kind].update(row_types)
            if source_kind in {
                "OPENAPI_DECLARATION", "OPENAPI_EXAMPLE_SCHEMA", "JAVA_DECLARATION",
                "CODEGEN_LOCAL_OPENAPI_DECLARATION",
            }:
                modes = {str(value).upper() for value in row.get("schema_composition_modes") or []}
                if modes & {"ONEOF", "ANYOF"}:
                    alternative_declared_types.update(row_types)
                else:
                    strict_authoritative_types.update(row_types)
        authoritative_kinds = {
            "OPENAPI_DECLARATION", "OPENAPI_EXAMPLE_SCHEMA", "JAVA_DECLARATION",
            "CODEGEN_LOCAL_OPENAPI_DECLARATION",
        }
        authoritative_types = {
            value
            for kind, values in declared_types_by_kind.items()
            if kind in authoritative_kinds
            for value in values
        }
        hint_types = {
            value
            for kind, values in declared_types_by_kind.items()
            if kind not in authoritative_kinds
            for value in values
        }
        # DATA_IO can fill a declaration gap, but it is not allowed to
        # overrule an exact contract or Java member declaration. Scanner rows
        # may carry a single mapping-side hint for both sides of the mapping.
        types = set(authoritative_types or hint_types)
        observed_types_by_kind: dict[str, set[str]] = defaultdict(set)
        for row in profiles:
            source_kind = str(row.get("source_kind") or "")
            for raw in row.get("observed_types") or []:
                observed_types_by_kind[source_kind].update(split_types(raw, row) - {"null"})
        observed_types = {
            value
            for values in observed_types_by_kind.values()
            for value in values
        }
        native_types = _join(row.get("type") for row in profiles)
        formats = {
            str(value or "").strip().casefold()
            for row in profiles
            for value in [row.get("format"), *(row.get("format_candidates") or [])]
        } - {""}
        # A date/date-time declaration is a semantic specialization of its
        # JSON carrier type ``string``.  When both describe the same exact
        # field, keep the stronger logical declaration instead of reporting a
        # false type conflict.
        for specialized in ("date", "date-time"):
            if specialized in types and "string" in types:
                types.remove("string")
                alternative_declared_types.discard("string")
                strict_authoritative_types.discard("string")
        observed_formats = {
            str(value).strip().casefold()
            for row in profiles for value in (row.get("observed_formats") or []) if str(value or "").strip()
        }
        def numeric_candidates(row: dict, key: str) -> list[int | float]:
            return [
                value for value in [row.get(key), *(row.get(f"{key}_candidates") or [])]
                if isinstance(value, (int, float)) and not isinstance(value, bool)
            ]
        min_lengths = {value for row in profiles for value in numeric_candidates(row, "min_length")}
        max_lengths = {value for row in profiles for value in numeric_candidates(row, "max_length")}
        minimums = {value for row in profiles for value in numeric_candidates(row, "minimum")}
        maximums = {value for row in profiles for value in numeric_candidates(row, "maximum")}
        min_items = {value for row in profiles for value in numeric_candidates(row, "min_items")}
        max_items = {value for row in profiles for value in numeric_candidates(row, "max_items")}
        patterns = {
            str(value)
            for row in profiles
            for value in (row.get("pattern_candidates") or ([row.get("pattern")] if row.get("pattern") else []))
            if str(value or "")
        }
        enum_sets = set()
        for row in profiles:
            modes = {str(value).upper() for value in row.get("schema_composition_modes") or []}
            if row.get("enum") and modes & {"ONEOF", "ANYOF"}:
                # oneOf/anyOf branches define an allowed union. The loader
                # already preserves that union in ``enum``; branch-local
                # subsets are provenance, not mutually contradictory domains.
                domains = [row.get("enum")]
            else:
                domains = row.get("enum_domain_candidates") or ([row.get("enum")] if row.get("enum") else [])
            for domain in domains:
                values = tuple(sorted({str(value) for value in domain or []}, key=str.casefold))
                if values:
                    enum_sets.add(values)
        required_values = {
            bool(value)
            for row in profiles
            for value in (row.get("required_candidates") or ([row.get("required")] if row.get("required") is not None else []))
        }
        nullable_values = {
            bool(value)
            for row in profiles
            for value in (row.get("nullable_candidates") or ([row.get("nullable")] if row.get("nullable") is not None else []))
        }
        observed_lengths = [row.get("observed_max_length") for row in profiles if isinstance(row.get("observed_max_length"), (int, float))]
        observed_min_lengths = [row.get("observed_min_length") for row in profiles if isinstance(row.get("observed_min_length"), (int, float))]
        observed_p95_lengths = [row.get("observed_p95_length") for row in profiles if isinstance(row.get("observed_p95_length"), (int, float))]
        observed_p99_lengths = [row.get("observed_p99_length") for row in profiles if isinstance(row.get("observed_p99_length"), (int, float))]
        observed_precisions = [row.get("observed_numeric_precision") for row in profiles if isinstance(row.get("observed_numeric_precision"), (int, float))]
        observed_scales = [row.get("observed_numeric_scale") for row in profiles if isinstance(row.get("observed_numeric_scale"), (int, float))]
        example_observations = [row.get("example_observation_count") for row in profiles if isinstance(row.get("example_observation_count"), (int, float))]
        example_documents = [row.get("example_document_count") for row in profiles if isinstance(row.get("example_document_count"), (int, float))]
        example_null_observations = [row.get("example_null_observation_count") for row in profiles if isinstance(row.get("example_null_observation_count"), (int, float))]
        evidence = _join(row.get("evidence") for row in profiles)
        observed_max = max(observed_lengths, default=None)
        observed_min = min(observed_min_lengths, default=None)
        observed_p95 = max(observed_p95_lengths, default=None)
        observed_p99 = max(observed_p99_lengths, default=None)
        declared_min = next(iter(min_lengths)) if len(min_lengths) == 1 else None
        declared_max = next(iter(max_lengths)) if len(max_lengths) == 1 else None
        detected_format = next(iter(formats or observed_formats)) if len(formats or observed_formats) == 1 else ""
        type_candidates = _join(types | observed_types)
        sanctioned_declared_union = bool(
            len(types) > 1
            and alternative_declared_types == types
            and (not strict_authoritative_types or strict_authoritative_types <= alternative_declared_types)
        )
        detected = next(iter(types)) if len(types) == 1 else _join(types) if sanctioned_declared_union else ""
        if not types and len(observed_types) == 1:
            detected = next(iter(observed_types))
        suggested_type, suggested_max, reason, suggestion_basis = "", None, "", ""
        leaf_text = _leaf_name(field_name or identity).casefold()
        logical_string = bool(re.search(
            r"uuid|msisdn|phone|telephone|postal|postcode|zipcode|iban|imsi|iccid|imei|"
            r"external.*id|customer.*id|order.*id|product.*id|service.*id|party.*id",
            leaf_text,
        ))
        def observed_type_compatible(observed: str, declared: str) -> bool:
            if observed == declared:
                return True
            if observed == "integer" and declared == "number":
                return True
            if observed == "string" and declared in {"date", "date-time"}:
                return bool(observed_formats & {"date", "date-time"})
            return False

        incompatible_observed = {
            observed for observed in observed_types
            if types and not any(observed_type_compatible(observed, declared) for declared in types)
        }
        declaration_type_conflict = len(types) > 1 and not sanctioned_declared_union
        authoritative_sample_nonconformance = bool(
            incompatible_observed
            and len(types) == 1
            and authoritative_types
            and not declaration_type_conflict
        )
        # A non-conforming example/runtime observation must not erase an
        # otherwise unambiguous authoritative OpenAPI/Java contract. Keep the
        # contract type as the resolved type and expose the bad observation as
        # a separate, fail-closed P0 quality condition. Without an
        # authoritative contract there is no safe winner, so the mismatch
        # remains an evidence conflict.
        type_conflict = declaration_type_conflict or bool(
            incompatible_observed and not authoritative_sample_nonconformance
        )
        format_conflict = len(formats) > 1 or (observed_formats and formats and not observed_formats <= formats)
        length_conflict = len(min_lengths) > 1 or len(max_lengths) > 1 or (
            declared_min is not None and declared_max is not None and declared_min > declared_max
        )
        if type_conflict:
            detected = ""
            status = "TYPE_EVIDENCE_CONFLICT"
            reason = f"Nincs feloldott típus; deklarált jelöltek: {type_candidates or '-'}, megfigyelt: {_join(observed_types) or '-'}"
        elif authoritative_sample_nonconformance:
            status = "OBSERVED_VALUE_SCHEMA_NONCONFORMANCE"
            reason = (
                f"A feloldott szerződéses típus {detected}; a minta/megfigyelés nem konform "
                f"típusai: {_join(incompatible_observed)}. A deklaráció megmarad, a hibás minta "
                "külön P0 adatminőségi hibaként kezelendő."
            )
        elif sanctioned_declared_union:
            status = "DECLARED_POLYMORPHIC_UNION"
            reason = f"Az OpenAPI oneOf/anyOf szerződés több engedélyezett típust deklarál: {_join(types)}."
        elif not types and len(observed_types) > 1:
            detected = _join(observed_types)
            status = "OBSERVED_POLYMORPHIC_UNION"
            reason = (
                f"A rendelkezésre álló minták bizonyított típusuniója: {_join(observed_types)}. "
                "Ez megfigyelt értékkészlet, nem deklarált OpenAPI/Java engedélyezés."
            )
        elif not types and observed_types:
            status = "OBSERVED_TYPE_ONLY"
        elif not types:
            status = "UNRESOLVED_TYPE_EVIDENCE_GAP"
            reason = "Az aktuális statikus források nem tartalmaznak egyértelmű típusdeklarációt."
        elif format_conflict:
            status = "FORMAT_EVIDENCE_CONFLICT"
            reason = f"Eltérő formátumdeklarációk: {_join(formats | observed_formats)}."
        elif length_conflict:
            status = "LENGTH_EVIDENCE_CONFLICT"
            suggested_type = detected
            reason = f"Eltérő hosszkorlátok; min jelöltek: {_join(min_lengths) or '-'}, max jelöltek: {_join(max_lengths) or '-'}."
        elif declared_max is not None and observed_max is not None and observed_max > declared_max:
            status = "OBSERVED_EXCEEDS_DECLARED_MAX"
            suggested_type = detected
            suggested_max = _standard_length(int(observed_max * 1.25) + 1)
            reason = f"A megfigyelt {observed_max} hossz meghaladja a deklarált {declared_max} maximumot."
            suggestion_basis = "OBSERVED_MAX_WITH_25_PERCENT_HEADROOM"
        elif logical_string and detected in {"integer", "number"}:
            status = "LOGICAL_TYPE_RISK"
            suggested_type = "string"
            suggested_max = 36 if "uuid" in leaf_text else 64
            reason = "Az azonosító/jellegkód megőrzése miatt szöveges tárolás biztonságosabb."
            suggestion_basis = "IDENTIFIER_SEMANTIC_SAFETY_RULE"
        elif detected == "string" and declared_max is None:
            status = "LENGTH_UNBOUNDED_SUGGESTION"
            suggested_type = "string"
            enum_values = next(iter(enum_sets)) if len(enum_sets) == 1 else ()
            if detected_format == "uuid" or "uuid" in leaf_text:
                suggested_max = 36
                suggestion_basis = "UUID_FORMAT_BOUND"
            elif detected_format == "email" or "email" in leaf_text:
                suggested_max = 254
                suggestion_basis = "EMAIL_STANDARD_PRACTICAL_BOUND"
            elif re.search(r"country.*code|countrycode", leaf_text):
                suggested_max = 2
                suggestion_basis = "ISO_COUNTRY_CODE_SEMANTIC_RULE"
            elif re.search(r"currency.*code|currencycode", leaf_text):
                suggested_max = 3
                suggestion_basis = "ISO_CURRENCY_CODE_SEMANTIC_RULE"
            elif observed_max is not None:
                suggested_max = _standard_length(max(
                    int(observed_max),
                    max(1, int((observed_p99 if observed_p99 is not None else observed_max) * 1.25) + 1),
                ))
                suggestion_basis = "ORDER_SAMPLE_P99_WITH_HEADROOM_AND_OBSERVED_MAX_FLOOR"
            elif enum_values:
                suggested_max = max(len(value) for value in enum_values)
                suggestion_basis = "DECLARED_ENUM_MAXIMUM_VALUE_LENGTH"
            elif re.search(r"description|message|comment|note|text", leaf_text):
                suggested_max = 2048
                suggestion_basis = "SEMANTIC_TEXT_HEURISTIC_REQUIRES_REVIEW"
            elif re.search(r"url|uri|href|link", leaf_text):
                suggested_max = 2048
                suggestion_basis = "URI_LENGTH_HEURISTIC_REQUIRES_REVIEW"
            elif re.search(r"code|status|state|type|role|category", leaf_text):
                suggested_max = 128
                suggestion_basis = "SEMANTIC_CODE_HEURISTIC_REQUIRES_REVIEW"
            else:
                suggested_max = 255
                suggestion_basis = "GENERIC_STRING_HEURISTIC_REQUIRES_REVIEW"
            reason = "Nincs deklarált felső hosszkorlát; a javaslat formátum-, enum- vagy megfigyelt példa-alapú."
        elif detected == "any":
            status = "DECLARED_UNCONSTRAINED_ANY"
            reason = (
                "Az aktuális OpenAPI-szerződés szándékosan korlátozás nélküli 'any' értéket enged; "
                "ez egzakt jelenlegi szerződésállapot, nem konkrét fizikai típus."
            )
            suggestion_basis = "CONTRACT_REQUIRES_CONCRETE_ONEOF_OR_TYPED_SCHEMA_REVIEW"
        else:
            status = "CONSISTENT_WITH_CURRENT_EVIDENCE"
        if not suggested_type and status not in {
            "UNRESOLVED_TYPE_EVIDENCE_GAP", "TYPE_EVIDENCE_CONFLICT", "OBSERVED_TYPE_CONFLICT",
            "FORMAT_EVIDENCE_CONFLICT", "LENGTH_EVIDENCE_CONFLICT",
        }:
            suggested_type = detected
        if not suggestion_basis and suggested_type:
            suggestion_basis = "CURRENT_CONTRACT_RETAINED"

        declared_minimum = next(iter(minimums)) if len(minimums) == 1 else None
        declared_maximum = next(iter(maximums)) if len(maximums) == 1 else None
        declared_min_items = next(iter(min_items)) if len(min_items) == 1 else None
        declared_max_items = next(iter(max_items)) if len(max_items) == 1 else None
        if detected in {"string", "date", "date-time"}:
            current_length = (
                f"{declared_min if declared_min is not None else 0}..{declared_max}"
                if declared_max is not None
                else "UNBOUNDED_BY_CURRENT_CONTRACT"
            )
            current_length_status = "DECLARED_BOUND" if declared_max is not None else "NO_DECLARED_UPPER_BOUND"
        elif detected == "array":
            current_length = (
                f"items:{declared_min_items if declared_min_items is not None else 0}..{declared_max_items}"
                if declared_max_items is not None
                else "UNBOUNDED_COLLECTION_BY_CURRENT_CONTRACT"
            )
            current_length_status = "DECLARED_ITEM_BOUND" if declared_max_items is not None else "NO_DECLARED_ITEM_UPPER_BOUND"
        elif detected:
            current_length = "NOT_APPLICABLE_TO_LOGICAL_TYPE"
            current_length_status = "NOT_APPLICABLE"
        else:
            current_length = "UNRESOLVED_WITH_TYPE"
            current_length_status = "UNRESOLVED"

        if authoritative_types:
            if incompatible_observed:
                sample_contract_conformance_status = "NONCONFORMING_OBSERVATION_PRESENT"
            elif observed_types:
                sample_contract_conformance_status = "OBSERVATIONS_CONFORM_TO_CONTRACT"
            else:
                sample_contract_conformance_status = "AUTHORITATIVE_CONTRACT_NOT_OBSERVED"
        elif observed_types:
            sample_contract_conformance_status = "NO_AUTHORITATIVE_CONTRACT_FOR_OBSERVATIONS"
        else:
            sample_contract_conformance_status = "NO_CONTRACT_OR_OBSERVATION"

        domain_conflict = any((
            len(minimums) > 1, len(maximums) > 1, len(min_items) > 1, len(max_items) > 1,
            len(patterns) > 1, len(enum_sets) > 1,
        ))
        pattern = next(iter(patterns)) if len(patterns) == 1 else ""
        enum_values = next(iter(enum_sets)) if len(enum_sets) == 1 else ()
        if declared_minimum is not None and declared_maximum is not None and declared_minimum > declared_maximum:
            domain_conflict = True
        if declared_min_items is not None and declared_max_items is not None and declared_min_items > declared_max_items:
            domain_conflict = True
        if domain_conflict:
            data_domain_status = "DOMAIN_EVIDENCE_CONFLICT"
            data_domain = ""
            domain_reason = "Több, egymással nem azonos tartománydeklaráció található; nincs egyetlen tartomány tényként kijelölve."
        elif enum_values:
            data_domain_status = "DECLARED_ENUM_DOMAIN"
            data_domain = "enum{" + ", ".join(enum_values) + "}"
            domain_reason = "Aktuális OpenAPI/Java enum deklaráció."
        elif declared_minimum is not None or declared_maximum is not None:
            data_domain_status = "DECLARED_NUMERIC_RANGE"
            data_domain = f"[{declared_minimum if declared_minimum is not None else '-∞'}, {declared_maximum if declared_maximum is not None else '∞'}]"
            domain_reason = "Aktuális numerikus minimum/maximum deklaráció."
        elif pattern:
            data_domain_status = "DECLARED_PATTERN_DOMAIN"
            data_domain = f"pattern:{pattern}"
            domain_reason = "Aktuális regex mintadeklaráció."
        elif declared_min is not None or declared_max is not None:
            data_domain_status = "DECLARED_LENGTH_DOMAIN"
            data_domain = f"length[{declared_min if declared_min is not None else 0}, {declared_max if declared_max is not None else '∞'}]"
            domain_reason = "Aktuális karakterhossz-deklaráció."
        elif declared_min_items is not None or declared_max_items is not None:
            data_domain_status = "DECLARED_COLLECTION_SIZE_DOMAIN"
            data_domain = f"items[{declared_min_items if declared_min_items is not None else 0}, {declared_max_items if declared_max_items is not None else '∞'}]"
            domain_reason = "Aktuális kollekcióméret-deklaráció."
        elif detected_format:
            data_domain_status = "FORMAT_CONSTRAINED_DOMAIN"
            data_domain = f"format:{detected_format}"
            domain_reason = "Aktuális formátumdeklaráció vagy egyértelmű megfigyelt formátum."
        elif detected == "boolean":
            data_domain_status = "INTRINSIC_BOOLEAN_DOMAIN"
            data_domain = "{true, false}"
            domain_reason = "A boolean típus belső tartománya."
        elif observed_max is not None:
            data_domain_status = "OBSERVED_BOUND_ONLY"
            data_domain = f"observed-max-length:{observed_max}"
            domain_reason = "Csak value-free ordermegfigyelés; nem deklarált korlát."
        else:
            data_domain_status = "UNRESOLVED_DOMAIN_EVIDENCE_GAP"
            data_domain = ""
            domain_reason = "Az aktuális források nem deklarálnak enumot, tartományt, mintát vagy felső korlátot."

        strongest_scope = max(scopes, key=lambda item: item[1]) if scopes else ("EVIDENCE_GAP", 0.0)
        type_confidence = strongest_scope[1]
        if status in {"TYPE_EVIDENCE_CONFLICT", "OBSERVED_TYPE_CONFLICT", "FORMAT_EVIDENCE_CONFLICT"}:
            type_confidence = 0.0
        elif status == "OBSERVED_VALUE_SCHEMA_NONCONFORMANCE":
            type_confidence = min(type_confidence, 0.90)
        elif status == "OBSERVED_TYPE_ONLY":
            type_confidence = min(type_confidence or 0.55, 0.55)
        elif status == "OBSERVED_POLYMORPHIC_UNION":
            type_confidence = min(type_confidence or 0.5, 0.5)
        domain_confidence = 0.0 if domain_conflict else type_confidence if data_domain else 0.0
        source_labels = {
            "OPENAPI_DECLARATION": "OPENAPI_CONTRACT",
            "OPENAPI_EXAMPLE_SCHEMA": "OPENAPI_REQUEST_EXAMPLE_SCHEMA",
            "CODEGEN_LOCAL_OPENAPI_DECLARATION": "CODEGEN_LOCAL_OPENAPI_CONTRACT",
            "JAVA_DECLARATION": "JAVA_MEMBER_DECLARATION",
            "ORDER_EXAMPLE": "ORDER_RUNTIME_SAMPLE",
            "DATA_IO_DECLARATION": "CODE_OR_BPMN_DATA_IO_HINT",
        }
        evidence_authorities = {
            source_labels.get(str(row.get("source_kind") or ""), str(row.get("source_kind") or "UNKNOWN"))
            for row in profiles
        } - {"", "UNKNOWN"}
        evidence_assertions = set()
        for kind, values in declared_types_by_kind.items():
            if values:
                evidence_assertions.add(f"{source_labels.get(kind, kind)}={_join(values)}")
        for kind, values in observed_types_by_kind.items():
            label = source_labels.get(kind, kind or "UNKNOWN")
            if values and label != "UNKNOWN":
                # Preserve each authority's own assertion. Pooling the
                # observed union here would falsely attribute an OpenAPI
                # example type to an imported order (or vice versa).
                evidence_assertions.add(f"{label}_OBSERVED={_join(values)}")
        observed_document_count = int(max(example_documents, default=0))
        observed_document_coverage = (
            round(observed_document_count / self.order_document_count, 4)
            if self.order_document_count else 0.0
        )
        codegen_contract_alignments = _join(
            row.get("contract_alignment") for row in profiles
            if row.get("source_kind") == "CODEGEN_LOCAL_OPENAPI_DECLARATION"
        )
        codegen_contract_evidence = _join(
            row.get("evidence") for row in profiles
            if row.get("source_kind") == "CODEGEN_LOCAL_OPENAPI_DECLARATION"
        )
        return {
            "detected_data_type": detected,
            "type_resolution_status": status,
            "data_type_candidates": type_candidates,
            "sample_contract_conformance_status": sample_contract_conformance_status,
            "sample_contract_nonconforming_types": _join(incompatible_observed),
            "native_type_declarations": native_types,
            "data_type_format": detected_format,
            "data_format_candidates": _join(formats | observed_formats),
            "declared_min_length": declared_min,
            "declared_max_length": declared_max,
            "declared_min_length_candidates": _join(min_lengths),
            "declared_max_length_candidates": _join(max_lengths),
            "current_data_length": current_length,
            "current_data_length_status": current_length_status,
            "declared_minimum": declared_minimum,
            "declared_maximum": declared_maximum,
            "declared_min_items": declared_min_items,
            "declared_max_items": declared_max_items,
            "enum_values": _join(enum_values, separator=", "),
            "declared_pattern": pattern,
            "required_status": "REQUIRED" if required_values == {True} else "OPTIONAL" if required_values == {False} else "MIXED" if required_values else "UNDECLARED",
            "nullable_status": "NULLABLE" if nullable_values == {True} else "NON_NULL" if nullable_values == {False} else "MIXED" if nullable_values else "UNDECLARED",
            "data_domain": data_domain,
            "data_domain_status": data_domain_status,
            "data_domain_reason": domain_reason,
            "domain_confidence": domain_confidence,
            "observed_max_length": observed_max,
            "observed_min_length": observed_min,
            "observed_p95_length": observed_p95,
            "observed_p99_length": observed_p99,
            "observed_data_formats": _join(observed_formats),
            "observed_numeric_precision": max(observed_precisions, default=None),
            "observed_numeric_scale": max(observed_scales, default=None),
            "example_observation_count": max(example_observations, default=0),
            "example_document_count": observed_document_count,
            "example_document_coverage": observed_document_coverage,
            "example_null_observation_count": int(max(example_null_observations, default=0)),
            "order_observation_status": (
                "EXACT_PATH_OBSERVED_IN_IMPORTED_ORDERS" if observed_document_count
                else "NO_EXACT_IMPORTED_ORDER_OBSERVATION"
            ),
            "type_length_status": status,
            "suggested_data_type": suggested_type,
            "suggested_max_length": suggested_max,
            "suggested_length_basis": suggestion_basis,
            "type_length_suggestion_reason": reason,
            "type_length_evidence": evidence,
            "type_evidence_scope": strongest_scope[0],
            "type_confidence": type_confidence,
            "type_evidence_authorities": _join(evidence_authorities),
            "type_evidence_source_count": len(evidence_authorities),
            "type_evidence_assertions": _join(evidence_assertions),
            "codegen_contract_alignment": codegen_contract_alignments,
            "codegen_contract_evidence": codegen_contract_evidence,
        }


EXPORT_COLUMNS = [
    {"key": "field_name", "label": "Mező neve", "group": "Mező", "default": True, "width": 24},
    {"key": "field_semantic_class", "label": "Mező szemantikai osztály", "group": "Mező", "default": True, "width": 30},
    {"key": "lineage_eligibility", "label": "Lineage jogosultság", "group": "Mező", "default": False, "width": 30},
    {"key": "normalized_field", "label": "Normalizált mező", "group": "Mező", "default": False, "width": 24},
    {"key": "field_identity", "label": "Egyértelmű mezőidentitás", "group": "Mező", "default": True, "width": 34},
    {"key": "normalized_identity", "label": "Normalizált identitás", "group": "Mező", "default": False, "width": 34},
    {"key": "field_type", "label": "Nyers típusjelölés", "group": "Mező", "default": False, "width": 20},
    {"key": "object_name", "label": "Objektum / DTO", "group": "Mező", "default": True, "width": 26},
    {"key": "claim_id", "label": "Truth claim ID", "group": "Evidence", "default": False, "width": 30},
    {"key": "canonical_context_id", "label": "Kanonikus kontextus ID", "group": "Evidence", "default": False, "width": 30},
    {"key": "conflict_set_id", "label": "Conflict set ID", "group": "Evidence", "default": False, "width": 30},
    {"key": "evidence_fact_count", "label": "Strukturált fact darab", "group": "Evidence", "default": False, "width": 20},
    {"key": "truth_status", "label": "Truth convergence státusz", "group": "Igazságkonvergencia", "default": True, "width": 34},
    {"key": "truth_confidence", "label": "Truth confidence", "group": "Igazságkonvergencia", "default": True, "width": 18},
    {"key": "truth_evidence_families", "label": "Bizonyítékcsaládok", "group": "Igazságkonvergencia", "default": True, "width": 42},
    {"key": "truth_evidence_family_count", "label": "Bizonyítékcsaládok száma", "group": "Igazságkonvergencia", "default": False, "width": 22},
    {"key": "truth_assertion", "label": "Összevont igazságállítás", "group": "Igazságkonvergencia", "default": True, "width": 58},
    {"key": "truth_conflicts", "label": "Igazságütközések", "group": "Igazságkonvergencia", "default": True, "width": 42},
    {"key": "truth_gaps", "label": "Bizonyítékhiányok", "group": "Igazságkonvergencia", "default": True, "width": 42},
    {"key": "truth_required_action", "label": "Szükséges bizonyítási lépés", "group": "Igazságkonvergencia", "default": True, "width": 58},
    {"key": "truth_scope", "label": "Igazság hatóköre", "group": "Igazságkonvergencia", "default": False, "width": 48},
    {"key": "evidence_reliability_score", "label": "Evidence megbízhatóság", "group": "Minőségi kapu", "default": True, "width": 23},
    {"key": "quality_gate_status", "label": "Minőségi kapu státusz", "group": "Minőségi kapu", "default": True, "width": 40},
    {"key": "quality_priority", "label": "Javítási prioritás", "group": "Minőségi kapu", "default": True, "width": 18},
    {"key": "source_quality_score", "label": "Forrásminőség", "group": "Minőségi kapu", "default": True, "width": 18},
    {"key": "data_quality_score", "label": "Adatminőség", "group": "Minőségi kapu", "default": True, "width": 18},
    {"key": "type_quality_score", "label": "Típusminőség", "group": "Minőségi kapu", "default": False, "width": 18},
    {"key": "domain_quality_score", "label": "Tartományminőség", "group": "Minőségi kapu", "default": False, "width": 20},
    {"key": "system_impact_quality_score", "label": "Rendszerhatás-minőség", "group": "Minőségi kapu", "default": False, "width": 23},
    {"key": "runtime_corroboration_score", "label": "Orderminta-megerősítés", "group": "Minőségi kapu", "default": False, "width": 24},
    {"key": "evidence_diversity_score", "label": "Evidence-diverzitás", "group": "Minőségi kapu", "default": False, "width": 20},
    {"key": "quality_failure_modes", "label": "Minőségi hibamódok", "group": "Minőségi kapu", "default": True, "width": 36},
    {"key": "quality_required_action", "label": "Prioritásos javítási lépés", "group": "Minőségi kapu", "default": True, "width": 60},
    {"key": "quality_dimension_scores", "label": "Dimenziónkénti pontszám", "group": "Minőségi kapu", "default": False, "width": 54},
    {"key": "quality_score_scope", "label": "Minőségi pontszám hatóköre", "group": "Minőségi kapu", "default": False, "width": 52},
    {"key": "type_evidence_scope", "label": "Típus-evidence hatóköre", "group": "Adattípus és hossz", "default": True, "width": 25},
    {"key": "type_evidence_authorities", "label": "Típusbizonyíték forrásai", "group": "Adattípus és hossz", "default": True, "width": 38},
    {"key": "type_evidence_source_count", "label": "Típusforrások száma", "group": "Adattípus és hossz", "default": False, "width": 19},
    {"key": "type_evidence_assertions", "label": "Forrásonkénti típusállítás", "group": "Adattípus és hossz", "default": False, "width": 48},
    {"key": "type_confidence", "label": "Típus-confidence", "group": "Adattípus és hossz", "default": True, "width": 17},
    {"key": "detected_data_type", "label": "Felfedezett adattípus", "group": "Adattípus és hossz", "default": True, "width": 21},
    {"key": "type_resolution_status", "label": "Típusfeloldási státusz", "group": "Adattípus és hossz", "default": True, "width": 31},
    {"key": "data_type_candidates", "label": "Típusjelöltek", "group": "Adattípus és hossz", "default": False, "width": 28},
    {"key": "sample_contract_conformance_status", "label": "Minta–szerződés konformitás", "group": "Adattípus és hossz", "default": True, "width": 34},
    {"key": "sample_contract_nonconforming_types", "label": "Nem konform megfigyelt típusok", "group": "Adattípus és hossz", "default": True, "width": 31},
    {"key": "native_type_declarations", "label": "Nyers típusdeklarációk", "group": "Adattípus és hossz", "default": False, "width": 30},
    {"key": "data_type_format", "label": "Formátum", "group": "Adattípus és hossz", "default": True, "width": 17},
    {"key": "data_format_candidates", "label": "Formátumjelöltek", "group": "Adattípus és hossz", "default": False, "width": 24},
    {"key": "declared_min_length", "label": "Deklarált min. hossz", "group": "Adattípus és hossz", "default": False, "width": 18},
    {"key": "declared_max_length", "label": "Deklarált max. hossz", "group": "Adattípus és hossz", "default": True, "width": 18},
    {"key": "declared_min_length_candidates", "label": "Min. hossz jelöltek", "group": "Adattípus és hossz", "default": False, "width": 22},
    {"key": "declared_max_length_candidates", "label": "Max. hossz jelöltek", "group": "Adattípus és hossz", "default": False, "width": 22},
    {"key": "current_data_length", "label": "Jelenlegi adathossz", "group": "Adattípus és hossz", "default": True, "width": 29},
    {"key": "current_data_length_status", "label": "Jelenlegi hossz státusza", "group": "Adattípus és hossz", "default": True, "width": 29},
    {"key": "declared_minimum", "label": "Deklarált minimum", "group": "Adattartomány", "default": True, "width": 18},
    {"key": "declared_maximum", "label": "Deklarált maximum", "group": "Adattartomány", "default": True, "width": 18},
    {"key": "declared_min_items", "label": "Min. elemszám", "group": "Adattartomány", "default": False, "width": 16},
    {"key": "declared_max_items", "label": "Max. elemszám", "group": "Adattartomány", "default": False, "width": 16},
    {"key": "enum_values", "label": "Enum értékkészlet", "group": "Adattartomány", "default": True, "width": 34},
    {"key": "declared_pattern", "label": "Deklarált minta", "group": "Adattartomány", "default": False, "width": 34},
    {"key": "required_status", "label": "Kötelezőség", "group": "Adattartomány", "default": True, "width": 17},
    {"key": "nullable_status", "label": "Null érték", "group": "Adattartomány", "default": True, "width": 17},
    {"key": "data_domain", "label": "Feloldott adattartomány", "group": "Adattartomány", "default": True, "width": 36},
    {"key": "data_domain_status", "label": "Adattartomány státusz", "group": "Adattartomány", "default": True, "width": 30},
    {"key": "data_domain_reason", "label": "Adattartomány indoka", "group": "Adattartomány", "default": False, "width": 40},
    {"key": "domain_confidence", "label": "Tartomány-confidence", "group": "Adattartomány", "default": True, "width": 20},
    {"key": "observed_max_length", "label": "Megfigyelt max. hossz", "group": "Adattípus és hossz", "default": True, "width": 19},
    {"key": "observed_min_length", "label": "Megfigyelt min. hossz", "group": "Adattípus és hossz", "default": False, "width": 19},
    {"key": "observed_p95_length", "label": "Megfigyelt P95 hossz", "group": "Adattípus és hossz", "default": False, "width": 19},
    {"key": "observed_p99_length", "label": "Megfigyelt P99 hossz", "group": "Adattípus és hossz", "default": True, "width": 19},
    {"key": "observed_data_formats", "label": "Megfigyelt formátum", "group": "Adattípus és hossz", "default": False, "width": 20},
    {"key": "observed_numeric_precision", "label": "Megfigyelt pontosság", "group": "Adattípus és hossz", "default": False, "width": 20},
    {"key": "observed_numeric_scale", "label": "Megfigyelt skála", "group": "Adattípus és hossz", "default": False, "width": 18},
    {"key": "example_observation_count", "label": "Order-megfigyelések", "group": "Adattípus és hossz", "default": False, "width": 19},
    {"key": "example_document_count", "label": "Orderminták száma", "group": "Adattípus és hossz", "default": False, "width": 18},
    {"key": "example_document_coverage", "label": "Orderminta-lefedettség", "group": "Adattípus és hossz", "default": False, "width": 22},
    {"key": "example_null_observation_count", "label": "Null ordermegfigyelések", "group": "Adattípus és hossz", "default": False, "width": 22},
    {"key": "order_observation_status", "label": "Order evidence státusz", "group": "Adattípus és hossz", "default": False, "width": 36},
    {"key": "type_length_status", "label": "Típus/hossz státusz", "group": "Adattípus és hossz", "default": True, "width": 27},
    {"key": "suggested_data_type", "label": "Javasolt adattípus", "group": "Adattípus és hossz", "default": True, "width": 20},
    {"key": "suggested_max_length", "label": "Javasolt max. hossz", "group": "Adattípus és hossz", "default": True, "width": 19},
    {"key": "suggested_length_basis", "label": "Hosszjavaslat alapja", "group": "Adattípus és hossz", "default": True, "width": 42},
    {"key": "codegen_contract_alignment", "label": "Codegen–Swagger illeszkedés", "group": "Adattípus és hossz", "default": True, "width": 40},
    {"key": "codegen_contract_evidence", "label": "Codegen szerződés-evidence", "group": "Adattípus és hossz", "default": False, "width": 58},
    {"key": "type_length_suggestion_reason", "label": "Javaslat indoka", "group": "Adattípus és hossz", "default": True, "width": 38},
    {"key": "type_length_evidence", "label": "Típus/hossz evidence", "group": "Adattípus és hossz", "default": False, "width": 42},
    {"key": "mapping_source", "label": "Mapping forrásmező", "group": "Mapping és áramlás", "default": True, "width": 23},
    {"key": "mapping_target", "label": "Mapping célmező", "group": "Mapping és áramlás", "default": True, "width": 23},
    {"key": "transformation", "label": "Transzformáció", "group": "Mapping és áramlás", "default": False, "width": 28},
    {"key": "direction", "label": "Irány", "group": "Mapping és áramlás", "default": False, "width": 18},
    {"key": "flow_role", "label": "Flow szerep", "group": "Mapping és áramlás", "default": True, "width": 24},
    {"key": "system_role", "label": "Rendszer-relevancia", "group": "Mapping és áramlás", "default": False, "width": 26},
    {"key": "origin_system", "label": "Origin rendszer", "group": "Mapping és áramlás", "default": True, "width": 25},
    {"key": "origin_basis", "label": "Origin bizonyíték", "group": "Mapping és áramlás", "default": False, "width": 23},
    {"key": "origin_step", "label": "Origin step", "group": "Mapping és áramlás", "default": False, "width": 26},
    {"key": "origin_cardinality", "label": "Origin kardinalitás", "group": "Adatgazda", "default": True, "width": 36},
    {"key": "origin_variant_count", "label": "Bizonyított originváltozatok", "group": "Adatgazda", "default": False, "width": 23},
    {"key": "origin_variants", "label": "Kontextusfüggő originváltozatok", "group": "Adatgazda", "default": True, "width": 62},
    {"key": "data_owner_system", "label": "Technikai adatgazda", "group": "Adatgazda", "default": True, "width": 27},
    {"key": "data_owner_kind", "label": "Adatgazda jellege", "group": "Adatgazda", "default": True, "width": 26},
    {"key": "data_owner_status", "label": "Adatgazda státusz", "group": "Adatgazda", "default": True, "width": 34},
    {"key": "data_owner_role", "label": "Adatgazda forrásszerep", "group": "Adatgazda", "default": False, "width": 32},
    {"key": "data_owner_evidence_type", "label": "Adatgazda evidence típusa", "group": "Adatgazda", "default": False, "width": 34},
    {"key": "data_owner_evidence_path", "label": "Adatgazda evidence útvonala", "group": "Adatgazda", "default": False, "width": 42},
    {"key": "source_resolution_status", "label": "Forrásfeloldási státusz", "group": "Forrásfeloldás", "default": True, "width": 29},
    {"key": "source_evidence_grade", "label": "Forrás-evidence grade", "group": "Forrásfeloldás", "default": True, "width": 22},
    {"key": "source_confidence", "label": "Forrás-confidence", "group": "Forrásfeloldás", "default": True, "width": 18},
    {"key": "source_resolution_reason", "label": "Forrásfeloldás indoka", "group": "Forrásfeloldás", "default": True, "width": 38},
    {"key": "source_provenance_candidate_systems", "label": "Provenance-rendszerjelöltek", "group": "Forrásfeloldás", "default": True, "width": 38},
    {"key": "source_provenance_candidate_basis", "label": "Provenance-jelöltek alapja", "group": "Forrásfeloldás", "default": False, "width": 58},
    {"key": "source_chain", "label": "Rendezett forráslánc", "group": "Forrásfeloldás", "default": True, "width": 42},
    {"key": "conditional_origin_status", "label": "Feltételes origin státusz", "group": "Forrásfeloldás", "default": False, "width": 38},
    {"key": "conditional_fallback_kind", "label": "Fallback létrehozási mód", "group": "Forrásfeloldás", "default": False, "width": 30},
    {"key": "conditional_fallback_evidence", "label": "Fallback evidence", "group": "Forrásfeloldás", "default": False, "width": 58},
    {"key": "source_candidate_count", "label": "Forrásjelöltek száma", "group": "Forrásfeloldás", "default": False, "width": 18},
    {"key": "source_supporting_fact_count", "label": "Forrást támogató tények", "group": "Forrásfeloldás", "default": False, "width": 23},
    {"key": "source_evidence_family_count", "label": "Forrás-evidence családok", "group": "Forrásfeloldás", "default": False, "width": 24},
    {"key": "source_evidence_path_count", "label": "Független evidence útvonalak", "group": "Forrásfeloldás", "default": False, "width": 26},
    {"key": "source_evidence_families", "label": "Forrás-evidence családlista", "group": "Forrásfeloldás", "default": False, "width": 38},
    {"key": "source_conflicts", "label": "Forrásütközés", "group": "Forrásfeloldás", "default": False, "width": 38},
    {"key": "target_system", "label": "Aktuális célrendszer", "group": "Mapping és áramlás", "default": True, "width": 25},
    {"key": "destination_systems", "label": "Összes célrendszer", "group": "Mapping és áramlás", "default": False, "width": 30},
    {"key": "transformed_before_response", "label": "Válasz előtt transzformált", "group": "Mapping és áramlás", "default": True, "width": 25},
    {"key": "system", "label": "Munkalap rendszere", "group": "Mapping és áramlás", "default": False, "width": 25},
    {"key": "source_systems", "label": "Összes forrásrendszer", "group": "Mapping és áramlás", "default": True, "width": 30},
    {"key": "affected_systems", "label": "Érintett rendszerek", "group": "Rendszerhatás", "default": True, "width": 38},
    {"key": "affected_system_count", "label": "Érintett rendszerek száma", "group": "Rendszerhatás", "default": True, "width": 22},
    {"key": "affected_system_roles", "label": "Rendszerszerepek", "group": "Rendszerhatás", "default": True, "width": 46},
    {"key": "system_impact_chain", "label": "Rendszerhatás lánca", "group": "Rendszerhatás", "default": True, "width": 52},
    {"key": "system_impact_status", "label": "Rendszerhatás státusz", "group": "Rendszerhatás", "default": True, "width": 36},
    {"key": "unresolved_system_identities", "label": "Feloldatlan rendszerazonosság", "group": "Rendszerhatás", "default": False, "width": 38},
    {"key": "source_role", "label": "Forrás szerepe", "group": "Mapping és áramlás", "default": True, "width": 26},
    {"key": "source_stage", "label": "Forrás / dúsítási fázis", "group": "Mapping és áramlás", "default": True, "width": 28},
    {"key": "source_evidence_type", "label": "Forrásbizonyíték típusa", "group": "Evidence", "default": False, "width": 25},
    {"key": "source_evidence_path", "label": "Forrásbizonyíték útvonala", "group": "Evidence", "default": False, "width": 38},
    {"key": "coverage_status", "label": "Lefedettségi státusz", "group": "Evidence", "default": True, "width": 24},
    {"key": "order_category", "label": "Order category", "group": "Folyamat", "default": True, "width": 24},
    {"key": "step_sequence", "label": "Step sorrend", "group": "Folyamat", "default": True, "width": 14},
    {"key": "step_name", "label": "Step", "group": "Folyamat", "default": True, "width": 28},
    {"key": "milestone", "label": "Milestone", "group": "Folyamat", "default": True, "width": 28},
    {"key": "process_scope_status", "label": "Folyamatkötés státusza", "group": "Folyamat", "default": True, "width": 34},
    {"key": "process_binding_candidate_count", "label": "Folyamatkötés-jelöltek", "group": "Folyamat", "default": False, "width": 20},
    {"key": "identity_scoped_step_name", "label": "Identity-szintű step", "group": "Folyamat", "default": True, "width": 34},
    {"key": "identity_scoped_milestone", "label": "Identity-szintű milestone", "group": "Folyamat", "default": False, "width": 30},
    {"key": "identity_scoped_endpoint_method", "label": "Identity-szintű HTTP method", "group": "Rendszer és API", "default": False, "width": 20},
    {"key": "identity_scoped_endpoint_path", "label": "Identity-szintű endpoint", "group": "Rendszer és API", "default": True, "width": 38},
    {"key": "identity_scoped_systems", "label": "Identity-szintű rendszerek", "group": "Rendszerhatás", "default": True, "width": 34},
    {"key": "identity_scoped_target_systems", "label": "Identity-szintű célrendszerek", "group": "Rendszerhatás", "default": False, "width": 34},
    {"key": "is_milestone", "label": "Milestone?", "group": "Folyamat", "default": False, "width": 13},
    {"key": "path_kind", "label": "Folyamatág", "group": "Folyamat", "default": False, "width": 14},
    {"key": "bpmn_kind", "label": "BPMN elem", "group": "Folyamat", "default": False, "width": 18},
    {"key": "integration", "label": "Integráció", "group": "Rendszer és API", "default": True, "width": 25},
    {"key": "component", "label": "Komponens", "group": "Rendszer és API", "default": False, "width": 24},
    {"key": "endpoint_method", "label": "HTTP method", "group": "Rendszer és API", "default": True, "width": 14},
    {"key": "endpoint_path", "label": "Endpoint path", "group": "Rendszer és API", "default": True, "width": 34},
    {"key": "endpoint_base_url", "label": "Endpoint base URL", "group": "Rendszer és API", "default": False, "width": 42},
    {"key": "request_dto", "label": "Request DTO", "group": "Rendszer és API", "default": False, "width": 28},
    {"key": "response_dto", "label": "Response DTO", "group": "Rendszer és API", "default": False, "width": 28},
    {"key": "repo", "label": "Repository", "group": "Evidence", "default": False, "width": 24},
    {"key": "file", "label": "Forrásfájl", "group": "Evidence", "default": False, "width": 34},
    {"key": "line", "label": "Sor", "group": "Evidence", "default": False, "width": 10},
    {"key": "confidence", "label": "Confidence", "group": "Evidence", "default": True, "width": 13},
    {"key": "trust_tier", "label": "Trust tier", "group": "Evidence", "default": False, "width": 12},
    {"key": "source_type", "label": "Forrástípus", "group": "Evidence", "default": False, "width": 18},
    {"key": "evidence", "label": "Evidence", "group": "Evidence", "default": False, "width": 36},
    {"key": "evidence_count", "label": "Evidence darab", "group": "Evidence", "default": False, "width": 15},
    {"key": "snapshot_generated_at", "label": "Snapshot időpont", "group": "Evidence", "default": False, "width": 23},
]

_COLUMN_PURPOSES = {
    "field_name": "Az ember által olvasható mező- vagy JSON-path nevet mutatja, ahogyan az aktuális evidence-ben megjelent.",
    "field_semantic_class": "Megkülönbözteti a fogadott, küldött, mappingelt és egyéb bizonyított mezőszerepeket.",
    "lineage_eligibility": "Jelzi, hogy a sor megfelelt-e a produkciós, evidence-alapú lineage felvételi szabályainak.",
    "normalized_field": "A mező levélnevének keresésre és összehasonlításra használt normalizált alakja.",
    "field_identity": "A DTO- vagy JSON-path szintű, határolókat megőrző azonosító; ez védi ki az azonos nevű mezők összemosását.",
    "normalized_identity": "A teljes mezőidentitás determinisztikusan normalizált, technikai összehasonlító kulcsa.",
    "field_type": "A scannerből közvetlenül érkező, még nem harmonizált Java/OpenAPI típusjelölés.",
    "object_name": "A mezőt hordozó objektum, DTO vagy mapping-oldali objektum neve.",
    "claim_id": "A fail-closed truth-resolution eredmény determinisztikus, snapshoton belül stabil azonosítója.",
    "canonical_context_id": "Az objektumot, teljes pathot, mapping oldalt, folyamatot, operationt és irányt együtt azonosító stabil kontextuskulcs.",
    "conflict_set_id": "Az egyenrangú, egymásnak ellentmondó bizonyítékok stabil csoportazonosítója; konfliktus nélkül üres.",
    "evidence_fact_count": "A truth claimhez kapcsolt, külön strukturált és relatív forrásútvonallal rendelkező evidence factek száma.",
    "truth_status": "Az origin, technikai adatgazda, típus, tartomány és rendszerhatás közös, fail-closed konvergenciaeredménye.",
    "truth_confidence": "Az összevont igazságállítás leggyengébb bizonyított láncszemének számszerű bizalmi szintje; rés vagy konfliktus esetén nulla.",
    "truth_evidence_families": "Felsorolja az egymástól elkülönített OpenAPI-, Java-, orderminta-, origin-lineage- és rendszerhatás-bizonyítékcsaládokat.",
    "truth_evidence_family_count": "Megadja, hány külön bizonyítékcsalád járult hozzá az aktuális, mezőszintű igazságállításhoz.",
    "truth_assertion": "Egyetlen auditálható mondatban összekapcsolja a feloldott origint, technikai adatgazdát, típust, tartományt és érintett rendszereket.",
    "truth_conflicts": "Veszteségmentesen felsorolja a forrás-, típus- vagy tartományütközéseket; üres érték nem jelenti automatikusan a teljes bizonyítottságot.",
    "truth_gaps": "Pontosan megnevezi, mely igazságdimenzióhoz hiányzik még deklaráció, forrásevidence, adatgazda vagy rendszerhatás-bizonyíték.",
    "truth_required_action": "Konkrét következő bizonyítási lépést ad minden megmaradt konfliktushoz vagy evidence-réshez, találgatás nélkül.",
    "truth_scope": "Rögzíti, hogy a megállapítás a jelenlegi statikus kód-, BPMN-, Swagger- és mintasnapshotra érvényes, nem teljes runtime bizonyosság.",
    "evidence_reliability_score": "0–100 közötti, kemény konfliktus- és hiánykapukkal korlátozott összesített evidence-megbízhatóság. Erős dimenzió nem kompenzálhat ismeretlen origint vagy szerződésütközést.",
    "quality_gate_status": "A legkritikusabb bizonyítási állapotot jelzi; a BLOCKED státuszok lezárt adatdefinícióként való felhasználást tiltanak.",
    "quality_priority": "Determinista javítási sorrend: P0 konfliktus, P1 provenance/rendszerhatás, P2 típus, P3 domain, P4 mintamegerősítés, P5 kontrollált állapot.",
    "source_quality_score": "A forrásfeloldás confidence-e, külön evidence-családjai és független evidence-útvonalai alapján számított 0–100 pont; feloldatlan vagy ütköző origin esetén nulla.",
    "data_quality_score": "A típus-, tartomány- és egzakt orderminta-megerősítés súlyozott 0–100 pontja; statikus evidence-minőség, nem production DQ SLA.",
    "type_quality_score": "A típusfeloldás erőssége és a független típusbizonyíték-családok alapján számított pontszám.",
    "domain_quality_score": "A deklarált vagy bizonyított adattartomány evidence-erőssége; pusztán megfigyelt határ csak korlátozott pontot kaphat.",
    "system_impact_quality_score": "A rendszerhatási lánc bizonyítottsága; teljes snapshot-lefedettség 100, részleges vagy feloldatlan lánc ennél kevesebb.",
    "runtime_corroboration_score": "Az egzakt mezőpath-hoz kötött importált orderdokumentumok lefedettsége 0–100 skálán, nyers értékek exportálása nélkül.",
    "evidence_diversity_score": "Az egymástól elkülönített szerződéses, implementációs, lineage-, rendszerhatás- és mintabizonyíték-családok diverzitása.",
    "quality_failure_modes": "A pontszám mögött álló kritikus hibamódokat sorolja fel, hogy az átlag ne rejtse el a gyenge dimenziót.",
    "quality_required_action": "A legmagasabb prioritású, konkrét következő bizonyítási lépés; a rendszer nem javítja felül automatikusan a forrásokat.",
    "quality_dimension_scores": "Egy sorban, külön-külön mutatja a source, type, domain, system-impact, evidence-diversity és runtime-corroboration pontokat.",
    "quality_score_scope": "Kifejezetten rögzíti, hogy a pontszám döntéstámogató statikus evidence-index, nem valós idejű adatminőségi SLA.",
    "type_evidence_scope": "Megnevezi a legerősebb illesztési szintet, amelyen a típus bizonyítható volt.",
    "type_evidence_authorities": "Megnevezi azokat a szerződéses, implementációs vagy megfigyelési forráscsaládokat, amelyek ténylegesen részt vettek a típusfeloldásban.",
    "type_evidence_source_count": "Megadja a típusmegállapításhoz felhasznált külön bizonyítékforrás-családok számát, a duplikált hivatkozások felduzzasztása nélkül.",
    "type_evidence_assertions": "Forráscsaládonként mutatja a deklarált vagy megfigyelt típusállítást, hogy a konszenzus és az eltérés közvetlenül auditálható legyen.",
    "type_confidence": "A típusfeloldás evidence-erősségét 0 és 1 közötti értékkel fejezi ki.",
    "detected_data_type": "A jelenlegi OpenAPI-, Java- és value-free order evidence-ből feloldott logikai adattípus.",
    "type_resolution_status": "Elmondja, hogy a típus egyértelmű, csak megfigyelt, ütköző vagy feloldatlan.",
    "data_type_candidates": "Felsorolja az összes eltérő logikai típusjelöltet, ha nincs egyetlen veszteségmentes feloldás.",
    "sample_contract_conformance_status": "Külön jelzi, hogy az OpenAPI/Java szerződéshez kötött minták megfigyelt típusai konformak-e. A hibás példa nem írhatja felül a szerződéses típust.",
    "sample_contract_nonconforming_types": "Felsorolja kizárólag azokat a mintából megfigyelt típusokat, amelyek egyik authoritative szerződéses típussal sem kompatibilisek.",
    "native_type_declarations": "Megőrzi az eredeti források nyers típusdeklarációit audit és hibakeresés céljára.",
    "data_type_format": "A típushoz tartozó feloldott formátumot mutatja, például uuid, date vagy date-time.",
    "data_format_candidates": "Az összes deklarált vagy megfigyelt formátumjelöltet mutatja konfliktusvizsgálathoz.",
    "declared_min_length": "A mező egyértelműen deklarált minimális karakterhossza.",
    "declared_max_length": "A mező egyértelműen deklarált maximális karakterhossza.",
    "declared_min_length_candidates": "Az eltérő forrásokból származó minimálishossz-jelöltek veszteségmentes listája.",
    "declared_max_length_candidates": "Az eltérő forrásokból származó maximálishossz-jelöltek veszteségmentes listája.",
    "current_data_length": "A jelenlegi szerződésből tényszerűen következő karakter- vagy elemszám-tartomány. A deklarálatlan felső korlátot nem helyettesíti kitalált számmal, hanem explicit unbounded státuszt ad.",
    "current_data_length_status": "Megkülönbözteti a deklarált felső korlátot, a szerződés szerint korlátlan szöveget vagy kollekciót, a típusra nem alkalmazható hosszt és a feloldatlan állapotot.",
    "declared_minimum": "A numerikus mező deklarált alsó értékhatára, ha pontosan feloldható.",
    "declared_maximum": "A numerikus mező deklarált felső értékhatára, ha pontosan feloldható.",
    "declared_min_items": "Tömb vagy kollekció deklarált minimális elemszáma.",
    "declared_max_items": "Tömb vagy kollekció deklarált maximális elemszáma.",
    "enum_values": "A szerződésben megengedett enumértékek teljes, normalizált készlete.",
    "declared_pattern": "A mezőre deklarált reguláris kifejezés vagy egyéb szövegminta.",
    "required_status": "Megmutatja, hogy a mező kötelező, opcionális, vegyesen deklarált vagy nincs deklarálva.",
    "nullable_status": "Megmutatja, hogy a mező elfogadhat-e null értéket az aktuális szerződések szerint.",
    "data_domain": "Az enum-, tartomány-, minta-, hossz- vagy formátumevidence-ből feloldott adattartomány.",
    "data_domain_status": "Minősíti az adattartomány feloldását: deklarált, megfigyelt, ütköző vagy evidence-hiányos.",
    "data_domain_reason": "Közérthetően leírja, milyen bizonyíték vagy hiány indokolja az adattartomány státuszát.",
    "domain_confidence": "Az adattartomány feloldásának evidence-erősségét 0 és 1 között adja meg.",
    "observed_max_length": "A betöltött, value-free példaorderekben mért legnagyobb karakterhossz; nem deklarált korlát.",
    "observed_min_length": "A betöltött példaorderekben mért legkisebb karakterhossz. Megfigyelés, ezért önmagában nem írja át a szerződéses minimumot.",
    "observed_p95_length": "A value-free orderprofil karakterhosszainak nearest-rank P95 értéke. Kapacitástervezési jelzés, nem szerződéses korlát.",
    "observed_p99_length": "A value-free orderprofil karakterhosszainak nearest-rank P99 értéke. A javaslat ezt headroommal és a tényleges max értékkel együtt használja.",
    "observed_data_formats": "A példaorderekből bizonyítható formátumokat sorolja, nyers értékek átadása nélkül.",
    "observed_numeric_precision": "A példákban megfigyelt legnagyobb numerikus pontosságot mutatja.",
    "observed_numeric_scale": "A példákban megfigyelt legnagyobb tizedes skálát mutatja.",
    "example_observation_count": "A típus- és hosszprofilhoz felhasznált mezőelőfordulások száma.",
    "example_document_count": "Az adott profilhoz hozzájáruló külön példaorder-dokumentumok száma.",
    "example_document_coverage": "Megmutatja, hogy a betöltött orderdokumentumok mekkora hányadában szerepelt az egzakt mezőpath. Ez megfigyelési lefedettség, nem kötelezőségi vagy gyakorisági szerződés, ezért az OpenAPI required jelzést nem írja felül.",
    "example_null_observation_count": "Az egzakt mezőpath null értékű előfordulásainak száma az importált orderekben. A számláló valós megfigyelést bizonyít, de a nullable szerződést csak deklaráció erősítheti meg.",
    "order_observation_status": "Jelzi, hogy az adott mezőidentitáshoz talált-e a rendszer egzakt strukturális ordermegfigyelést. Suffix- vagy névazonosság alapján nem kapcsol orderadatot idegen DTO-hoz, így a hiány látható marad.",
    "type_length_status": "Összefoglalja, hogy a típus és hossz konzisztens, kockázatos, ütköző vagy hiányos.",
    "suggested_data_type": "Külön javaslatként mutatja a biztonságosabb logikai típust; nem írja felül a felfedezett tényt.",
    "suggested_max_length": "Külön javaslatként mutatja a formátum-, enum- vagy megfigyelés-alapú maximális hosszt.",
    "suggested_length_basis": "Auditálhatóan megnevezi, hogy a javaslat deklarált szerződésből, formátumszabályból, P99+headroom megfigyelésből vagy felülvizsgálandó szemantikai heurisztikából származik.",
    "codegen_contract_alignment": "Jelzi, hogy a Maven által ténylegesen generált lokális inputSpec megegyezik-e az aktív Swaggerrel, verziódriftben van-e, vagy nincs aktív összevetési alap.",
    "codegen_contract_evidence": "A generált Java csomagot, lokális OpenAPI inputSpecet, sémát és mezőt összekötő visszakereshető Maven codegen bizonyíték.",
    "type_length_suggestion_reason": "Elmagyarázza, miért készült típus- vagy hosszjavaslat, illetve miért maradt feloldatlan.",
    "type_length_evidence": "Összegyűjti a feloldásban részt vevő OpenAPI-, Java- és megfigyelési evidence-hivatkozásokat.",
    "mapping_source": "A bizonyított transzformáció bemeneti mezőjét mutatja.",
    "mapping_target": "A bizonyított transzformáció kimeneti mezőjét mutatja.",
    "transformation": "A forrás- és célmező közötti konkrét mappinget egyetlen olvasható kapcsolatként jeleníti meg.",
    "direction": "A sor mozgási iránya: fogadás, küldés, endpoint-hívás vagy transzformáció.",
    "flow_role": "Az adott mezősor üzleti adatáramlási szerepét adja meg az originhez és célhoz viszonyítva.",
    "system_role": "A rendszerenkénti nézetben az adott rendszer konkrét origin-, cél-, transzformer- vagy touchpoint-szerepe.",
    "origin_system": "A legkorábbi, egyértelműen bizonyított technikai forrásrendszer; konfliktusnál nincs önkényes érték.",
    "origin_basis": "Röviden megnevezi azt az evidence-típust, amelyből az origin rendszer következik.",
    "origin_step": "A folyamat azon legkorábbi stepje vagy milestone-ja, ahol a bizonyított forrás belép.",
    "origin_cardinality": "Megmutatja, hogy egyetlen bizonyított origin, több külön futási kontextusban bizonyított originváltozat vagy fail-closed evidence-hiány áll fenn.",
    "origin_variant_count": "A külön, egzakt szerződéses és mappingútvonallal bizonyított kontextusfüggő originrendszerek száma; nem duplikált evidence-darabszám.",
    "origin_variants": "Rendszerenként felsorolja a kontextusfüggő origin és annak konkrét Maven/OpenAPI/mapping bizonyítási útvonalát. Ez bizonyított variancia, nem feloldatlan ambiguity.",
    "data_owner_system": "A technikai provenance alapján bizonyított adatgazda-rendszer; nem szervezeti governance owner.",
    "data_owner_kind": "Megkülönbözteti a bejövő payload-, response-, enrichment- és mappingláncon örökölt technikai eredetet.",
    "data_owner_status": "Jelzi, hogy az adatgazda bizonyított, mappingláncon bizonyított vagy evidence-hiány miatt nem választható ki.",
    "data_owner_role": "A kiválasztott technikai adatgazda pontos forrásszerepe.",
    "data_owner_evidence_type": "Az adatgazda-megállapítást alátámasztó evidence kategóriája.",
    "data_owner_evidence_path": "Az adatgazda-megállapítást visszakereshetővé tevő fájl-, OpenAPI- és operation-hivatkozás.",
    "source_resolution_status": "A forrásfeloldás végállapota: egzakt, rendezett lánc, konfliktus vagy evidence-hiány.",
    "source_evidence_grade": "A forrásevidence összesített HIGH, MEDIUM, LOW, CONFLICT vagy GAP minősítése.",
    "source_confidence": "A kiválasztott elsődleges forrásevidence számszerű bizalmi szintje 0 és 1 között.",
    "source_resolution_reason": "Közérthetően indokolja a kiválasztott origint vagy azt, miért nem választható ki origin.",
    "source_provenance_candidate_systems": "Fail-closed originhiánynál felsorolja az egzakt mezőhöz kötött kód- vagy mappingrendszereket jelöltként, de egyiket sem nevezi ki bizonyíték nélkül originnek.",
    "source_provenance_candidate_basis": "Megmutatja, milyen transzformációs vagy mező-touchpoint evidence miatt szerepel egy rendszer provenance-jelöltként; ez nem originállítás.",
    "source_chain": "Sorrendben mutatja az eredeti forrást és a későbbi response-, enrichment- vagy mappingforrásokat.",
    "conditional_origin_status": "Jelzi, ha az elsődleges upstream érték mellett a kód csak egy feltételes ágban hoz létre belső fallback értéket. A fallback nem írhatja felül az elsődleges origint.",
    "conditional_fallback_kind": "A feltételes fallback létrehozási szemantikája, például generált UUID vagy literál; ez külön lifecycle-ág, nem második publikált origin.",
    "conditional_fallback_evidence": "Az egzakt Java fájl- és sorhivatkozás, amely a feltételes belső fallback ágat bizonyítja.",
    "source_candidate_count": "A mezőhöz talált, deduplikált forrás-evidence jelöltek száma.",
    "source_supporting_fact_count": "A kiválasztott origin rendszert támogató deduplikált forrástények száma; a duplikált sorok nem növelik.",
    "source_evidence_family_count": "A kiválasztott origint támogató külön bizonyítékcsaládok száma.",
    "source_evidence_path_count": "Az origint támogató külön fájl-, operation- vagy mapping-útvonalak száma.",
    "source_evidence_families": "Az origint támogató forrásbizonyíték-családok auditálható listája.",
    "source_conflicts": "Veszteségmentesen felsorolja az azonos legkorábbi fázisban ütköző forrásjelölteket.",
    "target_system": "Az adott evidence-sor közvetlen célrendszere, ha küldés vagy egyértelmű adapter-repositoryhoz kötött mapping target bizonyítja.",
    "destination_systems": "A mező teljes életciklusában bizonyított összes közvetlen célrendszert sorolja.",
    "transformed_before_response": "Jelzi, van-e ugyanabban a stepben fogadás–transzformáció–küldés roundtrip evidence.",
    "system": "A rendszerenkénti Excel- vagy HTML-nézet aktuális rendszerét azonosítja.",
    "source_systems": "Az összes bizonyított közvetlen és dúsító forrásrendszert megőrzi, nem csak az első origint.",
    "affected_systems": "A jelenlegi snapshot szerint forrásként, célként, transzformerként vagy touchpointként érintett rendszerek.",
    "affected_system_count": "A bizonyítottan érintett, egyedi rendszerek száma.",
    "affected_system_roles": "Rendszerenként megadja a technikai adatgazda-, forrás-, cél- és transzformer-szerepeket.",
    "system_impact_chain": "Olvasható láncként rendezi az érintett rendszereket, szerepeiket és folyamati fázisaikat.",
    "system_impact_status": "Jelzi, hogy a rendszerhatás teljes-e az aktuális evidence szerint vagy maradt feloldatlan rendszerazonosság.",
    "unresolved_system_identities": "Felsorolja a katalógushoz egyértelműen nem köthető nyers rendszerneveket.",
    "source_role": "Az adott rendszermezőhöz tartozó részletes forrásszerepeket sorolja.",
    "source_stage": "A forrás vagy dúsítás folyamatbeli stepjeit és milestone-jait mutatja.",
    "source_evidence_type": "A mezőforrást alátámasztó OpenAPI-, Java-, mapping- vagy példa-evidence kategóriái.",
    "source_evidence_path": "A forrásbizonyíték pontos, visszakereshető fájl-, operation- és JSON-path hivatkozásai.",
    "coverage_status": "Megkülönbözteti a forrás-lineage-gel rendelkező és csak rendszerrelevancia-evidence-szel bíró sorokat.",
    "order_category": "Az a ProductOrder folyamatkategória, amelynek kontextusában a mező bizonyított.",
    "step_sequence": "A BPMN/kód-alapú folyamaton belüli rendezési sorszám vagy sorszámok.",
    "step_name": "Az alapbányászat által kapcsolt folyamatlépések listája. Újrahasznált kódevidence esetén ez jelölthalmaz lehet; döntéshez az identity-szintű step és a folyamatkötés státusza használandó.",
    "milestone": "Az alapbányászat által kapcsolt WSI vagy üzleti milestone-ok normalizált neve; a governált vizsgálat csak az identity-szintű milestone-t számolja.",
    "process_scope_status": "Megadja, hogy a kódbizonyíték egyetlen konkrét stephez kötött-e. Az AMBIGUOUS_REUSED_EVIDENCE_EXCLUDED státuszú, több stepre rávetített evidence nem növeli a vizsgálati expozíciót.",
    "process_binding_candidate_count": "Azonos mezőidentitású, fájl+sor+evidence aláíráshoz kapcsolt külön stepjelöltek száma az order categoryn belül.",
    "identity_scoped_step_name": "Csak az egyetlen konkrét stephez köthető, teljes mezőidentitással és kódevidence-szel igazolt folyamatlépés; bizonytalan rávetítés esetén üres.",
    "identity_scoped_milestone": "Csak az identity-szinten egyértelmű stepen bizonyított milestone; újrahasznált evidence esetén fail-closed módon üres.",
    "identity_scoped_endpoint_method": "Csak egyértelmű identity→step→code-truth kötésből származó HTTP metódus.",
    "identity_scoped_endpoint_path": "Csak egyértelmű identity→step→code-truth kötésből származó endpoint útvonal; közös mezőnév vagy újrahasznált mapper alapján nem töltődik ki.",
    "identity_scoped_systems": "A konkrét mezőidentitáshoz egyértelmű folyamat- vagy célkötéssel igazolt rendszerek; a bizonytalan step-rávetítések rendszerei kizártak.",
    "identity_scoped_target_systems": "Az identity-szinten egyértelműen bizonyított célrendszerek; bizonytalan folyamatkötés esetén üres.",
    "is_milestone": "Logikai jelző arról, hogy az evidence-sor milestone-hoz tartozik-e.",
    "path_kind": "A folyamatág típusa, például happy, error vagy abort.",
    "bpmn_kind": "Az eredeti BPMN elem típusa, például task, subprocess vagy milestone.",
    "integration": "A stephez és evidence-hez egyértelműen feloldott külső vagy belső rendszer neve.",
    "component": "A hívást, transzformációt vagy feldolgozást végző aktuális repository-komponens.",
    "endpoint_method": "Az alapbányászat step-code-truth kapcsolataiból származó HTTP metódusok; döntési célra az identity-szintű HTTP method használandó.",
    "endpoint_path": "Az alapbányászat step-code-truth kapcsolataiból származó endpointok; döntési célra az identity-szintű endpoint használandó.",
    "endpoint_base_url": "A konfigurációból kiolvasható környezeti base URL; titkos credentialt nem tartalmaz.",
    "request_dto": "A hívás vagy kiszolgált operation request DTO-ja a jelenlegi kód alapján.",
    "response_dto": "A hívás vagy kiszolgált operation response DTO-ja a jelenlegi kód alapján.",
    "repo": "Az evidence-t szolgáltató aktuális repository neve.",
    "file": "Az evidence-t tartalmazó repository-relatív forrásfájl vagy OpenAPI specifikáció.",
    "line": "A kódevidence egyalapú sorszáma; OpenAPI-szintű evidence-nél nulla lehet.",
    "confidence": "Az adott scanner- vagy binding-evidence bizalmi szintje 0 és 1 között.",
    "trust_tier": "A step forrásának HIGH, MED vagy LOW megbízhatósági osztálya.",
    "source_type": "A rekordot létrehozó scanner, OpenAPI vagy származtatási mechanizmus technikai típusa.",
    "evidence": "Az adott sor konkrét, ember számára olvasható bizonyítéka vagy származtatási leírása.",
    "evidence_count": "Az összevont mezősor mögötti külön evidence-előfordulások száma.",
    "snapshot_generated_at": "Az az időpont, amikor a kód-, BPMN-, konfiguráció- és Swagger snapshot elkészült.",
}

_COLUMN_GROUP_CONTEXT = {
    "Mező": "A mezőcsoport az identitást és a hordozó objektumot írja le; önmagában nem állít forrást vagy futásidejű értéket.",
    "Igazságkonvergencia": "Az igazságkonvergencia együtt értékeli az összes aktuális bizonyítékcsaládot; konfliktust és hiányt soha nem alakít át kitalált ténnyé.",
    "Minőségi kapu": "A minőségi kapu dimenziónként értékel és kemény felső korlátokat alkalmaz; erős részpontszám nem fedhet el konfliktust, ismeretlen origint vagy hiányzó szerződést.",
    "Adattípus és hossz": "A típus/hossz csoport deklarációkat és value-free megfigyeléseket választ szét; a javaslat mindig külön marad a felfedezett ténytől.",
    "Adattartomány": "Az adattartomány csoport csak deklarált vagy egyértelműen megfigyelt korlátot mutat; evidenciahiánynál nem talál ki értékkészletet.",
    "Mapping és áramlás": "A mapping/áramlás csoport a mező útját és rendszer-szerepeit írja le az aktuális, deduplikált snapshotban.",
    "Adatgazda": "Az adatgazda itt technikai provenance, nem szervezeti vagy jogi governance-kijelölés.",
    "Forrásfeloldás": "A forrásfeloldás minden jelöltet és konfliktust megőriz; bizonytalanság esetén fail-closed státuszt ad.",
    "Rendszerhatás": "A rendszerhatás csak evidence-szel igazolt rendszereket és szerepeket tartalmaz.",
    "Evidence": "Az evidence csoport auditálhatóvá és az aktuális repositoryban visszakereshetővé teszi a megállapítást.",
    "Folyamat": "A folyamatcsoport a mezőt order category, step, milestone és BPMN ág kontextusába helyezi.",
    "Rendszer és API": "A rendszer/API csoport a kód-, konfiguráció- és OpenAPI-kötést mutatja; credential vagy nyers payloadérték nem kerül az exportba.",
}

_missing_column_help = [column["key"] for column in EXPORT_COLUMNS if column["key"] not in _COLUMN_PURPOSES]
if _missing_column_help:
    raise RuntimeError(f"Missing export column descriptions: {_missing_column_help}")
for _column in EXPORT_COLUMNS:
    _column["description"] = (
        f"{_COLUMN_PURPOSES[_column['key']]} "
        f"{_COLUMN_GROUP_CONTEXT.get(_column['group'], 'Az oszlop az aktuális export-szerződés része.') }"
    )

_TYPE_QUALITY_STATUSES = {
    "TYPE_EVIDENCE_CONFLICT", "OBSERVED_TYPE_CONFLICT", "FORMAT_EVIDENCE_CONFLICT",
    "OBSERVED_VALUE_SCHEMA_NONCONFORMANCE",
    "LOGICAL_TYPE_RISK", "LENGTH_EVIDENCE_CONFLICT", "OBSERVED_EXCEEDS_DECLARED_MAX",
    "UNRESOLVED_TYPE_EVIDENCE_GAP",
}
_DOMAIN_QUALITY_STATUSES = {
    "DOMAIN_EVIDENCE_CONFLICT", "UNRESOLVED_DOMAIN_EVIDENCE_GAP",
}


def _step_lookup(steps: list[dict]) -> tuple[dict, dict, dict]:
    by_cat_id: dict[tuple[str, str], dict] = {}
    by_cat_name: dict[tuple[str, str], dict] = {}
    by_unique_id: dict[str, dict] = {}
    id_occurrences: dict[str, list[dict]] = defaultdict(list)
    for step in steps:
        category = str(step.get("category") or "")
        step_id = str(step.get("id") or "")
        name = str(step.get("name") or "")
        if step_id:
            by_cat_id[(category, step_id)] = step
            id_occurrences[step_id].append(step)
        if name:
            by_cat_name[(category, norm(name))] = step
    # A BPMN node ID is only safe without category context when it occurs once
    # in the complete active snapshot.  Reused IDs must never inherit the first
    # category encountered in repository order.
    by_unique_id.update({step_id: rows[0] for step_id, rows in id_occurrences.items() if len(rows) == 1})
    return by_cat_id, by_cat_name, by_unique_id


def _find_step(row: dict, lookups: tuple[dict, dict, dict]) -> dict:
    by_cat_id, by_cat_name, by_unique_id = lookups
    category = str(row.get("category") or "")
    step_id = str(row.get("step_id") or "")
    if category:
        # Fail closed inside the explicit order-category scope.  A globally
        # matching BPMN ID from another category is not the same process node.
        return (
            by_cat_id.get((category, step_id))
            or by_cat_name.get((category, norm(row.get("step_name"))))
            or {}
        )
    return by_unique_id.get(step_id) or {}


def _new_lifecycle(display: str) -> dict:
    return {
        "display": display, "type_objects": set(),
        "types": set(), "objects": set(), "first": None, "receives": [],
        "targets": defaultdict(set), "transforms": defaultdict(set),
        "transform_steps": defaultdict(set), "sent_steps": defaultdict(set),
        "receive_steps": defaultdict(set), "steps": {}, "milestones": set(),
        "components": set(), "files": set(), "repos": set(), "source_types": set(),
        "methods": set(), "paths": set(), "base_urls": set(), "request_dtos": set(),
        "response_dtos": set(), "response_statuses": set(), "confidence": 0.0, "trust": "", "evidence_count": 0,
        "system_contexts": defaultdict(_new_system_context),
        "source_systems": set(), "source_roles": set(), "source_stages": set(),
        "source_evidence_types": set(), "source_evidence_paths": set(),
        "source_candidates": [],
        "rejected_source_candidates": [],
        "_rejected_source_signatures": set(),
        "conditional_fallbacks": [],
        "profile_aliases": [],
    }


def _new_system_context() -> dict:
    return {
        "types": set(), "objects": set(), "steps": {}, "milestones": set(),
        "components": set(), "files": set(), "repos": set(), "source_types": set(),
        "methods": set(), "paths": set(), "base_urls": set(), "request_dtos": set(),
        "response_dtos": set(), "confidence": 0.0, "trust": "", "evidence": set(),
        "source_roles": set(), "source_stages": set(), "source_evidence_types": set(),
        "source_evidence_paths": set(),
    }


def _touch_system_context(context: dict, row: dict, step: dict, *, field_type: str = "") -> None:
    seq = int(step.get("sequence") or 0)
    step_name = str(step.get("name") or row.get("step_name") or "")
    step_id = str(step.get("id") or row.get("step_id") or step_name)
    if field_type or row.get("field_type"):
        context["types"].add(str(field_type or row.get("field_type")))
    if row.get("object_name"):
        context["objects"].add(str(row["object_name"]))
    context["steps"][step_id] = (seq, step_name)
    if step.get("is_milestone"):
        context["milestones"].add(str(step.get("milestone_alias") or step_name))
    if step.get("component"):
        context["components"].add(str(step["component"]))
    for source_key, target_key in (("file", "files"), ("repo", "repos"), ("source_type", "source_types")):
        if row.get(source_key):
            context[target_key].add(str(row[source_key]))
    confidence = float(row.get("confidence") or step.get("confidence") or 0)
    context["confidence"] = max(context["confidence"], confidence)
    trust = str(step.get("trust_tier") or "")
    if _trust_rank(trust) > _trust_rank(context["trust"]):
        context["trust"] = trust
    code = step.get("code_truth") or {}
    for key, bucket in (
        ("verb", "methods"), ("path", "paths"), ("base_url_tst1", "base_urls"),
        ("request_dto", "request_dtos"), ("response_dto", "response_dtos"),
    ):
        if code.get(key):
            context[bucket].add(str(code[key]))
    context["evidence"].add((
        str(row.get("repo") or ""), str(row.get("file") or ""), int(row.get("line") or 0),
        str(row.get("direction") or ""), str(row.get("field_name") or ""), str(row.get("evidence") or ""),
    ))


def _touch_lifecycle(
    life: dict,
    row: dict,
    step: dict,
    system: str,
    *,
    field_type: str = "",
    type_object: str = "",
) -> None:
    seq = int(step.get("sequence") or 0)
    step_name = str(step.get("milestone_alias") or step.get("name") or row.get("step_name") or "")
    step_id = str(step.get("id") or row.get("step_id") or step_name)
    marker = (seq if seq else 10**9, step_name.casefold(), step_id)
    if life["first"] is None or marker < life["first"][0]:
        life["first"] = (marker, step_name, seq)
    if field_type or row.get("field_type"):
        life["types"].add(str(field_type or row.get("field_type")))
    if row.get("object_name"):
        life["objects"].add(str(row["object_name"]))
    if type_object:
        life["type_objects"].add(type_object)
    life["steps"][step_id] = (seq, str(step.get("name") or row.get("step_name") or ""))
    if step.get("is_milestone"):
        life["milestones"].add(str(step.get("milestone_alias") or step.get("name") or ""))
    if step.get("component"):
        life["components"].add(str(step["component"]))
    if row.get("file"):
        life["files"].add(str(row["file"]))
    if row.get("repo"):
        life["repos"].add(str(row["repo"]))
    if row.get("source_type"):
        life["source_types"].add(str(row["source_type"]))
    confidence = float(row.get("confidence") or step.get("confidence") or 0)
    life["confidence"] = max(life["confidence"], confidence)
    trust = str(step.get("trust_tier") or "")
    if _trust_rank(trust) > _trust_rank(life["trust"]):
        life["trust"] = trust
    code = step.get("code_truth") or {}
    for key, bucket in (
        ("verb", "methods"), ("path", "paths"), ("base_url_tst1", "base_urls"),
        ("request_dto", "request_dtos"), ("response_dto", "response_dtos"),
    ):
        if code.get(key):
            life[bucket].add(str(code[key]))
    life["evidence_count"] += 1
    if system:
        _touch_system_context(life["system_contexts"][system], row, step, field_type=field_type)


def _system_step_lookup(steps: list[dict], resolver: _SystemResolver) -> dict[tuple[str, str], dict]:
    result: dict[tuple[str, str], dict] = {}
    for step in steps:
        category = str(step.get("category") or "")
        system = resolver.resolve(step.get("integration") or "", step.get("component") or "", step.get("name") or "")
        if not category or not system:
            continue
        key = (category, system)
        current = result.get(key)
        marker = (0 if step.get("origin") == "prologue" else 1, int(step.get("sequence") or 0))
        current_marker = (
            (0 if current.get("origin") == "prologue" else 1, int(current.get("sequence") or 0))
            if current else (9, 10**9)
        )
        if marker < current_marker:
            result[key] = step
    return result


def _effective_step(row: dict, step: dict, system: str, system_steps: dict[tuple[str, str], dict], resolver: _SystemResolver) -> dict:
    """Move strong system-code evidence to that system's actual snapshot step."""
    evidence_context = " ".join(str(value or "") for value in (
        row.get("repo"), row.get("file"), row.get("object_name"), row.get("evidence"),
    ))
    evidence_system = resolver.evidence_match(evidence_context)
    category = str(row.get("category") or step.get("category") or "")
    if evidence_system and evidence_system == system:
        return system_steps.get((category, system), step)
    return step


def _scan_epc_enrichment_facts(model: dict, codegen_truth: dict | None = None) -> list[dict]:
    """Extract only getter facts whose receiver is proven to derive from an EPC DTO.

    An EPC-aware file can also read the inbound ProductOrder, local constants and
    generated values.  Treating every getter/setter in such a file as EPC data
    creates false provenance.  This small lexical taint pass starts from variables
    declared with an imported EPC model type (including maps/collections) and
    follows local assignments derived from those variables.  Facts retain the same
    method-scoped identity used by the Java mapping scanner, so propagation remains
    exact instead of falling back to a generic leaf name.
    """
    model_root = Path(str(model.get("root") or ""))
    repos_root = model_root if (model_root / "api-source").exists() else model_root / "pom-repos"
    workspace_root = repos_root.parent if repos_root.name.lower() == "pom-repos" else model_root
    source_root = repos_root / "api-source" / "src" / "main" / "java" / "hu" / "yettel" / "grip" / "pom" / "api" / "service" / "productorder" / "dataenrichment"
    if not source_root.exists():
        return []
    facts: dict[tuple[str, str, str], dict] = {}
    getter_pattern = re.compile(
        r"\b([A-Za-z_$][A-Za-z0-9_$]*)\.get([A-Z][A-Za-z0-9_]*)\s*\("
    )
    method_pattern = re.compile(
        r"^\s*(?:(?:public|protected|private)\s+)?(?:static\s+)?"
        r"(?:<[^>]+>\s+)?[A-Za-z0-9_$.<>,?\[\] ]+\s+"
        r"([A-Za-z_$][A-Za-z0-9_$]*)\s*\("
    )
    assignment_pattern = re.compile(
        r"\b(?:var|[A-Za-z_$][A-Za-z0-9_$.<>,?\[\] ]*)\s+"
        r"([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(.+?);"
    )
    ignored_getters = {"first", "key"}
    contract_members: dict[tuple[str, str], dict] = {}
    for profile in (codegen_truth or {}).get("profiles", []) or []:
        path_value = str(profile.get("path") or "")
        if not path_value.startswith("hu.yettel.grip.epc.openapi.generated.model."):
            continue
        parts = path_value.rsplit(".", 1)
        if len(parts) == 2:
            contract_members[(parts[0], parts[1])] = profile

    def java_reference_type(profile: dict) -> str:
        referenced = str(profile.get("referenced_schema") or "")
        if not referenced:
            return ""
        java_name = "".join(
            part[:1].upper() + part[1:]
            for part in re.split(r"[_\-.\s]+", referenced)
            if part
        )
        owner = str(profile.get("path") or "").rsplit(".", 2)[0]
        return f"{owner}.{java_name}" if owner and java_name else ""

    for path in source_root.rglob("*.java"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        all_imports = {
            fqcn.rsplit(".", 1)[-1]: fqcn
            for fqcn in re.findall(r"^\s*import\s+([A-Za-z0-9_$.]+)\s*;", text, re.MULTILINE)
            if not fqcn.endswith(".*")
        }
        epc_imports = {
            simple: fqcn
            for fqcn, simple in re.findall(
                r"^\s*import\s+(hu\.yettel\.grip\.epc\.openapi\.generated\.model\."
                r"([A-Za-z_$][A-Za-z0-9_$]*))\s*;",
                text,
                re.MULTILINE,
            )
        }
        if not epc_imports:
            continue
        rel = path.relative_to(workspace_root).as_posix()
        lines = text.splitlines()
        method_at_line: dict[int, str] = {}
        current_method = ""
        for line_no, line in enumerate(lines, start=1):
            stripped = line.strip()
            non_declaration_prefixes = (
                "if ", "if(", "for ", "for(", "while ", "while(",
                "switch ", "switch(", "catch ", "catch(", "throw ",
                "return ", "new ", ".", "else", "do ",
            )
            method_match = None
            if not stripped.startswith(non_declaration_prefixes) and "->" not in stripped:
                method_match = method_pattern.search(line)
            if method_match:
                current_method = method_match.group(1)
            method_at_line[line_no] = current_method

        epc_type_pattern = "|".join(
            re.escape(name) for name in sorted(epc_imports, key=len, reverse=True)
        )
        direct_epc_declaration = re.compile(
            rf"\b(?:{epc_type_pattern})(?:\s*\[\s*\])?\s+"
            rf"([A-Za-z_$][A-Za-z0-9_$]*)\b"
        )
        generic_epc_declaration = re.compile(
            rf"\b[A-Za-z_$][A-Za-z0-9_$.]*\s*<[^;=(){{}}]*"
            rf"\b(?:{epc_type_pattern})\b[^;=(){{}}]*>\s+"
            rf"([A-Za-z_$][A-Za-z0-9_$]*)\b"
        )
        # Do not use a broad declaration expression spanning an entire method
        # signature: in ``EpcType source, ProductOrder order`` it could capture
        # ``order`` and create a false EPC origin.  The variable must be directly
        # attached either to the EPC type or to a generic containing that type.
        tainted = {
            match.group(1)
            for pattern in (direct_epc_declaration, generic_epc_declaration)
            for match in pattern.finditer(text)
        }
        declared_types: dict[str, str] = {}
        explicitly_typed_epc_receivers: set[str] = set()
        for simple, fqcn in epc_imports.items():
            for match in re.finditer(
                rf"\b{re.escape(simple)}\s+([A-Za-z_$][A-Za-z0-9_$]*)\b", text
            ):
                declared_types[match.group(1)] = fqcn
                explicitly_typed_epc_receivers.add(match.group(1))
        generic_value_types: dict[str, str] = {}
        for match in re.finditer(
            r"\bMap(?:\.Entry)?\s*<\s*[^,>]+\s*,\s*"
            r"(?P<value>[A-Za-z_$][A-Za-z0-9_$.]*(?:\s*<[^;=(){}]+>)?)\s*>\s*"
            r"(?P<variable>[A-Za-z_$][A-Za-z0-9_$]*)\b",
            text,
        ):
            value_type = re.sub(r"\s+", "", match.group("value"))
            simple_value = re.sub(r"<.*>", "", value_type).split(".")[-1]
            resolved_value = (
                "java.util.List" if re.match(r"(?:List|Set|Collection)<", value_type)
                else all_imports.get(simple_value, value_type)
            )
            generic_value_types[match.group("variable")] = resolved_value
        declared_types.update(generic_value_types)

        # Local ``var`` values inherit EPC taint only from a previously proven
        # receiver.  Iterate to a fixed point for short assignment chains.
        assignments = [
            (match.group(1), match.group(2))
            for match in assignment_pattern.finditer(text)
        ]
        for _ in range(max(1, len(assignments))):
            changed = False
            for variable, expression in assignments:
                expression = expression.strip()
                map_get = re.fullmatch(r"([A-Za-z_$][A-Za-z0-9_$]*)\.get\s*\(.*\)", expression)
                getter = re.fullmatch(
                    r"([A-Za-z_$][A-Za-z0-9_$]*)\.get([A-Z][A-Za-z0-9_$]*)\s*\(\s*\)",
                    expression,
                )
                inferred_type = ""
                if map_get:
                    inferred_type = generic_value_types.get(map_get.group(1), "")
                elif getter:
                    receiver_type = declared_types.get(getter.group(1), "")
                    field_name = getter.group(2)[:1].lower() + getter.group(2)[1:]
                    member_profile = contract_members.get((receiver_type, field_name))
                    if member_profile:
                        inferred_type = java_reference_type(member_profile)
                if inferred_type and declared_types.get(variable) != inferred_type:
                    declared_types[variable] = inferred_type
                    changed = True
                if variable in tainted:
                    continue
                if any(re.search(rf"\b{re.escape(source)}\b", expression) for source in tainted):
                    tainted.add(variable)
                    changed = True
            if not changed:
                break

        class_name = path.stem
        for line_no, line in enumerate(lines, start=1):
            for match in getter_pattern.finditer(line):
                receiver = match.group(1)
                if receiver not in tainted:
                    continue
                raw_field = match.group(2)
                field = raw_field[0].lower() + raw_field[1:]
                if field in ignored_getters:
                    continue
                method = method_at_line.get(line_no) or "unknown"
                contract_object = declared_types.get(receiver) or ""
                source_object = (
                    contract_object
                    if receiver in explicitly_typed_epc_receivers
                    else f"{class_name}.{method}::{receiver}"
                )
                source_identity = f"{source_object}.{field}"
                member_profile = contract_members.get((contract_object, field))
                field_type = str((member_profile or {}).get("type") or "")
                if field == "value" and receiver in generic_value_types:
                    value_type = generic_value_types[receiver]
                    field_type = "array" if value_type == "java.util.List" else "object"
                facts.setdefault((source_identity, "EPC_DTO_GETTER_FIELD", rel), {
                    "field_name": field,
                    "source_identity": source_identity,
                    "source_object": source_object,
                    "role": "EPC_DTO_GETTER_FIELD",
                    "file": rel,
                    "line": line_no,
                    "field_type": field_type,
                })
    return sorted(facts.values(), key=lambda fact: (fact["field_name"].casefold(), fact["role"], fact["file"]))


def _scan_java_object_member_creation_facts(model: dict) -> list[dict]:
    """Find exact members populated while a typed Java object is created.

    The scanner classifies value semantics before any origin decision.  A
    literal/compile-time constant/generator can prove internal creation, an
    exact typed getter proves a value-preserving edge, and every other dynamic
    expression remains unverified.  Only imported/FQCN production types are
    accepted.  Local setter targets also retain their method-local scope
    identity so a canonical DTO member can be connected to an existing exact
    lifecycle without falling back to the member's short name.
    """
    model_root = Path(str(model.get("root") or ""))
    repos_root = model_root if (model_root / "api-source").exists() else model_root / "pom-repos"
    workspace_root = repos_root.parent if repos_root.name.casefold() == "pom-repos" else model_root
    if not repos_root.is_dir():
        return []
    import_pattern = re.compile(r"^\s*import\s+([A-Za-z0-9_$.]+)\s*;", re.MULTILINE)
    construction_pattern = re.compile(
        r"(?:new\s+(?P<new>[A-Za-z_$][A-Za-z0-9_$.]*)\s*\(\s*\)"
        r"|(?P<builder>[A-Za-z_$][A-Za-z0-9_$.]*)\.builder\s*\(\s*\))"
    )
    member_pattern = re.compile(r"\.([a-z][A-Za-z0-9_$]*)\s*\(")

    def closing_parenthesis(text: str, opening: int) -> int:
        depth = 0
        quote = ""
        escaped = False
        for index in range(opening, len(text)):
            char = text[index]
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = ""
                continue
            if char in {'"', "'"}:
                quote = char
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    return index
        return -1

    def top_level_chain_assignments(statement: str) -> list[tuple[str, str]]:
        assignments = []
        index = 0
        while index < len(statement):
            match = member_pattern.match(statement, index)
            if not match:
                index += 1
                continue
            opening = match.end() - 1
            closing = closing_parenthesis(statement, opening)
            if closing < 0:
                break
            assignments.append((match.group(1), statement[opening + 1:closing].strip()))
            index = closing + 1
        return assignments

    def expression_profile(expression: str, text: str, imports: dict[str, str]) -> dict:
        def typed_getter_identity(value: str) -> tuple[str, str]:
            getter = re.search(
                r"\b(?P<receiver>[A-Za-z_$][A-Za-z0-9_$]*)\.get(?P<member>[A-Z][A-Za-z0-9_$]*)\s*\(\s*\)",
                value,
            )
            if not getter:
                return "", ""
            receiver = getter.group("receiver")
            member = getter.group("member")
            member = member[:1].lower() + member[1:]
            declaration = re.search(
                rf"\b(?P<type>[A-Z][A-Za-z0-9_$.<>?]*)\s+{re.escape(receiver)}\b",
                text,
            )
            if not declaration:
                return "", "UNTYPED_GETTER"
            type_name = re.sub(r"<.*>", "", declaration.group("type"))
            fqcn = imports.get(type_name) or (type_name if "." in type_name else "")
            return (f"{fqcn}.{member}" if fqcn else ""), ("TYPED_GETTER" if fqcn else "UNTYPED_GETTER")

        def internal_kind(value: str) -> str:
            candidate = value.strip()
            if re.fullmatch(r'(?:"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[-+]?\d+(?:\.\d+)?|true|false|null)', candidate, re.I):
                return "LITERAL"
            if re.search(r"\b(?:UUID\.randomUUID|UuidCreator\.[A-Za-z0-9_$]+)\s*\(", candidate) or re.search(
                r"\bUUID\s*::\s*randomUUID\b", candidate,
            ):
                return "GENERATED_IDENTIFIER"
            return ""

        def split_top_level_ternary(value: str) -> tuple[str, str] | None:
            depth = 0
            quote = ""
            escaped = False
            question = -1
            nested_questions = 0
            for index, char in enumerate(value):
                if quote:
                    if escaped:
                        escaped = False
                    elif char == "\\":
                        escaped = True
                    elif char == quote:
                        quote = ""
                    continue
                if char in {'"', "'"}:
                    quote = char
                elif char in "([{":
                    depth += 1
                elif char in ")]}":
                    depth = max(0, depth - 1)
                elif char == "?" and depth == 0:
                    if question < 0:
                        question = index
                    else:
                        nested_questions += 1
                elif char == ":" and depth == 0 and question >= 0:
                    if nested_questions:
                        nested_questions -= 1
                    else:
                        return value[question + 1:index].strip(), value[index + 1:].strip()
            return None

        compact = re.sub(r"\s+", " ", expression).strip()
        optional_fallback = re.search(
            r"\.orElse(?:Get)?\s*\(\s*(?:\(\s*\)\s*->\s*)?(?P<fallback>.+)\)\s*$",
            compact,
        )
        if optional_fallback:
            upstream, _getter_kind = typed_getter_identity(compact[:optional_fallback.start()])
            fallback = internal_kind(optional_fallback.group("fallback"))
            if upstream and fallback:
                return {
                    "relation": "CONDITIONAL_VALUE_WITH_INTERNAL_FALLBACK",
                    "expression_kind": "OPTIONAL_TYPED_GETTER_WITH_INTERNAL_FALLBACK",
                    "upstream_identity": upstream,
                    "fallback_relation": "CREATE_INTERNAL",
                    "fallback_expression_kind": fallback,
                }
        branches = split_top_level_ternary(compact)
        if branches:
            branch_profiles = [
                (typed_getter_identity(branch)[0], internal_kind(branch), branch)
                for branch in branches
            ]
            upstream = next((identity for identity, _kind, _branch in branch_profiles if identity), "")
            fallback = next((kind for _identity, kind, _branch in branch_profiles if kind), "")
            if upstream and fallback:
                return {
                    "relation": "CONDITIONAL_VALUE_WITH_INTERNAL_FALLBACK",
                    "expression_kind": "CONDITIONAL_TYPED_GETTER_WITH_INTERNAL_FALLBACK",
                    "upstream_identity": upstream,
                    "fallback_relation": "CREATE_INTERNAL",
                    "fallback_expression_kind": fallback,
                }
        if re.fullmatch(r'(?:"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[-+]?\d+(?:\.\d+)?|true|false)', compact, re.I):
            return {"relation": "CREATE_INTERNAL", "expression_kind": "LITERAL", "upstream_identity": ""}
        if re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_$]*", compact) and re.search(
            rf"\b(?:public\s+|private\s+|protected\s+)?(?:static\s+)?(?:final\s+)?"
            rf"(?:String|char|boolean|byte|short|int|long|float|double)\s+{re.escape(compact)}\s*=\s*"
            rf"(?:\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|[-+]?\d+(?:\.\d+)?|true|false)\s*;",
            text,
            re.I,
        ):
            return {"relation": "CREATE_INTERNAL", "expression_kind": "COMPILE_TIME_CONSTANT", "upstream_identity": ""}
        if re.search(r"\b(?:UUID\.randomUUID|UuidCreator\.[A-Za-z0-9_$]+)\s*\(", compact):
            return {"relation": "CREATE_INTERNAL", "expression_kind": "GENERATED_IDENTIFIER", "upstream_identity": ""}
        upstream_identity, getter_kind = typed_getter_identity(compact)
        if getter_kind:
            if upstream_identity:
                return {
                    "relation": "VALUE_PRESERVING_MAP",
                    "expression_kind": getter_kind,
                    "upstream_identity": upstream_identity,
                }
            return {"relation": "UNVERIFIED_VALUE_FLOW", "expression_kind": getter_kind, "upstream_identity": ""}
        return {"relation": "UNVERIFIED_VALUE_FLOW", "expression_kind": "DYNAMIC_EXPRESSION", "upstream_identity": ""}
    facts: dict[tuple[str, str, str], dict] = {}
    for path in repos_root.rglob("*.java"):
        relative = path.relative_to(workspace_root).as_posix()
        if re.search(r"(?:^|/)src/test/|(?:^|/)test/", relative, re.I):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        imports = {
            fqcn.rsplit(".", 1)[-1]: fqcn
            for fqcn in import_pattern.findall(text)
            if not fqcn.endswith(".*")
        }
        for match in construction_pattern.finditer(text):
            type_name = str(match.group("new") or match.group("builder") or "")
            if "." in type_name:
                fqcn = type_name
            else:
                fqcn = imports.get(type_name, "")
            if not fqcn:
                continue
            statement_end = text.find(";", match.end(), min(len(text), match.end() + 5000))
            if statement_end < 0:
                continue
            statement = text[match.end():statement_end]
            line = text.count("\n", 0, match.start()) + 1
            relative_parts = relative.split("/")
            repo = (
                relative_parts[1]
                if len(relative_parts) > 1 and relative_parts[0].casefold() == "pom-repos"
                else relative_parts[0]
            )
            for member, expression in top_level_chain_assignments(statement):
                if member in {"build", "stream", "filter", "map", "flatMap", "collect"}:
                    continue
                identity = f"{fqcn}.{member}"
                profile = expression_profile(expression, text, imports)
                evidence_path = (
                    f"{relative}:{line} new/builder {fqcn}.{member}(...) "
                    f"[{profile['expression_kind']}]"
                )
                facts[(identity, repo, evidence_path)] = {
                    "field_name": member,
                    "source_identity": identity,
                    "target_identity": identity,
                    "upstream_identity": profile["upstream_identity"],
                    "relation": profile["relation"],
                    "expression_kind": profile["expression_kind"],
                    "fallback_relation": profile.get("fallback_relation") or "",
                    "fallback_expression_kind": profile.get("fallback_expression_kind") or "",
                    "expression": re.sub(r"\s+", " ", expression).strip()[:500],
                    "source_object": fqcn,
                    "role": "JAVA_OBJECT_MEMBER_CREATION",
                    "repo": repo,
                    "file": relative,
                    "line": line,
                    "evidence_path": evidence_path,
                }

        # Fluent builders are not the only assignment form.  Resolve setters
        # on an exact, locally constructed target until that object is returned.
        # This remains deliberately method-local and never joins by member name.
        local_new_pattern = re.compile(
            r"\b(?P<declared>var|[A-Z][A-Za-z0-9_$.]*)\s+"
            r"(?P<variable>[a-z_$][A-Za-z0-9_$]*)\s*=\s*new\s+"
            # Java permits a fully-qualified constructor at the assignment
            # site (``new hu.example.ProductOrder()``).  Package segments
            # start with lower-case letters, while the terminal class name is
            # still required to start with an upper-case letter.  Keeping that
            # distinction avoids interpreting arbitrary method expressions as
            # constructed DTO identities.
            r"(?P<created>(?:[a-z_$][A-Za-z0-9_$]*\.)*[A-Z][A-Za-z0-9_$]*)"
            r"\s*\(\s*\)\s*;"
        )

        def enclosing_method_name(position: int) -> str:
            # This is deliberately a method-local anchor, not a full Java
            # parser.  Taking the last production method declaration before
            # the local construction is sufficient to reproduce the scanner's
            # existing ``Class.method::variable.member`` identity contract.
            matches = list(re.finditer(
                r"(?:^|[;{}])\s*(?:public|protected|private|static|final|synchronized|abstract|native|\s)*"
                r"[A-Za-z_$][A-Za-z0-9_$.<>?,\[\]\s]*\s+"
                r"(?P<method>[A-Za-z_$][A-Za-z0-9_$]*)\s*\([^;{}]*\)\s*\{",
                text[:position],
                re.M,
            ))
            return matches[-1].group("method") if matches else "unknown"

        for local in local_new_pattern.finditer(text):
            type_name = local.group("created")
            fqcn = type_name if "." in type_name else imports.get(type_name, "")
            if not fqcn:
                continue
            variable = local.group("variable")
            method_name = enclosing_method_name(local.start())
            return_match = re.search(
                rf"\breturn\s+{re.escape(variable)}\s*;",
                text[local.end(): min(len(text), local.end() + 10000)],
            )
            scope_end = (
                local.end() + return_match.end()
                if return_match else min(len(text), local.end() + 5000)
            )
            setter_pattern = re.compile(
                rf"\b{re.escape(variable)}\.set(?P<member>[A-Z][A-Za-z0-9_$]*)\s*\("
            )
            for setter in setter_pattern.finditer(text, local.end(), scope_end):
                opening = setter.end() - 1
                closing = closing_parenthesis(text, opening)
                if closing < 0 or closing > scope_end:
                    continue
                member = setter.group("member")
                member = member[:1].lower() + member[1:]
                expression = text[opening + 1:closing].strip()
                identity = f"{fqcn}.{member}"
                scope_identity = f"{path.stem}.{method_name}::{variable}.{member}"
                profile = expression_profile(expression, text, imports)
                line = text.count("\n", 0, setter.start()) + 1
                evidence_path = (
                    f"{relative}:{line} local-setter {fqcn}.{member}(...) "
                    f"[{profile['expression_kind']}]"
                )
                facts[(identity, repo, evidence_path)] = {
                    "field_name": member,
                    "source_identity": identity,
                    "target_identity": identity,
                    "scope_identity": scope_identity,
                    "upstream_identity": profile["upstream_identity"],
                    "relation": profile["relation"],
                    "expression_kind": profile["expression_kind"],
                    "fallback_relation": profile.get("fallback_relation") or "",
                    "fallback_expression_kind": profile.get("fallback_expression_kind") or "",
                    "expression": re.sub(r"\s+", " ", expression).strip()[:500],
                    "source_object": fqcn,
                    "role": "JAVA_OBJECT_MEMBER_CREATION",
                    "repo": repo,
                    "file": relative,
                    "line": line,
                    "evidence_path": evidence_path,
                }
    return sorted(
        facts.values(),
        key=lambda fact: (fact["source_identity"].casefold(), fact["repo"].casefold(), fact["evidence_path"].casefold()),
    )


def _java_type_key(value: str) -> str:
    """Compare Java/OpenAPI DTO names without package or codegen separators."""
    simple = re.sub(r"<.*>", "", str(value or "")).rsplit(".", 1)[-1]
    return re.sub(r"[^a-z0-9]", "", simple.casefold())


def _scan_mapstruct_mapper_contracts(model: dict) -> list[dict]:
    """Discover one-input MapStruct object mappings from production sources.

    MapStruct maps equal-name bean properties implicitly.  The contract is a
    valid bridge between a served request DTO and the internal DTO only when
    the mapper interface, source type and target type are all present in the
    current checkout.  ``ignoreByDefault`` and explicitly ignored target
    members stay fail-closed.
    """
    model_root = Path(str(model.get("root") or ""))
    repos_root = model_root if any((model_root / name).exists() for name in ("api-source", "common-source")) else model_root / "pom-repos"
    workspace_root = repos_root.parent if repos_root.name.casefold() == "pom-repos" else model_root
    if not repos_root.is_dir():
        return []
    method_pattern = re.compile(
        r"(?P<return>[A-Za-z_$][A-Za-z0-9_$.<>?]*)\s+"
        r"(?P<method>[a-zA-Z_$][A-Za-z0-9_$]*)\s*\(\s*"
        r"(?P<source>[A-Za-z_$][A-Za-z0-9_$.<>?]*)\s+"
        r"(?P<parameter>[a-zA-Z_$][A-Za-z0-9_$]*)\s*\)\s*;"
    )
    contracts: list[dict] = []
    for path in repos_root.rglob("*.java"):
        relative = path.relative_to(workspace_root).as_posix()
        if re.search(r"(?:^|/)src/test/|(?:^|/)test/", relative, re.I):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if "@Mapper" not in text or " interface " not in f" {text} ":
            continue
        exact_imports = {
            fqcn.rsplit(".", 1)[-1]: fqcn
            for fqcn in re.findall(r"^\s*import\s+([A-Za-z0-9_$.]+)\s*;", text, re.M)
            if not fqcn.endswith(".*")
        }
        wildcard_packages = re.findall(
            r"^\s*import\s+([A-Za-z0-9_$.]+)\.\*\s*;", text, re.M,
        )

        def resolve_contract_type(type_name: str) -> str:
            plain = re.sub(r"<.*>", "", str(type_name or ""))
            if "." in plain:
                return plain
            if plain in exact_imports:
                return exact_imports[plain]
            # A single wildcard model package is deterministic.  Multiple
            # wildcard packages are deliberately left unresolved.
            if len(wildcard_packages) == 1:
                return f"{wildcard_packages[0]}.{plain}"
            return ""
        for match in method_pattern.finditer(text):
            prefix_start = max(text.rfind(";", 0, match.start()), text.rfind("{", 0, match.start())) + 1
            annotations = text[prefix_start:match.start()]
            ignore_by_default = bool(re.search(r"@BeanMapping\s*\([^)]*ignoreByDefault\s*=\s*true", annotations, re.S))
            ignored_targets = {
                target
                for target in re.findall(
                    r"@Mapping\s*\([^)]*target\s*=\s*\"([^\"]+)\"[^)]*ignore\s*=\s*true",
                    annotations,
                    re.S,
                )
            }
            contracts.append({
                "source_type": re.sub(r"<.*>", "", match.group("source")),
                "target_type": re.sub(r"<.*>", "", match.group("return")),
                "source_fqcn": resolve_contract_type(match.group("source")),
                "target_fqcn": resolve_contract_type(match.group("return")),
                "method": match.group("method"),
                "file": relative,
                "line": text.count("\n", 0, match.start()) + 1,
                "implicit_same_name_eligible": not ignore_by_default,
                "ignored_targets": sorted(ignored_targets),
                "evidence_path": (
                    f"{relative}:{text.count(chr(10), 0, match.start()) + 1} "
                    f"@Mapper {match.group('source')}->{match.group('return')}#{match.group('method')}"
                ),
            })
    return sorted(
        contracts,
        key=lambda item: (
            item["source_type"].casefold(), item["target_type"].casefold(),
            item["file"].casefold(), int(item["line"]),
        ),
    )


def _scan_workflow_variable_contracts(model: dict) -> list[dict]:
    """Prove workflow-global variables and their BPMN availability scope.

    The proof requires all three current-code anchors: a constant key, the
    process-start map population and the IntegrationRequest inbound-variable
    extractor.  This distinguishes global process-variable availability from
    ordinary mapper evidence projected onto many steps.
    """
    model_root = Path(str(model.get("root") or ""))
    repos_root = model_root if any((model_root / name).exists() for name in ("pf-source", "common-source")) else model_root / "pom-repos"
    workspace_root = repos_root.parent if repos_root.name.casefold() == "pom-repos" else model_root
    if not repos_root.is_dir():
        return []

    def find_production(name: str) -> Path | None:
        for candidate in repos_root.rglob(name):
            rel = candidate.relative_to(workspace_root).as_posix()
            if not re.search(r"(?:^|/)src/test/|(?:^|/)test/", rel, re.I):
                return candidate
        return None

    constants_path = find_production("StartProcessInstanceConstants.java")
    variables_path = find_production("WorkflowEngineProcessVariables.java")
    extractor_path = find_production("IntegrationRequestExtractor.java")
    start_path = find_production("InternalStartProcessInstanceRequest.java")
    if not all((constants_path, variables_path, extractor_path, start_path)):
        return []
    constants_text = constants_path.read_text(encoding="utf-8", errors="ignore")
    variables_text = variables_path.read_text(encoding="utf-8", errors="ignore")
    extractor_text = extractor_path.read_text(encoding="utf-8", errors="ignore")
    start_text = start_path.read_text(encoding="utf-8", errors="ignore")
    constants = dict(re.findall(
        r"public\s+static\s+final\s+String\s+([A-Z0-9_]+)\s*=\s*\"([^\"]+)\"",
        constants_text,
    ))
    populated = re.findall(
        r"processVariables\.put\(\s*([A-Z0-9_]+)\s*,\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\)",
        variables_text,
    )
    steps_by_id = {
        str(step.get("id") or ""): step
        for step in model.get("steps", [])
        if step.get("id")
    }

    def category_of_row(row: dict) -> str:
        step = steps_by_id.get(str(row.get("step_id") or ""), {})
        return str(row.get("category") or step.get("category") or "")

    def row_mentions_variable(row: dict, variable_key: str) -> bool:
        source, target = _mapping_parts(str(row.get("field_name") or ""))
        candidates = [source, target, str(row.get("field_name") or "")]
        return any(
            norm(_canonical_path(candidate).split(".")[-1]) == norm(variable_key)
            for candidate in candidates if candidate
        )

    def resolve_process_source(source_file: str) -> Path | None:
        source = str(source_file or "").strip()
        if not source or source.casefold() == "generated fallback":
            return None
        path = Path(source)
        for candidate in (path, repos_root / path, model_root / path):
            if candidate.is_file():
                return candidate
        return None

    def exact_value_source_identities(variable_key: str, parameter_name: str) -> list[dict]:
        """Trace a workflow argument to an exact typed getter assignment.

        This deliberately recognises only the compile-time shape
        ``var x = typedReceiver.getX()`` (or an explicit local type).  A bare
        leaf-name occurrence is not enough to connect a request DTO to a
        process variable.
        """
        getter = variable_key[:1].upper() + variable_key[1:]
        assignment = re.compile(
            rf"(?:var|[A-Za-z_$][A-Za-z0-9_$.<>?]*)\s+{re.escape(parameter_name)}\s*=\s*"
            rf"(?P<receiver>[A-Za-z_$][A-Za-z0-9_$]*)\.get{re.escape(getter)}\s*\(\s*\)"
        )
        resolved: dict[str, dict] = {}
        for path in repos_root.rglob("*.java"):
            relative = path.relative_to(workspace_root).as_posix()
            if re.search(r"(?:^|/)src/test/|(?:^|/)test/", relative, re.I):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            imports = {
                fqcn.rsplit(".", 1)[-1]: fqcn
                for fqcn in re.findall(r"^\s*import\s+([A-Za-z0-9_$.]+)\s*;", text, re.M)
            }
            package_match = re.search(r"^\s*package\s+([A-Za-z0-9_$.]+)\s*;", text, re.M)
            for match in assignment.finditer(text):
                receiver = match.group("receiver")
                declaration = re.search(
                    rf"\b(?P<type>[A-Z][A-Za-z0-9_$.<>?]*)\s+{re.escape(receiver)}\b",
                    text,
                )
                if not declaration:
                    continue
                type_name = re.sub(r"<.*>", "", declaration.group("type"))
                fqcn = imports.get(type_name)
                if not fqcn and "." in type_name:
                    fqcn = type_name
                if not fqcn and package_match:
                    fqcn = f"{package_match.group(1)}.{type_name}"
                if not fqcn:
                    continue
                identity = f"{fqcn}.{variable_key}"
                resolved[identity] = {
                    "field_identity": identity,
                    "evidence_path": f"{relative}:{text.count(chr(10), 0, match.start()) + 1}",
                    "relation": "VALUE_PRESERVING_MAP",
                }
        return sorted(resolved.values(), key=lambda item: item["field_identity"].casefold())

    contracts = []
    for constant_name, parameter_name in populated:
        variable_key = constants.get(constant_name)
        if not variable_key:
            continue
        extractor_match = re.search(
            rf"extract[A-Za-z0-9_$]*\s*\([^)]*\)\s*\{{[^}}]*{re.escape(constant_name)}",
            extractor_text,
            re.S,
        )
        if not extractor_match or "WorkflowEngineProcessVariables.of" not in start_text:
            continue
        category_scopes = {}
        for category in sorted({str(step.get("category") or "") for step in model.get("steps", []) if step.get("category")}):
            category_steps = [
                step for step in model.get("steps", [])
                if str(step.get("category") or "") == category
                and str(step.get("source_type") or "") != "synthetic_prologue"
            ]
            category_steps.sort(key=lambda step: (int(step.get("sequence") or 0), str(step.get("id") or "")))
            bpmn_evidence_paths = []
            for source_file in sorted({str(step.get("source_file") or "") for step in category_steps}):
                process_path = resolve_process_source(source_file)
                if not process_path:
                    continue
                process_text = process_path.read_text(encoding="utf-8", errors="ignore")
                variable_match = re.search(rf"\b{re.escape(variable_key)}\b", process_text)
                if not variable_match:
                    continue
                bpmn_evidence_paths.append(
                    f"{process_path.relative_to(workspace_root).as_posix()}:"
                    f"{process_text.count(chr(10), 0, variable_match.start()) + 1}"
                )
            category_field_paths = sorted({
                str(row.get("file") or row.get("evidence") or "")
                for row in model.get("data_io", [])
                if category_of_row(row) == category and row_mentions_variable(row, variable_key)
                and str(row.get("file") or row.get("evidence") or "")
            })
            # A common process-variable helper önmagában nem bizonyítja, hogy
            # a változó minden order categoryban létezik. A kategória csak
            # egzakt BPMN-referencia vagy ugyanabba a kategóriába kötött
            # field-evidence alapján kerülhet a contractba.
            if not bpmn_evidence_paths and not category_field_paths:
                continue
            available = [str(step.get("id") or "") for step in category_steps if step.get("id")]
            integration_inbound = [
                str(step.get("id") or "") for step in category_steps
                if step.get("id") and step.get("component")
                and str(step.get("bpmn_kind") or "").casefold() in {"task", "servicetask", "subprocess"}
            ]
            category_scopes[category] = {
                "available_step_ids": available,
                "integration_inbound_step_ids": integration_inbound,
                "scope_basis": _join([
                    "BPMN_VARIABLE_REFERENCE" if bpmn_evidence_paths else "",
                    "CATEGORY_FIELD_EVIDENCE" if category_field_paths else "",
                ]),
                "evidence_paths": _uniq(bpmn_evidence_paths + category_field_paths),
            }
        rel = lambda path: path.relative_to(workspace_root).as_posix()
        contracts.append({
            "field_key": norm(variable_key),
            "field_name": variable_key,
            "variable_key": variable_key,
            "parameter_name": parameter_name,
            "source_identities": exact_value_source_identities(variable_key, parameter_name),
            "scope_status": "PROVEN_WORKFLOW_GLOBAL_PROCESS_VARIABLE",
            "availability_semantics": "AVAILABLE_AT_EVERY_BPMN_NODE_WITHIN_EVIDENCE_SCOPED_CATEGORY; SENT_AS_INBOUND_VARIABLE_TO_EXECUTABLE_INTEGRATION_STEPS",
            "categories": category_scopes,
            "evidence_paths": [
                f"{rel(constants_path)}:{constants_text.count(chr(10), 0, constants_text.find(constant_name)) + 1}",
                f"{rel(variables_path)}:{variables_text.count(chr(10), 0, variables_text.find(f'processVariables.put({constant_name}')) + 1}",
                f"{rel(start_path)}:{start_text.count(chr(10), 0, start_text.find('WorkflowEngineProcessVariables.of')) + 1}",
                f"{rel(extractor_path)}:{extractor_text.count(chr(10), 0, extractor_match.start()) + 1}",
            ],
        })
    return contracts


def _scan_configuration_origin_facts(model: dict) -> list[dict]:
    """Prove Java mapping inputs that are populated from versioned config.

    A field is accepted only when one evidence chain contains all three links:
    a Spring ``@ConfigurationProperties`` holder, a Java property declaration
    reachable from that holder, and the same key in a YAML file carrying the
    configured prefix.  Merely living in a ``config`` package is not origin
    evidence and is deliberately insufficient.
    """
    model_root = Path(str(model.get("root") or ""))
    repos_root = model_root if (model_root / "api-source").exists() else model_root / "pom-repos"
    workspace_root = repos_root.parent if repos_root.name.lower() == "pom-repos" else model_root
    if not repos_root.exists():
        return []

    prefix_pattern = re.compile(
        r"@ConfigurationProperties\s*\(\s*prefix\s*=\s*[\"']([^\"']+)[\"']\s*\)"
    )
    package_pattern = re.compile(r"^\s*package\s+([A-Za-z0-9_.]+)\s*;", re.MULTILINE)
    class_pattern = re.compile(r"\b(?:class|record)\s+([A-Za-z_$][A-Za-z0-9_$]*)\b")
    member_pattern = re.compile(
        r"^\s*(?:public|protected|private)\s+(?!static\b)(?:final\s+)?"
        r"(?P<type>[A-Za-z_$][A-Za-z0-9_$.<>,?\[\] ]*)\s+"
        r"(?P<name>[A-Za-z_$][A-Za-z0-9_$]*)\s*(?:[;=])"
    )
    facts: dict[tuple[str, str], dict] = {}

    for holder_path in repos_root.rglob("*.java"):
        holder_text = holder_path.read_text(encoding="utf-8", errors="ignore")
        prefix_match = prefix_pattern.search(holder_text)
        package_match = package_pattern.search(holder_text)
        class_match = class_pattern.search(holder_text)
        if not prefix_match or not package_match or not class_match:
            continue
        prefix = prefix_match.group(1)

        parts = holder_path.parts
        try:
            src_index = next(
                index for index in range(len(parts) - 2)
                if tuple(part.casefold() for part in parts[index:index + 3])
                == ("src", "main", "java")
            )
        except StopIteration:
            continue
        repo_root = Path(*parts[:src_index])
        resources_root = repo_root / "src" / "main" / "resources"
        if not resources_root.exists():
            continue
        prefix_key_pattern = re.compile(
            rf"^\s*{re.escape(prefix)}\s*:\s*(?:#.*)?$", re.MULTILINE
        )
        config_files: list[tuple[Path, str]] = []
        for suffix in ("*.yml", "*.yaml"):
            for config_path in resources_root.rglob(suffix):
                config_text = config_path.read_text(encoding="utf-8", errors="ignore")
                if prefix_key_pattern.search(config_text):
                    config_files.append((config_path, config_text))
        if not config_files:
            continue

        # Direct holder properties and same-package nested property classes are
        # eligible.  The latter must be referenced by the holder's source text.
        candidate_paths = {holder_path}
        for nested_path in holder_path.parent.glob("*.java"):
            if nested_path == holder_path:
                continue
            nested_name = nested_path.stem
            if re.search(rf"\b{re.escape(nested_name)}\b", holder_text):
                candidate_paths.add(nested_path)

        holder_rel = holder_path.relative_to(workspace_root).as_posix()
        holder_line = holder_text.count("\n", 0, prefix_match.start()) + 1
        for property_path in sorted(candidate_paths):
            property_text = property_path.read_text(encoding="utf-8", errors="ignore")
            property_package = package_pattern.search(property_text)
            property_class = class_pattern.search(property_text)
            if not property_package or not property_class:
                continue
            fqcn = f"{property_package.group(1)}.{property_class.group(1)}"
            for line_no, line in enumerate(property_text.splitlines(), start=1):
                member_match = member_pattern.search(line)
                if not member_match:
                    continue
                field_name = member_match.group("name")
                yaml_names = {
                    field_name,
                    re.sub(r"(?<!^)(?=[A-Z])", "-", field_name).lower(),
                }
                yaml_hits: list[str] = []
                for config_path, config_text in config_files:
                    for yaml_name in yaml_names:
                        key_pattern = re.compile(
                            rf"^\s*(?:-\s*)?{re.escape(yaml_name)}\s*:", re.MULTILINE
                        )
                        matches = list(key_pattern.finditer(config_text))
                        if matches:
                            config_rel = config_path.relative_to(workspace_root).as_posix()
                            first_line = config_text.count("\n", 0, matches[0].start()) + 1
                            yaml_hits.append(f"{config_rel}:{first_line} ({len(matches)} value(s))")
                            break
                if not yaml_hits:
                    continue
                property_rel = property_path.relative_to(workspace_root).as_posix()
                source_identity = f"{fqcn}.{field_name}"
                evidence_path = (
                    f"{holder_rel}:{holder_line} @ConfigurationProperties(prefix={prefix}); "
                    f"{property_rel}:{line_no}; " + "; ".join(sorted(yaml_hits))
                )
                facts[(source_identity, evidence_path)] = {
                    "field_name": field_name,
                    "source_identity": source_identity,
                    "source_object": fqcn,
                    "role": "INTERNAL_CONFIGURATION_FIELD",
                    "file": property_rel,
                    "line": line_no,
                    "config_prefix": prefix,
                    "evidence_path": evidence_path,
                }
    return sorted(
        facts.values(),
        key=lambda fact: (fact["source_identity"].casefold(), fact["evidence_path"].casefold()),
    )


def _scan_versioned_java_rule_origin_facts(model: dict) -> list[dict]:
    """Prove mapping inputs populated by deterministic, versioned Java rules.

    The scanner deliberately accepts only production ``@Builder`` models whose
    mapped member is assigned exclusively from literals, enum/static constants,
    or ``getValue()`` calls on those constants.  One dynamic assignment anywhere
    in the current production code invalidates that member as an internal-origin
    fact.  This fail-closed rule prevents request data and local variables from
    being mislabeled as values created by POM.
    """
    model_root = Path(str(model.get("root") or ""))
    repos_root = model_root if (model_root / "api-source").exists() else model_root / "pom-repos"
    workspace_root = repos_root.parent if repos_root.name.lower() == "pom-repos" else model_root
    if not repos_root.exists():
        return []

    production_java = sorted(
        path for path in repos_root.rglob("*.java")
        if "src/main/java" in path.as_posix().casefold()
    )
    package_pattern = re.compile(r"^\s*package\s+([A-Za-z0-9_.]+)\s*;", re.MULTILINE)
    class_pattern = re.compile(r"\bclass\s+([A-Za-z_$][A-Za-z0-9_$]*)\b")
    member_pattern = re.compile(
        r"^\s*(?P<annotations>(?:@[A-Za-z0-9_$.]+(?:\([^)]*\))?\s*)*)"
        r"(?:(?:public|protected|private|static|final|transient|volatile)\s+)*"
        r"(?P<type>[A-Za-z_$][A-Za-z0-9_$.<>,?\[\] ]*)\s+"
        r"(?P<name>[A-Za-z_$][A-Za-z0-9_$]*)\s*"
        r"(?:=\s*(?P<initializer>.+?))?;\s*$"
    )

    def brace_delta(line: str) -> int:
        # Sufficient for structural depth here: Java string/char literals are
        # removed before counting, so braces in constant text cannot interfere.
        scrubbed = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', "", line)
        return scrubbed.count("{") - scrubbed.count("}")

    def deterministic_expression(expression: str) -> bool:
        value = re.sub(r"/\*.*?\*/|//.*", "", expression, flags=re.DOTALL).strip()
        if not value:
            return False
        without_literals = re.sub(
            r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', "", value
        )
        identifiers = re.findall(r"[A-Za-z_$][A-Za-z0-9_$]*", without_literals)
        allowed_words = {"true", "false", "null", "getValue"}
        for identifier in identifiers:
            if identifier in allowed_words:
                continue
            if identifier.isupper() or identifier[:1].isupper():
                continue
            return False
        # Operators, punctuation and numeric suffixes are permitted, but object
        # creation, lambdas and method references are not versioned scalar rules.
        return not any(token in without_literals for token in ("new ", "->", "::"))

    def matching_parenthesis(text: str, opening: int) -> int | None:
        depth = 0
        quote = ""
        escaped = False
        for index in range(opening, len(text)):
            char = text[index]
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = ""
                continue
            if char in {'"', "'"}:
                quote = char
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    return index
        return None

    classes: dict[str, list[dict]] = defaultdict(list)
    for path in production_java:
        text = path.read_text(encoding="utf-8", errors="ignore")
        if not re.search(r"@(?:[A-Za-z0-9_$.]+\.)?Builder\b", text):
            continue
        package_match = package_pattern.search(text)
        class_match = class_pattern.search(text)
        if not package_match or not class_match:
            continue
        class_name = class_match.group(1)
        fqcn = f"{package_match.group(1)}.{class_name}"
        fields: dict[str, dict] = {}
        depth = 0
        pending_builder_default = False
        for line_no, line in enumerate(text.splitlines(), start=1):
            depth_before = depth
            depth += brace_delta(line)
            has_builder_default = bool(
                re.search(r"@(?:[A-Za-z0-9_$.]+\.)?Builder\.Default\b", line)
            )
            if depth_before == 1 and has_builder_default and ";" not in line:
                pending_builder_default = True
                continue
            if depth_before != 1:
                continue
            member_match = member_pattern.match(line)
            if not member_match or "(" in member_match.group("type"):
                pending_builder_default = False
                continue
            name = member_match.group("name")
            initializer = str(member_match.group("initializer") or "").strip()
            annotations = str(member_match.group("annotations") or "")
            fields[name] = {
                "line": line_no,
                "field_type": str(member_match.group("type") or "").strip(),
                "initializer": initializer,
                "builder_default": pending_builder_default or "Builder.Default" in annotations,
            }
            pending_builder_default = False
        if fields:
            classes[class_name].append({
                "fqcn": fqcn,
                "fields": fields,
                "path": path,
            })

    # Each observation is retained so a single dynamic use makes the result
    # ineligible instead of being hidden by one deterministic assignment.
    observations: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for definitions in classes.values():
        for definition in definitions:
            for member, field in definition["fields"].items():
                initializer = field["initializer"]
                if initializer and field["builder_default"]:
                    observations[(definition["fqcn"], member)].append({
                        "deterministic": deterministic_expression(initializer),
                        "expression": initializer,
                        "path": definition["path"],
                        "line": field["line"],
                        "kind": "BUILDER_DEFAULT",
                    })

    for path in production_java:
        text = path.read_text(encoding="utf-8", errors="ignore")
        for simple_name, definitions in classes.items():
            if len(definitions) != 1:
                continue
            definition = definitions[0]
            start_pattern = re.compile(rf"\b{re.escape(simple_name)}\s*\.\s*builder\s*\(\s*\)")
            for start_match in start_pattern.finditer(text):
                cursor = start_match.end()
                while cursor < len(text):
                    whitespace = re.match(r"\s*", text[cursor:])
                    cursor += len(whitespace.group(0)) if whitespace else 0
                    if cursor >= len(text) or text[cursor] == ";":
                        break
                    call_match = re.match(
                        r"\.\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\(", text[cursor:]
                    )
                    if not call_match:
                        cursor += 1
                        continue
                    method = call_match.group(1)
                    opening = cursor + call_match.end() - 1
                    closing = matching_parenthesis(text, opening)
                    if closing is None:
                        break
                    if method == "build":
                        break
                    if method in definition["fields"]:
                        expression = text[opening + 1:closing].strip()
                        observations[(definition["fqcn"], method)].append({
                            "deterministic": deterministic_expression(expression),
                            "expression": re.sub(r"\s+", " ", expression),
                            "path": path,
                            "line": text.count("\n", 0, cursor) + 1,
                            "kind": "BUILDER_ASSIGNMENT",
                        })
                    cursor = closing + 1

    facts: list[dict] = []
    definitions_by_fqcn = {
        definition["fqcn"]: definition
        for definitions in classes.values() for definition in definitions
    }
    for (fqcn, member), member_observations in observations.items():
        if not member_observations or not all(item["deterministic"] for item in member_observations):
            continue
        definition = definitions_by_fqcn[fqcn]
        evidence_parts = []
        for item in member_observations:
            rel = item["path"].relative_to(workspace_root).as_posix()
            evidence_parts.append(
                f"{rel}:{item['line']} {item['kind']}={item['expression']}"
            )
        declaration = definition["fields"][member]
        declaration_rel = definition["path"].relative_to(workspace_root).as_posix()
        facts.append({
            "field_name": member,
            "field_type": declaration.get("field_type") or "",
            "source_identity": f"{fqcn}.{member}",
            "source_object": fqcn,
            "role": "INTERNAL_VERSIONED_RULE_FIELD",
            "file": declaration_rel,
            "line": declaration["line"],
            "assignment_count": len(member_observations),
            "evidence_path": "; ".join(sorted(set(evidence_parts))),
        })
    return sorted(facts, key=lambda fact: fact["source_identity"].casefold())


def _candidate_relation(role: str, evidence_type: str) -> str:
    marker = f"{role} {evidence_type}".upper()
    if "MAPPING_CHAIN" in marker or "MAPSTRUCT" in marker:
        return "VALUE_PRESERVING_MAP"
    if "CONFIGURATION" in marker or "VERSIONED_RULE" in marker or "INTERNAL_VALUE_CREATION" in marker:
        return "CREATE_INTERNAL"
    if "RESPONSE" in marker or "ENRICH" in marker:
        return "DIRECT_RESPONSE_SOURCE"
    if "INBOUND" in marker or "RECEIVE" in marker or "REQUEST_EXAMPLE" in marker:
        return "DIRECT_INBOUND_RECEIVE"
    if "OBJECT_MEMBER" in marker or "MEMBER_POPULATION" in marker:
        return "MEMBER_POPULATION_ONLY"
    return "SOURCE_CANDIDATE"


def _apply_source_fact(
    life: dict, *, system: str, role: str, stage: str, evidence_type: str,
    evidence_path: str, row: dict, step: dict, relation: str = "",
) -> None:
    life["source_systems"].add(system)
    life["source_roles"].add(role)
    life["source_stages"].add(stage)
    life["source_evidence_types"].add(evidence_type)
    life["source_evidence_paths"].add(evidence_path)
    context = life["system_contexts"][system]
    context["source_roles"].add(role)
    context["source_stages"].add(stage)
    context["source_evidence_types"].add(evidence_type)
    context["source_evidence_paths"].add(evidence_path)
    life["source_candidates"].append({
        "system": system, "role": role, "stage": stage,
        "sequence": int(step.get("sequence") or 0),
        "evidence_type": evidence_type, "evidence_path": evidence_path,
        "confidence": float(row.get("confidence") or step.get("confidence") or 0),
        "relation": relation or _candidate_relation(role, evidence_type),
    })
    _touch_lifecycle(life, row, step, system)


def _reject_source_fact(
    life: dict, *, system: str, role: str, stage: str, evidence_type: str,
    evidence_path: str, row: dict, step: dict, reason: str, relation: str = "",
    source_identity: str = "", target_identity: str = "",
) -> None:
    """Retain a value-flow hypothesis without allowing it into origin truth."""
    signature = (
        system, role, stage, int(step.get("sequence") or 0), evidence_type,
        evidence_path, reason, relation, source_identity, target_identity,
    )
    signatures = life.setdefault("_rejected_source_signatures", set())
    if signature in signatures:
        return
    signatures.add(signature)
    life["rejected_source_candidates"].append({
        "system": system,
        "role": role,
        "stage": stage,
        "sequence": int(step.get("sequence") or 0),
        "evidence_type": evidence_type,
        "evidence_path": evidence_path,
        "confidence": float(row.get("confidence") or step.get("confidence") or 0),
        "relation": relation or _candidate_relation(role, evidence_type),
        "source_identity": source_identity,
        "target_identity": target_identity,
        "decision": "REJECTED",
        "rejection_reason": reason,
    })


def _source_candidate_decisions(life: dict) -> tuple[list[dict], list[dict]]:
    """Return publishable source candidates and machine-readable rejections.

    Filtering is semantic and deterministic.  Confidence is audit metadata; it
    never chooses between incompatible origins.
    """
    candidates = [dict(item) for item in life.get("source_candidates") or []]
    rejected = [dict(item) for item in life.get("rejected_source_candidates") or []]
    authoritative = [
        item for item in candidates
        if "JAVA_EXACT_OBJECT_MEMBER_CREATION" not in str(item.get("evidence_type") or "")
    ]
    earliest_authoritative = min(
        (
            int(item.get("sequence") or 0) if int(item.get("sequence") or 0) else 10**9
            for item in authoritative
        ),
        default=None,
    )
    accepted = []
    for item in candidates:
        evidence_type = str(item.get("evidence_type") or "")
        sequence = int(item.get("sequence") or 0) if int(item.get("sequence") or 0) else 10**9
        if (
            earliest_authoritative is not None
            and "JAVA_EXACT_OBJECT_MEMBER_CREATION" in evidence_type
            and sequence > earliest_authoritative
        ):
            rejected.append({
                **item,
                "decision": "REJECTED",
                "rejection_reason": "REJECTED_LATER_MEMBER_POPULATION_AFTER_EARLIER_SOURCE",
                "relation": item.get("relation") or "MEMBER_POPULATION_ONLY",
            })
            continue
        accepted.append({
            **item,
            "decision": "ACCEPTED_CANDIDATE",
            "rejection_reason": "",
            "relation": item.get("relation") or _candidate_relation(
                str(item.get("role") or ""), evidence_type,
            ),
        })
    return accepted, rejected


def _effective_source_candidates(life: dict) -> list[dict]:
    """Drop later object-copy pseudo-origins when an upstream source exists.

    ``new Dto().id(existing.getId())`` proves construction and mapping, but it
    cannot replace an earlier explicit request/response/config/enrichment
    source for the same scoped field identity.  Equal-stage creation variants
    remain untouched so context-dependent adapter contracts keep their current
    fail-closed behaviour.
    """
    accepted, _rejected = _source_candidate_decisions(life)
    return accepted


def _resolve_source(life: dict) -> dict:
    """Resolve a deterministic origin and retain the complete ordered chain."""
    unique: dict[tuple, dict] = {}
    for candidate in _effective_source_candidates(life):
        key = (
            candidate.get("system"), candidate.get("role"), candidate.get("stage"),
            int(candidate.get("sequence") or 0), candidate.get("evidence_type"),
            candidate.get("evidence_path"),
        )
        unique[key] = candidate
    candidates = sorted(
        unique.values(),
        key=lambda item: (
            int(item.get("sequence") or 0) if int(item.get("sequence") or 0) else 10**9,
            str(item.get("stage") or "").casefold(), str(item.get("system") or "").casefold(),
        ),
    )
    def support_metrics(items: list[dict]) -> dict:
        evidence_types = {
            str(item.get("evidence_type") or "").split("::", 1)[0]
            for item in items if str(item.get("evidence_type") or "")
        }
        evidence_paths = {
            str(item.get("evidence_path") or "")
            for item in items if str(item.get("evidence_path") or "")
        }
        return {
            "source_supporting_fact_count": len(items),
            "source_evidence_family_count": len(evidence_types),
            "source_evidence_path_count": len(evidence_paths),
            "source_evidence_families": _join(evidence_types),
        }
    def provenance_candidate_audit(items: list[dict] | None = None) -> dict:
        """Expose useful candidates without promoting them to a proven origin."""
        if items is not None:
            systems = _uniq(item.get("system") for item in items)
            basis = _join(
                f"{item.get('system')}: {item.get('evidence_type') or 'source evidence'} @ "
                f"{item.get('evidence_path') or item.get('stage') or 'unknown path'}"
                for item in items
            )
            return {
                "source_provenance_candidate_systems": systems,
                "source_provenance_candidate_basis": basis,
            }
        systems = sorted({
            str(system)
            for system in (
                *life.get("system_contexts", {}).keys(),
                *life.get("transforms", {}).keys(),
                *life.get("targets", {}).keys(),
            )
            if str(system) and not str(system).startswith("UNRESOLVED_SYSTEM::")
        }, key=str.casefold)
        basis_parts = []
        for system in systems:
            signals = []
            transformations = life.get("transforms", {}).get(system) or set()
            context = life.get("system_contexts", {}).get(system) or {}
            if transformations:
                signals.append(f"exact mapping/transform ({len(transformations)})")
            evidence_count = len(context.get("evidence") or [])
            if evidence_count:
                signals.append(f"exact field touchpoint ({evidence_count})")
            if system in (life.get("targets") or {}):
                signals.append("outbound target")
            if signals:
                basis_parts.append(f"{system}: {', '.join(signals)}")
        return {
            "source_provenance_candidate_systems": _join(systems),
            "source_provenance_candidate_basis": _join(basis_parts),
        }
    if candidates:
        earliest_sequence = min(
            (int(item.get("sequence") or 0) if int(item.get("sequence") or 0) else 10**9)
            for item in candidates
        )
        earliest = [
            item for item in candidates
            if (int(item.get("sequence") or 0) if int(item.get("sequence") or 0) else 10**9) == earliest_sequence
        ]
        earliest_systems = _uniq(item.get("system") for item in earliest)
        chain_parts = []
        chain_nodes = set()
        for item in candidates:
            chain_node = (
                int(item.get("sequence") or 0), str(item.get("system") or ""),
                str(item.get("role") or ""), str(item.get("stage") or ""),
            )
            if chain_node in chain_nodes:
                continue
            chain_nodes.add(chain_node)
            chain_parts.append(
                f"{item.get('sequence') or '?'}:{item.get('system')} [{item.get('role')}] @ {item.get('stage')}"
            )
        chain = " -> ".join(chain_parts)
        unresolved_systems = [system for system in earliest_systems if system.startswith("UNRESOLVED_SYSTEM::")]
        if unresolved_systems:
            return {
                "origin_system": "UNRESOLVED_EVIDENCE_GAP",
                "origin_basis": "Unresolved system identity in source evidence",
                "origin_step": _join(item.get("stage") for item in earliest),
                "origin_sequence": 0 if earliest_sequence == 10**9 else earliest_sequence,
                "origin_role": "",
                "origin_evidence_type": "",
                "origin_evidence_path": "",
                "source_resolution_status": "UNRESOLVED_SYSTEM_IDENTITY",
                "source_resolution_reason": "A forrásevidence rendszerneve nem oldható fel egyetlen aktuális katalógusrendszerre sem.",
                "source_chain": chain,
                "source_candidate_count": len(candidates),
                "source_conflicts": _join(unresolved_systems),
                "source_evidence_grade": "GAP",
                "source_confidence": 0.0,
                **provenance_candidate_audit(earliest),
                **support_metrics(earliest),
            }
        if len(earliest_systems) > 1:
            exact_context_variants = all(
                any(
                    marker in str(item.get("evidence_type") or "")
                    for marker in (
                        "MAVEN_CODEGEN_MODEL_PACKAGE_BINDING",
                        "JAVA_EXACT_OBJECT_MEMBER_CREATION",
                    )
                )
                for item in earliest
            )
            variant_text = _join(
                f"{item.get('system')} @ {item.get('stage')} <- {item.get('evidence_path')}"
                for item in earliest
            )
            conflicts = _join(
                f"{item.get('system')} @ {item.get('stage')} ({item.get('evidence_type')})"
                for item in earliest
            )
            return {
                "origin_system": "UNRESOLVED_EVIDENCE_GAP",
                "origin_systems": "",
                "origin_cardinality": "ABSTAINED_EVIDENCE_CONFLICT",
                "origin_variant_count": len(earliest_systems),
                "origin_variants": variant_text,
                "origin_basis": (
                    "Exact candidates require missing branch/operation scope"
                    if exact_context_variants else "Conflicting same-stage source evidence"
                ),
                "origin_step": _join(item.get("stage") for item in earliest),
                "origin_sequence": 0 if earliest_sequence == 10**9 else earliest_sequence,
                "origin_role": "",
                "origin_evidence_type": "",
                "origin_evidence_path": "",
                "source_resolution_status": (
                    "UNRESOLVED_CONTEXT_SCOPE_CONFLICT"
                    if exact_context_variants else "UNRESOLVED_EVIDENCE_CONFLICT"
                ),
                "source_resolution_reason": (
                    "Azonos legkorábbi fázisra több eltérő forrásrendszer rendelkezik bizonyítékkal; "
                    "a jelenlegi lifecycle-scope nem tartalmaz olyan branch/operation dimenziót, amely "
                    "egyetlen origint bizonyítana, ezért nincs önkényes vagy confidence-alapú kiválasztás."
                ),
                "source_chain": chain,
                "source_candidate_count": len(candidates),
                "source_conflicts": conflicts,
                "source_evidence_grade": "CONFLICT",
                "source_confidence": 0.0,
                **provenance_candidate_audit(earliest),
                **support_metrics(earliest),
            }
        primary = earliest[0]
        primary_support = [item for item in candidates if item.get("system") == primary.get("system")]
        systems = _uniq(item.get("system") for item in candidates)
        configuration_origin = (
            "INTERNAL_CONFIGURATION_FIELD" in str(primary.get("role") or "")
            or "SPRING_CONFIGURATION_BINDING" in str(primary.get("evidence_type") or "")
        )
        java_rule_origin = (
            "INTERNAL_VERSIONED_RULE_FIELD" in str(primary.get("role") or "")
            or "JAVA_VERSIONED_RULE_ASSIGNMENT" in str(primary.get("evidence_type") or "")
        )
        java_creation_origin = (
            "INTERNAL_JAVA_VALUE_CREATION" in str(primary.get("role") or "")
            or "JAVA_EXACT_INTERNAL_VALUE_CREATION" in str(primary.get("evidence_type") or "")
        )
        status = (
            "RESOLVED_EXACT_INTERNAL_CONFIGURATION"
            if len(systems) == 1 and configuration_origin
            else "RESOLVED_EXACT_INTERNAL_CODE_RULE"
            if len(systems) == 1 and java_rule_origin
            else "RESOLVED_EXACT_INTERNAL_JAVA_CREATION"
            if len(systems) == 1 and java_creation_origin
            else "RESOLVED_EXACT_EXTERNAL" if len(systems) == 1
            else "RESOLVED_ORDERED_SOURCE_CHAIN"
        )
        source_confidence = float(primary.get("confidence") or 0)
        return {
            "origin_system": primary.get("system") or "UNRESOLVED_EVIDENCE_GAP",
            "origin_systems": primary.get("system") or "",
            "origin_cardinality": "SINGLE_PROVEN_ORIGIN",
            "origin_variant_count": 1,
            "origin_variants": "",
            "origin_basis": f"{primary.get('evidence_type')} evidence",
            "origin_step": primary.get("stage") or "",
            "origin_sequence": int(primary.get("sequence") or 0),
            "origin_role": primary.get("role") or "",
            "origin_evidence_type": primary.get("evidence_type") or "",
            "origin_evidence_path": primary.get("evidence_path") or "",
            "source_resolution_status": status,
            "source_resolution_reason": (
                "A mező verziózott belső konfigurációból származik; a Spring binding, a Java property és a YAML-kulcs együtt bizonyítja."
                if status == "RESOLVED_EXACT_INTERNAL_CONFIGURATION"
                else "A mező értékét a verziózott Java szabálytábla kizárólag literálból, enum- vagy statikus konstansból képezi; dinamikus hozzárendelés nem volt elfogadható."
                if status == "RESOLVED_EXACT_INTERNAL_CODE_RULE"
                else "A mező teljes target identityjét a production Java kód egzakt literálból vagy generált azonosítóból hozza létre; downstream DTO-populáció nem minősült originnek."
                if status == "RESOLVED_EXACT_INTERNAL_JAVA_CREATION"
                else "Egyetlen külső forrásrendszerhez tartozó, közvetlen statikus bizonyíték."
                if status == "RESOLVED_EXACT_EXTERNAL"
                else "A legkorábbi bizonyított külső forrás az origin; a későbbi dúsító/válaszforrások sorrendben megmaradnak."
            ),
            "source_chain": chain,
            "source_candidate_count": len(candidates),
            "source_conflicts": "",
            "source_evidence_grade": (
                "HIGH" if status in {"RESOLVED_EXACT_EXTERNAL", "RESOLVED_EXACT_INTERNAL_CONFIGURATION", "RESOLVED_EXACT_INTERNAL_CODE_RULE", "RESOLVED_EXACT_INTERNAL_JAVA_CREATION"} and source_confidence >= 0.9
                else "MEDIUM" if source_confidence >= 0.65
                else "LOW"
            ),
            "source_confidence": source_confidence,
            "source_provenance_candidate_systems": "",
            "source_provenance_candidate_basis": "",
            **support_metrics(primary_support),
        }
    first = life.get("first")
    return {
        "origin_system": "UNRESOLVED_EVIDENCE_GAP",
        "origin_systems": "",
        "origin_cardinality": "ABSTAINED_EVIDENCE_GAP",
        "origin_variant_count": 0,
        "origin_variants": "",
        "origin_basis": "No direct external or internal-origin evidence",
        "origin_step": first[1] if first else "",
        "origin_sequence": first[2] if first else 0,
        "origin_role": "",
        "origin_evidence_type": "",
        "origin_evidence_path": "",
        "source_resolution_status": "UNRESOLVED_SOURCE_EVIDENCE_GAP",
        "source_resolution_reason": "A mező első statikus előfordulása ismert, de nincs közvetlen bizonyíték arra, hogy külső forrásból vagy belső képzésből származik; ezért nincs kitalált origin.",
        "source_chain": f"{first[2]}:first static occurrence @ {first[1]}" if first else "",
        "source_candidate_count": 0,
        "source_conflicts": "",
        "source_evidence_grade": "GAP",
        "source_confidence": 0.0,
        **provenance_candidate_audit(),
        **support_metrics([]),
    }


def _affected_system_profile(life: dict, source_resolution: dict) -> dict:
    """Build one evidence-backed, role-qualified system impact chain."""
    origin_systems = set(
        _uniq(str(source_resolution.get("origin_systems") or source_resolution.get("origin_system") or "").split(" | "))
    )
    systems = {
        str(system)
        for system in (
            *life.get("system_contexts", {}).keys(),
            *life.get("source_systems", set()),
            *life.get("targets", {}).keys(),
            *life.get("transforms", {}).keys(),
        )
        if str(system) and not str(system).startswith("UNRESOLVED_SYSTEM::")
    }
    unresolved_identities = sorted({
        str(system)
        for system in (
            *life.get("system_contexts", {}).keys(), *life.get("source_systems", set())
        )
        if str(system).startswith("UNRESOLVED_SYSTEM::")
    }, key=str.casefold)
    entries = []
    for system in systems:
        context = life.get("system_contexts", {}).get(system) or _new_system_context()
        roles = set()
        if system in origin_systems and str(source_resolution.get("source_resolution_status") or "").startswith("RESOLVED"):
            roles.add("TECHNICAL_DATA_OWNER")
        source_roles = context.get("source_roles") or set()
        if source_roles & {"ENRICHMENT_LOOKUP_FIELD", "ENRICHED_OUTPUT_FIELD"}:
            roles.add("ENRICHMENT_SOURCE")
        elif source_roles:
            roles.add("SOURCE_SYSTEM")
        if system in life.get("targets", {}):
            roles.add("TARGET_SYSTEM")
        if system in life.get("transforms", {}):
            roles.add("TRANSFORMER")
        if not roles:
            roles.add("TOUCHPOINT")
        steps = sorted(context.get("steps", {}).values(), key=lambda item: (item[0] or 10**9, item[1].casefold()))
        sequence = min((int(item[0] or 0) for item in steps), default=10**9)
        stage = _join(item[1] for item in steps)
        entries.append({"system": system, "roles": sorted(roles), "sequence": sequence, "stage": stage})
    entries.sort(key=lambda item: (item["sequence"] if item["sequence"] else 10**9, item["system"].casefold()))
    role_text = " | ".join(
        f"{item['system']}={'/'.join(item['roles'])}" for item in entries
    )
    chain = " -> ".join(
        f"{item['system']} [{'/'.join(item['roles'])}]" + (f" @ {item['stage']}" if item["stage"] else "")
        for item in entries
    )
    if unresolved_identities:
        impact_status = "PARTIAL_UNRESOLVED_SYSTEM_IDENTITY"
    elif entries:
        impact_status = "EVIDENCE_BACKED_COMPLETE_FOR_CURRENT_SNAPSHOT"
    else:
        impact_status = "UNRESOLVED_SYSTEM_IMPACT_EVIDENCE_GAP"
    return {
        "affected_systems": _join(item["system"] for item in entries),
        "affected_system_count": len(entries),
        "affected_system_roles": role_text,
        "system_impact_chain": chain,
        "system_impact_status": impact_status,
        "unresolved_system_identities": _join(unresolved_identities),
    }


def _data_owner_profile(source_resolution: dict) -> dict:
    """Expose technical provenance without claiming governance ownership."""
    status = str(source_resolution.get("source_resolution_status") or "")
    resolved = status.startswith("RESOLVED")
    role = str(source_resolution.get("origin_role") or "")
    if status == "RESOLVED_CONTEXT_DEPENDENT_SOURCE_VARIANTS":
        owner_status = "PROVEN_CONTEXT_DEPENDENT_TECHNICAL_OWNERS"
        owner_kind = "CONTEXT_DEPENDENT_PROVEN_ORIGIN"
    elif not resolved:
        owner_status = "CONFLICT_NO_OWNER_SELECTED" if "CONFLICT" in status else "EVIDENCE_GAP_NO_OWNER_SELECTED"
        owner_kind = ""
    elif role == "INTERNAL_CONFIGURATION_FIELD":
        owner_status = "PROVEN_TECHNICAL_DATA_OWNER"
        owner_kind = "INTERNAL_VERSIONED_CONFIGURATION_ORIGIN"
    elif "INTERNAL_VERSIONED_RULE_FIELD" in role:
        owner_status = "PROVEN_TECHNICAL_DATA_OWNER"
        owner_kind = "INTERNAL_VERSIONED_CODE_RULE_ORIGIN"
    elif "INTERNAL_JAVA_VALUE_CREATION" in role:
        owner_status = "PROVEN_TECHNICAL_DATA_OWNER"
        owner_kind = "INTERNAL_LITERAL_OR_GENERATED_VALUE_ORIGIN"
    elif "ENRICH" in role:
        owner_status = "PROVEN_TECHNICAL_DATA_OWNER"
        owner_kind = "ENRICHMENT_ORIGIN"
    elif role.startswith("MAPPED_FROM_"):
        owner_status = "PROVEN_TECHNICAL_DATA_OWNER_VIA_MAPPING_CHAIN"
        owner_kind = "PROPAGATED_ORIGIN"
    elif "RESPONSE" in role:
        owner_status = "PROVEN_TECHNICAL_DATA_OWNER"
        owner_kind = "EXTERNAL_RESPONSE_ORIGIN"
    elif "INBOUND" in role or "RECEIVE" in role:
        owner_status = "PROVEN_TECHNICAL_DATA_OWNER"
        owner_kind = "EXTERNAL_PAYLOAD_ORIGIN"
    else:
        owner_status = "PROVEN_TECHNICAL_DATA_OWNER"
        owner_kind = "STATIC_ORIGIN"
    return {
        "data_owner_system": str(source_resolution.get("origin_system") or "") if resolved else "",
        "data_owner_kind": owner_kind,
        "data_owner_status": owner_status,
        "data_owner_role": role if resolved else "",
        "data_owner_evidence_type": str(source_resolution.get("origin_evidence_type") or "") if resolved else "",
        "data_owner_evidence_path": str(source_resolution.get("origin_evidence_path") or "") if resolved else "",
    }


def _stable_contract_id(prefix: str, *parts: Any) -> str:
    """Return a deterministic identifier for a snapshot read-model record."""
    payload = "\x1f".join(str(part or "") for part in parts)
    return f"{prefix}-{hashlib.sha256(payload.encode('utf-8')).hexdigest()[:20]}"


def _canonical_truth_context(row: dict) -> dict:
    """Keep every namespace that can make two equal leaf names different."""
    direction = str(row.get("direction") or "INTERNAL").upper()
    mapping_side = ""
    if row.get("mapping_source") and row.get("mapping_target"):
        mapping_side = "SOURCE_AND_TARGET"
    elif row.get("mapping_source"):
        mapping_side = "SOURCE"
    elif row.get("mapping_target"):
        mapping_side = "TARGET"
    operation = " ".join(
        value for value in (
            str(row.get("endpoint_method") or "").upper(),
            str(row.get("endpoint_path") or ""),
        ) if value
    )
    return {
        "object_or_dto": str(row.get("object_name") or "UNSCOPED_OBJECT"),
        "field_path": str(row.get("field_identity") or row.get("field_name") or ""),
        "array_aware_path": _canonical_path(row.get("field_identity") or row.get("field_name")),
        "mapping_side": mapping_side or "NOT_APPLICABLE",
        "order_category": str(row.get("order_category") or "UNSCOPED_CATEGORY"),
        "step": str(row.get("step_name") or "UNSCOPED_STEP"),
        "milestone": str(row.get("milestone") or "NOT_APPLICABLE"),
        "integration": str(row.get("integration") or "UNSCOPED_INTEGRATION"),
        "operation": operation or "UNSCOPED_OPERATION",
        "direction": direction,
        "response_status": str(row.get("response_status") or "NOT_CAPTURED_IN_FIELD_ROW"),
        "scope": TRUTH_SCOPE,
    }


def _evidence_family(value: Any) -> str:
    text = str(value or "").upper()
    if "OPENAPI" in text or "SWAGGER" in text:
        return "OPENAPI"
    if "ORDER_" in text or "ORDER EXAMPLE" in text:
        return "ORDER_PROFILE"
    if "BPMN" in text or text.endswith(".BPMN") or text.endswith(".SVG"):
        return "BPMN"
    if "CONFIG" in text or "APPLICATION.YML" in text or "APPLICATION.YAML" in text:
        return "CONFIG"
    if "CURATED" in text or "CODE_TRUTH" in text:
        return "CURATED"
    if "JAVA" in text or text.endswith(".JAVA"):
        return "JAVA_CODE"
    return "SCANNER"


def _evidence_grade(family: str, path: str, confidence: float) -> str:
    if not path:
        return "UNVERIFIED"
    if family in {"OPENAPI", "JAVA_CODE"} and confidence >= 0.85:
        return "A"
    if family in {"BPMN", "CONFIG", "CURATED"} and confidence >= 0.75:
        return "B"
    if family == "ORDER_PROFILE":
        return "C"
    if confidence > 0:
        return "D"
    return "UNVERIFIED"


def _normalise_fact_path(raw: Any, family: str) -> str:
    value = str(raw or "").strip()
    if not value:
        return ""
    if family == "OPENAPI" and ":" in value:
        _, location = value.split(":", 1)
        return location if location.startswith("Swaggers/") else f"Swaggers/{location}"
    if family == "ORDER_PROFILE":
        pointer = value.rsplit(":", 1)[-1]
        return f"orders/[value-free-profiles]#{pointer}"
    if family == "JAVA_CODE" and not value.startswith(("pom-repos/", "_lineage_output/")):
        return f"pom-repos/{value}"
    return value


def _read_repository_commit(repository_root: Path) -> str:
    """Read one repository HEAD without invoking Git or mutating the checkout."""
    git_marker = repository_root / ".git"
    if not git_marker.exists():
        return ""
    git_dir = git_marker
    if git_marker.is_file():
        marker = git_marker.read_text(encoding="utf-8", errors="ignore").strip()
        if not marker.lower().startswith("gitdir:"):
            return ""
        git_dir = (repository_root / marker.split(":", 1)[1].strip()).resolve()
    head_path = git_dir / "HEAD"
    if not head_path.is_file():
        return ""
    head = head_path.read_text(encoding="utf-8", errors="ignore").strip()
    if re.fullmatch(r"[0-9a-fA-F]{40,64}", head):
        return head.lower()
    if not head.startswith("ref:"):
        return ""
    reference = head.split(":", 1)[1].strip()
    loose = git_dir / Path(reference)
    if loose.is_file():
        value = loose.read_text(encoding="utf-8", errors="ignore").strip()
        return value.lower() if re.fullmatch(r"[0-9a-fA-F]{40,64}", value) else ""
    packed = git_dir / "packed-refs"
    if packed.is_file():
        for line in packed.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith(("#", "^")):
                continue
            parts = line.split()
            if len(parts) == 2 and parts[1] == reference and re.fullmatch(r"[0-9a-fA-F]{40,64}", parts[0]):
                return parts[0].lower()
    return ""


def _repository_snapshot_commits(workspace_root: Any) -> dict[str, str]:
    root = Path(str(workspace_root or ""))
    candidates_root = root / "pom-repos" if (root / "pom-repos").is_dir() else root
    if not candidates_root.is_dir():
        return {}
    result = {}
    for path in candidates_root.iterdir():
        if not path.is_dir():
            continue
        commit = _read_repository_commit(path)
        if commit:
            result[path.name] = commit
    root_commit = _read_repository_commit(root)
    if root_commit:
        result[root.name] = root_commit
    return result


def _fact_location(raw_path: str, row: dict) -> tuple[str, int, str]:
    """Extract the first exact file/line/repository anchor from a fact path."""
    normalized = str(raw_path or "")
    match = re.search(
        r"(?P<file>(?:pom-repos/)?[A-Za-z0-9_./@()\- ]+?\.(?:java|kt|xml|bpmn|ya?ml|json)):(?P<line>\d+)",
        normalized,
        re.I,
    )
    file_path = str(match.group("file") if match else "").strip()
    line = int(match.group("line")) if match else 0
    if not file_path:
        file_path = next((part.strip() for part in str(row.get("file") or "").split(" | ") if part.strip()), "")
        line = int(row.get("line") or 0)
    path_parts = file_path.replace("\\", "/").split("/")
    repository = ""
    if "pom-repos" in path_parts:
        index = path_parts.index("pom-repos")
        repository = path_parts[index + 1] if len(path_parts) > index + 1 else ""
    elif path_parts and path_parts[0] not in {"Swaggers", "orders", "_lineage_output"}:
        repository = path_parts[0]
    if not repository:
        repository = next((part.strip() for part in str(row.get("repo") or "").split(" | ") if part.strip()), "")
    return file_path, line, repository


def _build_truth_contract(
    rows: list[dict], workspace_root: Any = "",
) -> tuple[list[dict], list[dict], list[dict]]:
    """Materialise observed facts separately from fail-closed resolved claims.

    The scanner/read-model row remains the input candidate. Evidence facts only
    describe an actual relative path and claim. The truth claim is a separate
    derived record and explicitly abstains when the row contains a gap or a
    conflict. No raw ProductOrder value is copied into either record.
    """
    repository_commits = _repository_snapshot_commits(workspace_root)
    contexts: dict[str, dict] = {}
    facts: dict[str, dict] = {}
    claims: list[dict] = []
    for row in rows:
        context = _canonical_truth_context(row)
        context_id = _stable_contract_id("ctx", *context.values())
        contexts[context_id] = {"context_id": context_id, **context}
        observed_at = str(row.get("snapshot_generated_at") or "")
        confidence = max(
            float(row.get("source_confidence") or 0),
            float(row.get("type_confidence") or 0),
            float(row.get("confidence") or 0),
        )
        candidates: list[dict] = []
        source_path = str(row.get("source_evidence_path") or "")
        if source_path:
            candidates.append({
                "authority": str(row.get("source_evidence_type") or row.get("source_evidence_families") or "SCANNER"),
                "raw_path": source_path,
                "claim": f"Origin candidate: {row.get('origin_system') or row.get('source_resolution_status')}",
                "confidence": float(row.get("source_confidence") or confidence),
                "claim_type": "CLAIM_ORIGIN",
                "relation": "ORIGIN_CANDIDATE",
                "source_identity": "",
                "target_identity": str(row.get("field_identity") or row.get("field_name") or ""),
            })
        for item in str(row.get("type_length_evidence") or "").split(" | "):
            if item.strip():
                candidates.append({
                    "authority": item.split(":", 1)[0],
                    "raw_path": item,
                    "claim": f"Type/domain assertion: {row.get('type_evidence_assertions') or row.get('type_resolution_status')}",
                    "confidence": float(row.get("type_confidence") or confidence),
                    "claim_type": "CLAIM_CURRENT_TYPE",
                    "relation": "DECLARES_TYPE_OR_DOMAIN",
                    "source_identity": "",
                    "target_identity": str(row.get("field_identity") or row.get("field_name") or ""),
                })
        files = [item.strip() for item in str(row.get("file") or "").split(" | ") if item.strip()]
        for file_path in files:
            line = int(row.get("line") or 0)
            location = f"{file_path}:{line}" if line else file_path
            candidates.append({
                "authority": str(row.get("source_type") or "JAVA_CODE"),
                "raw_path": location,
                "claim": f"Field movement candidate: {str(row.get('evidence') or '')[:500]}",
                "confidence": float(row.get("confidence") or confidence),
                "claim_type": "CLAIM_FIELD_IDENTITY",
                "relation": "FIELD_MOVEMENT",
                "source_identity": str(row.get("mapping_source") or ""),
                "target_identity": str(row.get("mapping_target") or row.get("field_identity") or row.get("field_name") or ""),
            })
        fact_ids = []
        fact_ids_by_claim_type: dict[str, list[str]] = defaultdict(list)
        for candidate in candidates:
            authority = str(candidate.get("authority") or "")
            raw_path = str(candidate.get("raw_path") or "")
            fact_claim = str(candidate.get("claim") or "")
            fact_confidence = float(candidate.get("confidence") or 0)
            claim_type = str(candidate.get("claim_type") or "CLAIM_FIELD_IDENTITY")
            family = _evidence_family(f"{authority} {raw_path}")
            evidence_path = _normalise_fact_path(raw_path, family)
            if not evidence_path:
                continue
            file_path, line, repository = _fact_location(evidence_path, row)
            fact_id = _stable_contract_id(
                "fact", family, evidence_path, fact_claim, claim_type, context_id, TRUTH_SCOPE,
            )
            facts[fact_id] = {
                "evidence_id": fact_id,
                "fact_id": fact_id,
                "record_kind": "OBSERVED_FACT",
                "claim_type": claim_type,
                "evidence_family": family,
                "evidence_path": evidence_path,
                "claim": fact_claim,
                "repository": repository,
                "commit_sha": repository_commits.get(repository, ""),
                "file": file_path,
                "line_start": line,
                "line_end": line,
                "source_identity": str(candidate.get("source_identity") or ""),
                "target_identity": str(candidate.get("target_identity") or ""),
                "relation": str(candidate.get("relation") or "OBSERVED_FACT"),
                "observed_system_context": str(row.get("integration") or row.get("system") or ""),
                "context_id": context_id,
                "context": context,
                "grade": _evidence_grade(family, evidence_path, fact_confidence),
                "confidence": round(max(0.0, min(1.0, fact_confidence)), 4),
                "observed_at": observed_at,
                "scope": TRUTH_SCOPE,
                "evidence_scope": {
                    "order_category": str(row.get("order_category") or ""),
                    "step_id": str(row.get("identity_scoped_step_name") or row.get("step_name") or ""),
                    "operation_method": str(row.get("identity_scoped_endpoint_method") or row.get("endpoint_method") or ""),
                    "operation_path": str(row.get("identity_scoped_endpoint_path") or row.get("endpoint_path") or ""),
                },
                "raw_value_embedded": 0,
            }
            fact_ids.append(fact_id)
            fact_ids_by_claim_type[claim_type].append(fact_id)
        truth_status = str(row.get("truth_status") or "PARTIAL_STATIC_EVIDENCE_GAP")
        resolution_kind = (
            "ABSTAINED_CONFLICT" if truth_status == "STATIC_EVIDENCE_CONFLICT"
            else "ABSTAINED_GAP" if truth_status == "PARTIAL_STATIC_EVIDENCE_GAP"
            else "RESOLVED_CURRENT_STATIC_SNAPSHOT"
        )
        conflict_set_id = ""
        if row.get("truth_conflicts"):
            conflict_set_id = _stable_contract_id(
                "conflict", context_id, row.get("truth_conflicts"), TRUTH_SCOPE,
            )
        claim_id = _stable_contract_id(
            "claim", context_id, truth_status, row.get("truth_assertion"), TRUTH_SCOPE,
        )
        grade_rank = {"A": 5, "B": 4, "C": 3, "D": 2, "UNVERIFIED": 1}
        claim_grade = max(
            (str(facts[fact_id].get("grade") or "UNVERIFIED") for fact_id in set(fact_ids)),
            key=lambda value: grade_rank.get(value, 0),
            default="UNVERIFIED",
        )
        all_fact_ids = sorted(set(fact_ids))

        def basis(*claim_types: str) -> list[str]:
            selected = {
                fact_id
                for claim_type in claim_types
                for fact_id in fact_ids_by_claim_type.get(claim_type, [])
            }
            return sorted(selected or set(all_fact_ids))

        origin_status = str(row.get("source_resolution_status") or "UNRESOLVED_SOURCE_EVIDENCE_GAP")
        type_status = str(row.get("type_resolution_status") or "UNRESOLVED_TYPE_EVIDENCE_GAP")
        length_status = str(row.get("current_data_length_status") or "UNRESOLVED")
        claim_namespaces = {
            "CLAIM_FIELD_IDENTITY": {
                "value": str(row.get("field_identity") or row.get("field_name") or ""),
                "status": "PROVEN" if row.get("field_identity") else "IDENTITY_INCOMPLETE",
                "basis": basis("CLAIM_FIELD_IDENTITY"),
            },
            "CLAIM_CATEGORY_EXISTENCE": {
                "value": str(row.get("order_category") or ""),
                "status": "PROVEN" if row.get("order_category") else "CATEGORY_EVIDENCE_GAP",
                "basis": basis("CLAIM_FIELD_IDENTITY"),
            },
            "CLAIM_STEP_EXISTENCE": {
                "value": str(row.get("identity_scoped_step_name") or row.get("step_name") or ""),
                "status": str(row.get("process_scope_status") or "STEP_EVIDENCE_GAP"),
                "basis": basis("CLAIM_FIELD_IDENTITY"),
            },
            "CLAIM_OPERATION_BINDING": {
                "value": {
                    "method": str(row.get("identity_scoped_endpoint_method") or row.get("endpoint_method") or ""),
                    "path": str(row.get("identity_scoped_endpoint_path") or row.get("endpoint_path") or ""),
                },
                "status": (
                    "PROVEN" if row.get("identity_scoped_endpoint_path") or row.get("endpoint_path")
                    else "OPERATION_BINDING_EVIDENCE_GAP"
                ),
                "basis": basis("CLAIM_FIELD_IDENTITY"),
            },
            "CLAIM_ORIGIN": {
                "value": str(row.get("origin_system") or "") if origin_status.startswith("RESOLVED") else None,
                "status": origin_status,
                "basis": basis("CLAIM_ORIGIN"),
            },
            "CLAIM_OWNER": {
                "value": str(row.get("data_owner_system") or "") or None,
                "status": str(row.get("data_owner_status") or "EVIDENCE_GAP_NO_OWNER_SELECTED"),
                "basis": basis("CLAIM_ORIGIN"),
            },
            "CLAIM_CURRENT_TYPE": {
                "value": {
                    "type": str(row.get("detected_data_type") or "") or None,
                    "format": str(row.get("data_type_format") or "") or None,
                },
                "status": type_status,
                "basis": basis("CLAIM_CURRENT_TYPE"),
            },
            "CLAIM_DECLARED_LENGTH": {
                "value": {
                    "min": row.get("declared_min_length"),
                    "max": row.get("declared_max_length"),
                },
                "status": length_status,
                "basis": basis("CLAIM_CURRENT_TYPE"),
            },
            "CLAIM_OBSERVED_PROFILE": {
                "value": {
                    "min_length": row.get("observed_min_length"),
                    "max_length": row.get("observed_max_length"),
                    "documents": row.get("example_document_count"),
                    "coverage": row.get("example_document_coverage"),
                },
                "status": str(row.get("order_observation_status") or "OBSERVED_PROFILE_NOT_AVAILABLE"),
                "basis": basis("CLAIM_CURRENT_TYPE"),
            },
            "CLAIM_RECOMMENDATION": {
                "value": {
                    "type": str(row.get("suggested_data_type") or "") or None,
                    "max_length": row.get("suggested_max_length"),
                },
                "status": "RECOMMENDED" if row.get("suggested_data_type") or row.get("suggested_max_length") is not None else "NO_RECOMMENDATION",
                "basis": basis("CLAIM_CURRENT_TYPE"),
            },
            "CLAIM_AFFECTED_SYSTEM": {
                "value": _split_joined(row.get("affected_systems")),
                "status": str(row.get("system_impact_status") or "UNRESOLVED_SYSTEM_IMPACT_EVIDENCE_GAP"),
                "basis": basis("CLAIM_FIELD_IDENTITY", "CLAIM_ORIGIN"),
            },
        }
        namespace_summary = " | ".join(
            f"{claim_type}={claim.get('status') or 'UNRESOLVED'}"
            for claim_type, claim in claim_namespaces.items()
        )
        claims.append({
            "claim_id": claim_id,
            "record_kind": "RESOLVED_TRUTH_CLAIM",
            "resolution_kind": resolution_kind,
            "subject": str(row.get("field_identity") or row.get("field_name") or ""),
            "predicate": "HAS_CURRENT_STATIC_MULTI_SOURCE_TRUTH",
            "object": "" if resolution_kind.startswith("ABSTAINED") else str(row.get("truth_assertion") or ""),
            "candidate_summary": str(row.get("truth_assertion") or ""),
            "truth_status": truth_status,
            "context_id": context_id,
            "evidence_fact_ids": all_fact_ids,
            "claim_namespaces": claim_namespaces,
            "claim_namespace_count": len(claim_namespaces),
            "claim_namespace_summary": namespace_summary,
            "confidence": float(row.get("truth_confidence") or 0),
            "confidence_reason": str(row.get("truth_gaps") or row.get("truth_conflicts") or row.get("truth_evidence_families") or ""),
            "grade": "UNVERIFIED" if resolution_kind.startswith("ABSTAINED") else claim_grade,
            "conflict_set_id": conflict_set_id,
            "gaps": str(row.get("truth_gaps") or ""),
            "conflicts": str(row.get("truth_conflicts") or ""),
            "required_action": str(row.get("truth_required_action") or ""),
            "derivation_rule": "TRUTH_CONVERGENCE_FAIL_CLOSED_V2_7",
            "observed_at": observed_at,
            "scope": TRUTH_SCOPE,
            "raw_value_embedded": 0,
        })
        row["claim_id"] = claim_id
        row["canonical_context_id"] = context_id
        row["conflict_set_id"] = conflict_set_id
        row["evidence_fact_count"] = len(set(fact_ids))
    return (
        sorted(contexts.values(), key=lambda item: item["context_id"]),
        sorted(facts.values(), key=lambda item: item["evidence_id"]),
        sorted(claims, key=lambda item: item["claim_id"]),
    )


def _build_source_candidate_audit(
    lifecycles: dict[tuple[str, str], dict],
    truth_cache: dict[tuple[str, str], dict],
) -> list[dict]:
    """Materialise accepted, rejected and abstained origin hypotheses.

    This is an internal diagnostic read model.  It never participates in truth
    resolution and contains no raw business values.
    """
    audit_by_id: dict[str, dict] = {}
    for lifecycle_key, life in sorted(lifecycles.items(), key=lambda item: (item[0][0].casefold(), item[0][1])):
        category, identity_key = lifecycle_key
        identity = str(life.get("identity") or life.get("display") or identity_key)
        resolution = (truth_cache.get(lifecycle_key) or {}).get("source_resolution") or _resolve_source(life)
        status = str(resolution.get("source_resolution_status") or "")
        origin = str(resolution.get("origin_system") or "")
        origin_sequence = int(resolution.get("origin_sequence") or 0)
        accepted, rejected = _source_candidate_decisions(life)
        candidates = [*accepted, *rejected]
        if not candidates:
            candidates = [{
                "system": "",
                "role": "",
                "stage": str(resolution.get("origin_step") or ""),
                "sequence": 0,
                "evidence_type": "",
                "evidence_path": "",
                "confidence": 0.0,
                "relation": "NO_DIRECT_SOURCE_EVIDENCE",
                "decision": "REJECTED",
                "rejection_reason": "REJECTED_NO_DIRECT_SOURCE_EVIDENCE",
            }]
        for candidate in candidates:
            candidate_system = str(candidate.get("system") or "")
            candidate_sequence = int(candidate.get("sequence") or 0)
            rejected_reason = str(candidate.get("rejection_reason") or "")
            selected = bool(
                not rejected_reason
                and status.startswith("RESOLVED")
                and candidate_system == origin
                and candidate_sequence == origin_sequence
            )
            if rejected_reason:
                decision = "REJECTED"
            elif "CONFLICT" in status:
                decision = "BLOCKED_CONFLICTING_SCOPE"
                rejected_reason = "REJECTED_CONFLICTING_SCOPE"
            elif selected:
                decision = "PUBLISHED_SUPPORT"
            else:
                decision = "ACCEPTED_CHAIN_SUPPORT"
            evidence_type = str(candidate.get("evidence_type") or "")
            evidence_path = str(candidate.get("evidence_path") or "")
            family = _evidence_family(f"{evidence_type} {evidence_path}")
            confidence = float(candidate.get("confidence") or 0)
            origin_fact_id = str(candidate.get("origin_fact_id") or "")
            audit_id = _stable_contract_id(
                "candidate", category, identity, candidate_system,
                origin_fact_id or _stable_contract_id(
                    "candidate-basis", candidate.get("role"), candidate_sequence,
                    evidence_type, evidence_path, candidate.get("source_identity"),
                    candidate.get("target_identity"),
                ),
                decision, rejected_reason,
            )
            record = {
                "candidate_id": audit_id,
                "record_kind": "ORIGIN_CANDIDATE_AUDIT",
                "claim_type": "CLAIM_ORIGIN",
                "order_category": category,
                "field_identity": identity,
                "normalized_identity": identity_key,
                "leaf_name": _leaf_name(identity),
                "identity_status": (
                    "IDENTITY_INCOMPLETE"
                    if not category or identity.startswith("UNSCOPED.") else "FULL_IDENTITY_PRESENT"
                ),
                "candidate_system": candidate_system,
                "candidate_role": str(candidate.get("role") or ""),
                "lifecycle_event": str(candidate.get("relation") or _candidate_relation(
                    str(candidate.get("role") or ""), evidence_type,
                )),
                "stage": str(candidate.get("stage") or ""),
                "sequence": candidate_sequence,
                "source_identity": str(candidate.get("source_identity") or identity),
                "target_identity": str(candidate.get("target_identity") or identity),
                "evidence_family": family,
                "evidence_type": evidence_type,
                # Mapping cycles can produce extremely long proof strings.  The
                # stable ID above retains the complete basis hash; the audit
                # carries a bounded human-readable excerpt and a support count.
                "evidence_path": evidence_path[:4000],
                "evidence_path_truncated": len(evidence_path) > 4000,
                "origin_fact_id": origin_fact_id,
                "mapping_hop_count": int(candidate.get("mapping_hop_count") or 0),
                "supporting_candidate_count": 1,
                "grade": _evidence_grade(family, evidence_path, confidence),
                "confidence": round(max(0.0, min(1.0, confidence)), 4),
                "decision": decision,
                "publishable": selected,
                "rejection_reason": rejected_reason,
                "resolution_status": status,
                "raw_value_embedded": 0,
                "scope": TRUTH_SCOPE,
            }
            existing = audit_by_id.get(audit_id)
            if existing:
                existing["supporting_candidate_count"] += 1
                if len(record["evidence_path"]) < len(existing["evidence_path"]):
                    existing["evidence_path"] = record["evidence_path"]
                    existing["evidence_path_truncated"] = record["evidence_path_truncated"]
                existing["confidence"] = max(existing["confidence"], record["confidence"])
                existing["mapping_hop_count"] = min(
                    existing["mapping_hop_count"], record["mapping_hop_count"],
                )
            else:
                audit_by_id[audit_id] = record
    return sorted(audit_by_id.values(), key=lambda item: item["candidate_id"])


def _build_lineage_graph_edges(mapping_links: list[dict], source_candidate_audit: list[dict]) -> list[dict]:
    """Expose the resolver's typed, directed graph without renderer heuristics."""
    edges: dict[str, dict] = {}
    for link in mapping_links:
        category = str(link.get("category") or "")
        source_identity = str(link.get("source_identity") or "")
        target_identity = str(link.get("target_identity") or "")
        if not category or not source_identity or not target_identity:
            continue
        relation = str(link.get("relation") or "VALUE_PRESERVING_MAP")
        evidence_path = str(link.get("evidence") or "")
        edge_id = _stable_contract_id(
            "edge", category, source_identity, target_identity, relation, evidence_path,
        )
        edges[edge_id] = {
            "edge_id": edge_id,
            "record_kind": "TYPED_LINEAGE_GRAPH_EDGE",
            "order_category": category,
            "source_node": source_identity,
            "target_node": target_identity,
            "relation": relation,
            "system": str(link.get("system") or ""),
            "evidence_path": evidence_path,
            "decision": "OBSERVED_VALUE_FLOW",
            "publishable_origin_support": False,
            "scope": TRUTH_SCOPE,
            "raw_value_embedded": 0,
        }
    for candidate in source_candidate_audit:
        if candidate.get("decision") not in {"PUBLISHED_SUPPORT", "ACCEPTED_CHAIN_SUPPORT"}:
            continue
        category = str(candidate.get("order_category") or "")
        system = str(candidate.get("candidate_system") or "")
        target_identity = str(candidate.get("field_identity") or "")
        if not category or not system or not target_identity:
            continue
        relation = str(candidate.get("lifecycle_event") or "SOURCE_CANDIDATE")
        evidence_path = str(candidate.get("evidence_path") or "")
        source_node = f"SYSTEM::{system}"
        edge_id = _stable_contract_id(
            "edge", category, source_node, target_identity, relation, evidence_path,
        )
        edges[edge_id] = {
            "edge_id": edge_id,
            "record_kind": "TYPED_LINEAGE_GRAPH_EDGE",
            "order_category": category,
            "source_node": source_node,
            "target_node": target_identity,
            "relation": relation,
            "system": system,
            "evidence_path": evidence_path,
            "decision": str(candidate.get("decision") or ""),
            "publishable_origin_support": candidate.get("decision") == "PUBLISHED_SUPPORT",
            "scope": TRUTH_SCOPE,
            "raw_value_embedded": 0,
        }
    return sorted(
        edges.values(),
        key=lambda edge: (
            str(edge.get("order_category") or "").casefold(),
            str(edge.get("source_node") or "").casefold(),
            str(edge.get("target_node") or "").casefold(),
            str(edge.get("relation") or "").casefold(),
        ),
    )


def _truth_convergence_profile(
    type_profile: dict,
    source_resolution: dict,
    owner_profile: dict,
    impact_profile: dict,
) -> dict:
    """Create one fail-closed, auditable cross-source truth assessment.

    Static code, OpenAPI, BPMN and a finite set of order samples can prove the
    current snapshot, but cannot certify all possible runtime values.  The
    result therefore distinguishes consensus, single-family proof, conflicts
    and missing evidence instead of converting uncertainty into a guess.
    """
    type_status = str(type_profile.get("type_resolution_status") or "")
    domain_status = str(type_profile.get("data_domain_status") or "")
    source_status = str(source_resolution.get("source_resolution_status") or "")
    owner_status = str(owner_profile.get("data_owner_status") or "")
    impact_status = str(impact_profile.get("system_impact_status") or "")
    conflicts = []
    gaps = []
    actions = []

    if "CONFLICT" in source_status:
        conflicts.append(f"origin:{source_resolution.get('source_conflicts') or source_status}")
        actions.append("Oldd fel az azonos legkorábbi fázishoz kötött forrásrendszer-evidence ütközését.")
    elif source_status.startswith("UNRESOLVED"):
        gaps.append(f"origin:{source_status}")
        actions.append("Adj egzakt kód/operation/mapping bizonyítékot a mező létrejöttének vagy beérkezésének helyéhez.")
    if type_status == "OBSERVED_VALUE_SCHEMA_NONCONFORMANCE":
        gaps.append(
            "type:OBSERVED_VALUE_SCHEMA_NONCONFORMANCE="
            f"{type_profile.get('sample_contract_nonconforming_types') or 'UNKNOWN'}"
        )
        actions.append(
            "Javítsd vagy távolítsd el a szerződéses típussal nem konform OpenAPI/order mintát; "
            "a deklarált típust ne írd felül a hibás példával."
        )
    elif "CONFLICT" in type_status:
        conflicts.append(f"type:{type_profile.get('data_type_candidates') or type_status}")
        actions.append("Egyeztesd az OpenAPI-, Java- és megfigyelt típusállításokat ugyanabban a payload-kontextusban.")
    elif type_status in {"OBSERVED_EXCEEDS_DECLARED_MAX", "LENGTH_EVIDENCE_CONFLICT"}:
        conflicts.append(f"type-length:{type_status}")
        actions.append("Egyeztesd a deklarált hosszkorlátot a megfigyelt orderadatokkal; egyik értéket se írd felül automatikusan.")
    elif type_status == "LOGICAL_TYPE_RISK":
        gaps.append(f"type:{type_status}")
        actions.append("Erősítsd meg szerződésben, hogy az azonosító jellegű mező veszteségmentesen szövegként kezelendő-e.")
    elif type_status.startswith("UNRESOLVED"):
        gaps.append(f"type:{type_status}")
        actions.append("Adj egzakt OpenAPI vagy Java member típusdeklarációt ehhez a teljes mezőidentitáshoz.")
    elif type_status == "OBSERVED_TYPE_ONLY":
        gaps.append("type:OBSERVED_ONLY_WITHOUT_DECLARATION")
        actions.append("Adj OpenAPI vagy Java deklarációt a mintákból megfigyelt típus szerződéses megerősítéséhez.")
    elif type_status == "OBSERVED_POLYMORPHIC_UNION":
        gaps.append("type:OBSERVED_UNION_WITHOUT_DECLARED_ONEOF_ANYOF")
        actions.append("Deklaráld a megfigyelt típusuniót OpenAPI oneOf/anyOf szerződésként, ha valóban támogatott.")
    if "CONFLICT" in domain_status:
        conflicts.append(f"domain:{domain_status}")
        actions.append("Egyeztesd az enum-, minimum/maximum-, pattern- és hosszdeklarációkat.")
    elif domain_status.startswith("UNRESOLVED"):
        gaps.append(f"domain:{domain_status}")
        actions.append("Adj deklarált enumot, tartományt, mintát vagy hosszkorlátot; a mintából mért maximum nem szerződés.")
    elif domain_status == "OBSERVED_BOUND_ONLY":
        gaps.append("domain:OBSERVED_BOUND_ONLY_NOT_DECLARED")
        actions.append("A mért ordermaximum fölé adj deklarált hossz- vagy tartománykorlátot; a megfigyelés önmagában nem engedélyezett domain.")
    if not owner_status.startswith("PROVEN"):
        gaps.append(f"owner:{owner_status or 'UNRESOLVED'}")
    if impact_status != "EVIDENCE_BACKED_COMPLETE_FOR_CURRENT_SNAPSHOT":
        gaps.append(f"system-impact:{impact_status or 'UNRESOLVED'}")
        actions.append("Oldd fel az érintett rendszerazonosságokat és a bizonyítatlan touchpointokat.")

    families = set(filter(None, str(type_profile.get("type_evidence_authorities") or "").split(" | ")))
    if source_status.startswith("RESOLVED"):
        families.add("ORIGIN_LINEAGE_EVIDENCE")
    if impact_status == "EVIDENCE_BACKED_COMPLETE_FOR_CURRENT_SNAPSHOT":
        families.add("SYSTEM_IMPACT_EVIDENCE")
    if conflicts:
        truth_status = "STATIC_EVIDENCE_CONFLICT"
    elif gaps:
        truth_status = "PARTIAL_STATIC_EVIDENCE_GAP"
    elif len(families) >= 3:
        truth_status = "PROVEN_MULTI_SOURCE_CONSENSUS"
    else:
        truth_status = "PROVEN_CURRENT_STATIC_SNAPSHOT"

    confidence_values = [
        float(source_resolution.get("source_confidence") or 0),
        float(type_profile.get("type_confidence") or 0),
        float(type_profile.get("domain_confidence") or 0),
    ]
    truth_confidence = min(confidence_values) if not conflicts and not gaps else 0.0
    assertion = _join([
        f"origin={source_resolution.get('origin_system') or 'UNRESOLVED'}",
        f"owner={owner_profile.get('data_owner_system') or 'UNRESOLVED'}",
        f"type={type_profile.get('detected_data_type') or 'UNRESOLVED'}",
        f"domain={type_profile.get('data_domain') or 'UNRESOLVED'}",
        f"systems={impact_profile.get('affected_systems') or 'UNRESOLVED'}",
    ])
    return {
        "truth_status": truth_status,
        "truth_confidence": truth_confidence,
        "truth_evidence_families": _join(families),
        "truth_evidence_family_count": len(families),
        "truth_assertion": assertion,
        "truth_conflicts": _join(conflicts),
        "truth_gaps": _join(gaps),
        "truth_required_action": _join(actions) or "Nincs teendő az aktuális statikus snapshot bizonyítékai alapján.",
        "truth_scope": TRUTH_SCOPE,
    }


def _evidence_reliability_profile(
    type_profile: dict,
    source_resolution: dict,
    owner_profile: dict,
    impact_profile: dict,
    truth_profile: dict,
) -> dict:
    """Score evidence dimensions without allowing averages to hide hard failures.

    The scores are decision-support indicators for the current static snapshot,
    not runtime data-quality measurements.  Conflicts, unresolved provenance and
    missing contract dimensions apply deterministic caps after the weighted
    calculation, so a strong dimension cannot compensate for a critical gap.
    """
    clamp = lambda value: max(0.0, min(1.0, float(value or 0)))
    source_status = str(source_resolution.get("source_resolution_status") or "")
    source_grade = str(source_resolution.get("source_evidence_grade") or "")
    type_status = str(type_profile.get("type_resolution_status") or "")
    domain_status = str(type_profile.get("data_domain_status") or "")
    owner_status = str(owner_profile.get("data_owner_status") or "")
    impact_status = str(impact_profile.get("system_impact_status") or "")
    truth_status = str(truth_profile.get("truth_status") or "")

    source_family_count = int(source_resolution.get("source_evidence_family_count") or 0)
    source_path_count = int(source_resolution.get("source_evidence_path_count") or 0)
    source_confidence = clamp(source_resolution.get("source_confidence"))
    if source_status.startswith("RESOLVED"):
        source_quality_score = round(100 * (
            0.70 * source_confidence
            + 0.20 * min(1.0, source_family_count / 2)
            + 0.10 * min(1.0, source_path_count / 2)
        ), 1)
        if source_status == "RESOLVED_ORDERED_SOURCE_CHAIN":
            source_quality_score = min(source_quality_score, 90.0)
        if source_grade == "LOW":
            source_quality_score = min(source_quality_score, 59.0)
    else:
        source_quality_score = 0.0

    type_confidence = clamp(type_profile.get("type_confidence"))
    type_source_count = int(type_profile.get("type_evidence_source_count") or 0)
    if "CONFLICT" in type_status or type_status.startswith("UNRESOLVED"):
        type_quality_score = 0.0
    elif type_status == "OBSERVED_VALUE_SCHEMA_NONCONFORMANCE":
        type_quality_score = min(65.0, round(type_confidence * 100, 1))
    elif type_status == "OBSERVED_POLYMORPHIC_UNION":
        type_quality_score = min(45.0, round(type_confidence * 100, 1))
    elif type_status == "OBSERVED_TYPE_ONLY":
        type_quality_score = min(55.0, round(type_confidence * 100, 1))
    elif type_status == "LOGICAL_TYPE_RISK":
        type_quality_score = min(49.0, round(type_confidence * 100, 1))
    else:
        type_quality_score = round(100 * (
            0.75 * type_confidence + 0.25 * min(1.0, type_source_count / 2)
        ), 1)

    domain_confidence = clamp(type_profile.get("domain_confidence"))
    if "CONFLICT" in domain_status or domain_status.startswith("UNRESOLVED"):
        domain_quality_score = 0.0
    elif domain_status == "OBSERVED_BOUND_ONLY":
        domain_quality_score = min(40.0, round(domain_confidence * 100, 1))
    else:
        domain_quality_score = round(domain_confidence * 100, 1)

    impact_quality_score = (
        100.0 if impact_status == "EVIDENCE_BACKED_COMPLETE_FOR_CURRENT_SNAPSHOT"
        else 25.0 if impact_status.startswith("PARTIAL")
        else 0.0
    )
    observed = str(type_profile.get("order_observation_status") or "") == "EXACT_PATH_OBSERVED_IN_IMPORTED_ORDERS"
    observation_quality_score = round(
        100 * clamp(type_profile.get("example_document_coverage")), 1,
    ) if observed else 0.0
    evidence_family_count = int(truth_profile.get("truth_evidence_family_count") or 0)
    evidence_diversity_score = round(100 * min(1.0, evidence_family_count / 5), 1)

    data_quality_score = round(
        0.55 * type_quality_score
        + 0.35 * domain_quality_score
        + 0.10 * observation_quality_score,
        1,
    )
    reliability_score = round(
        0.30 * source_quality_score
        + 0.25 * type_quality_score
        + 0.15 * domain_quality_score
        + 0.15 * impact_quality_score
        + 0.10 * evidence_diversity_score
        + 0.05 * observation_quality_score,
        1,
    )

    failures = []
    actions = []
    if type_status == "OBSERVED_VALUE_SCHEMA_NONCONFORMANCE":
        failures.append("SAMPLE_CONTRACT_NONCONFORMANCE")
        actions.append(
            "P0: javítsd a deklarált típussal nem konform OpenAPI/order mintát; "
            "a szerződéses típust ne módosítsd automatikusan."
        )
        reliability_score = min(reliability_score, 19.0)
        gate_status, priority = "BLOCKED_SAMPLE_CONTRACT_NONCONFORMANCE", "P0"
    elif truth_status == "STATIC_EVIDENCE_CONFLICT":
        failures.append("EVIDENCE_CONFLICT")
        actions.append("P0: a konfliktus feloldásáig ne kezeld a mezőt lezárt szerződésként.")
        reliability_score = min(reliability_score, 19.0)
        gate_status, priority = "BLOCKED_EVIDENCE_CONFLICT", "P0"
    elif not source_status.startswith("RESOLVED") or not owner_status.startswith("PROVEN"):
        failures.append("SOURCE_PROVENANCE_GAP")
        actions.append("P1: adj egzakt adapter-, operation- vagy mapping-evidence-t az originhez és technikai ownerhez.")
        reliability_score = min(reliability_score, 39.0)
        gate_status, priority = "BLOCKED_SOURCE_PROVENANCE_GAP", "P1"
    elif impact_status != "EVIDENCE_BACKED_COMPLETE_FOR_CURRENT_SNAPSHOT":
        failures.append("SYSTEM_IMPACT_GAP")
        actions.append("P1: oldd fel a bizonyítatlan rendszerazonosságot vagy touchpointot.")
        reliability_score = min(reliability_score, 44.0)
        gate_status, priority = "BLOCKED_SYSTEM_IMPACT_GAP", "P1"
    elif type_quality_score == 0:
        failures.append("TYPE_EVIDENCE_GAP")
        actions.append("P2: adj egzakt OpenAPI/Java típusdeklarációt vagy oldd fel a típusütközést.")
        reliability_score = min(reliability_score, 49.0)
        gate_status, priority = "INCOMPLETE_TYPE_EVIDENCE", "P2"
    elif domain_quality_score == 0:
        failures.append("DOMAIN_EVIDENCE_GAP")
        actions.append("P3: adj deklarált enumot, formátumot, mintát, hossz- vagy értéktartományt.")
        reliability_score = min(reliability_score, 69.0)
        gate_status, priority = "PARTIAL_DOMAIN_EVIDENCE", "P3"
    elif observation_quality_score == 0:
        failures.append("NO_RUNTIME_SAMPLE_CORROBORATION")
        actions.append("P4: ha a mező üzletileg kritikus, adj egzakt path-hoz kötött, value-free ordermintát.")
        reliability_score = min(reliability_score, 84.0)
        gate_status, priority = "STRONG_STATIC_NO_SAMPLE_CORROBORATION", "P4"
    elif reliability_score >= 85 and truth_status == "PROVEN_MULTI_SOURCE_CONSENSUS":
        gate_status, priority = "AUDIT_READY_CURRENT_STATIC_SNAPSHOT", "P5"
    elif reliability_score >= 70:
        gate_status, priority = "STRONG_CURRENT_STATIC_EVIDENCE", "P5"
    elif reliability_score >= 50:
        gate_status, priority = "MODERATE_CURRENT_STATIC_EVIDENCE", "P4"
    else:
        gate_status, priority = "WEAK_CURRENT_STATIC_EVIDENCE", "P3"
    return {
        "source_quality_score": source_quality_score,
        "data_quality_score": data_quality_score,
        "type_quality_score": type_quality_score,
        "domain_quality_score": domain_quality_score,
        "system_impact_quality_score": impact_quality_score,
        "runtime_corroboration_score": observation_quality_score,
        "evidence_diversity_score": evidence_diversity_score,
        "evidence_reliability_score": reliability_score,
        "quality_gate_status": gate_status,
        "quality_priority": priority,
        "quality_failure_modes": _join(failures),
        "quality_required_action": _join(actions) or "Nincs további kötelező bizonyítási lépés az aktuális statikus snapshotban.",
        "quality_dimension_scores": _join([
            f"source={source_quality_score}", f"type={type_quality_score}",
            f"domain={domain_quality_score}", f"system-impact={impact_quality_score}",
            f"evidence-diversity={evidence_diversity_score}",
            f"runtime-corroboration={observation_quality_score}",
        ]),
        "quality_score_scope": "CURRENT_STATIC_EVIDENCE_DECISION_SUPPORT_NOT_RUNTIME_DQ_SLA",
    }


def _role_for(direction: str, system: str, origin_system: str, transformed: bool) -> str:
    if direction == "receives_field" and system and system in _split_joined(origin_system):
        return "ORIGIN"
    if direction in {"sends_field", "sends_to_endpoint"}:
        return "SENT_AND_TRANSFORMED" if transformed else "SENT_ONLY"
    if direction == "transforms/maps":
        return "TRANSFORMED"
    if direction == "touches_field":
        return "TOUCHED"
    return direction.upper() if direction else "EVIDENCE"


def _is_direct_java_value_assignment(link: dict) -> bool:
    """Accept only mapper evidence that passes one Java value unchanged.

    Method calls on the receiver/getter chain are allowed, while arithmetic,
    concatenation, constructors, ternaries and converter calls are rejected.
    This lets an exact contract on one side type the other side without
    pretending that an arbitrary transformation preserves its type.
    """
    evidence = str((link.get("row") or {}).get("evidence") or "").strip().rstrip(";")
    if not evidence or any(token in evidence for token in ("?", "+", " - ", "*", "/", "new ", "::", "->")):
        return False
    builder = re.fullmatch(
        r"\.[A-Za-z_$][A-Za-z0-9_$]*\(\s*"
        r"[A-Za-z_$][A-Za-z0-9_$]*(?:\.(?:get|is)[A-Za-z0-9_$]*\(\))*\s*\)",
        evidence,
    )
    setter = re.fullmatch(
        r"[A-Za-z_$][A-Za-z0-9_$]*\.set[A-Za-z0-9_$]*\(\s*"
        r"[A-Za-z_$][A-Za-z0-9_$]*(?:\.(?:get|is)[A-Za-z0-9_$]*\(\))*\s*\)",
        evidence,
    )
    annotation = re.fullmatch(
        r"@Mapping\s*\(\s*target\s*=\s*\"[^\"]+\"\s*,\s*source\s*=\s*\"[^\"]+\"\s*\)",
        evidence,
    )
    return bool(builder or setter or annotation)


def _direct_assignment_type_profile(profile: dict, link: dict, *, direction: str) -> dict:
    result = dict(profile)
    result["type_resolution_status"] = f"DIRECT_JAVA_ASSIGNMENT_INFERRED_FROM_{direction}_CONTRACT"
    result["type_evidence_scope"] = f"DIRECT_JAVA_ASSIGNMENT::{profile.get('type_evidence_scope') or 'CONTRACT'}"
    result["type_confidence"] = min(float(profile.get("type_confidence") or 0), 0.94)
    result["domain_confidence"] = min(float(profile.get("domain_confidence") or 0), 0.94)
    result["type_evidence_authorities"] = _join([
        *str(profile.get("type_evidence_authorities") or "").split(" | "),
        "JAVA_DIRECT_VALUE_ASSIGNMENT",
    ])
    result["type_evidence"] = _join([
        profile.get("type_evidence"),
        f"JAVA_DIRECT_VALUE_ASSIGNMENT:{link.get('evidence') or ''}",
    ])
    result["type_resolution_reason"] = (
        f"A {direction.casefold()} oldal egzakt típusszerződése közvetlen, konverzió nélküli "
        f"Java értékátadáson keresztül érvényes: {link.get('evidence') or ''}."
    )
    return result


def _system_role(*, origin: bool, sent: bool, transformed: bool, received: bool) -> str:
    if origin and sent and transformed:
        return "ORIGIN_SENT_TRANSFORMED"
    if origin and sent:
        return "ORIGIN_AND_SENT"
    if origin:
        return "ORIGIN"
    if sent and transformed:
        return "SENT_AND_TRANSFORMED"
    if sent:
        return "SENT_ONLY"
    if transformed:
        return "TRANSFORMED"
    if received:
        return "RECEIVED_FROM"
    return "RELEVANT"


def _dedupe_detail_records(rows: list[dict]) -> list[dict]:
    """Collapse repeated code-evidence into one business field-movement row."""
    grouped: dict[tuple, dict] = {}
    merge_text = (
        "field_semantic_class", "lineage_eligibility", "field_type", "object_name",
        "mapping_source", "mapping_target", "transformation", "type_resolution_status",
        "direction", "flow_role", "target_system", "destination_systems", "milestone",
        "component", "repo", "file", "source_type", "evidence", "source_systems",
        "source_role", "source_stage", "source_evidence_type", "source_evidence_path",
        "coverage_status", "type_length_evidence", "type_length_suggestion_reason",
        "source_resolution_reason", "source_chain", "source_conflicts",
        "conditional_origin_status", "conditional_fallback_kind", "conditional_fallback_evidence",
        "source_provenance_candidate_systems", "source_provenance_candidate_basis",
        "data_type_candidates", "native_type_declarations", "data_format_candidates",
        "sample_contract_conformance_status", "sample_contract_nonconforming_types",
        "declared_min_length_candidates", "declared_max_length_candidates", "enum_values",
        "declared_pattern", "required_status", "nullable_status", "data_domain",
        "data_domain_status", "data_domain_reason", "data_owner_system", "data_owner_kind",
        "data_owner_status", "data_owner_role", "data_owner_evidence_type",
        "data_owner_evidence_path", "affected_systems", "affected_system_roles",
        "system_impact_chain", "system_impact_status", "unresolved_system_identities",
    )
    for row in rows:
        signature = (
            row.get("order_category"), row.get("normalized_identity"), row.get("integration"),
            row.get("step_sequence"), norm(row.get("step_name")),
            row.get("endpoint_method"), row.get("endpoint_path"),
        )
        evidence_key = (
            row.get("repo"), row.get("file"), row.get("line"), row.get("direction"),
            row.get("field_name"), row.get("evidence"),
        )
        if signature not in grouped:
            item = dict(row)
            item["_merge"] = {key: {str(row.get(key) or "")} - {""} for key in merge_text}
            item["_evidence"] = {evidence_key}
            grouped[signature] = item
            continue
        item = grouped[signature]
        for key in merge_text:
            value = str(row.get(key) or "")
            if value:
                item["_merge"][key].add(value)
        item["_evidence"].add(evidence_key)
        line = int(row.get("line") or 0)
        current_line = int(item.get("line") or 0)
        if line and (not current_line or line < current_line):
            item["line"] = line
        item["confidence"] = max(float(item.get("confidence") or 0), float(row.get("confidence") or 0))
        item["is_milestone"] = bool(item.get("is_milestone") or row.get("is_milestone"))
        if _trust_rank(row.get("trust_tier")) > _trust_rank(item.get("trust_tier")):
            item["trust_tier"] = row.get("trust_tier")
    result = []
    for item in grouped.values():
        for key, values in item.pop("_merge").items():
            item[key] = _join(values)
        item["evidence_count"] = len(item.pop("_evidence"))
        result.append(item)
    return result


def _annotate_identity_scoped_process_bindings(rows: list[dict]) -> None:
    """Separate exact field evidence from inferred process placement.

    The source scanner can legitimately discover one reusable mapper line and
    project it onto several BPMN steps that use the same repository/component.
    That proves the field and mapping, but it does *not* prove that every
    projected step or endpoint is an identity-level occurrence.  Investigation
    and impact views must therefore fail closed: only a code-evidence signature
    that resolves to one concrete step in the category may contribute process
    and endpoint scope.  Reused signatures remain visible in the base export,
    while their inferred placements are explicitly excluded from governed
    investigation metrics.
    """
    bindings: dict[tuple[str, ...], set[tuple[str, str]]] = defaultdict(set)
    for row in rows:
        signature = (
            str(row.get("order_category") or ""),
            str(row.get("normalized_identity") or ""),
            str(row.get("repo") or ""),
            str(row.get("file") or ""),
            str(row.get("line") or 0),
            str(row.get("direction") or ""),
            str(row.get("evidence") or ""),
        )
        step_marker = (
            str(row.get("step_sequence") or ""),
            str(row.get("step_name") or ""),
        )
        if any(step_marker):
            bindings[signature].add(step_marker)

    for row in rows:
        signature = (
            str(row.get("order_category") or ""),
            str(row.get("normalized_identity") or ""),
            str(row.get("repo") or ""),
            str(row.get("file") or ""),
            str(row.get("line") or 0),
            str(row.get("direction") or ""),
            str(row.get("evidence") or ""),
        )
        binding_count = len(bindings.get(signature) or set())
        if binding_count == 1:
            status = "IDENTITY_SCOPED_STATIC"
            row["identity_scoped_step_name"] = str(row.get("step_name") or "")
            row["identity_scoped_milestone"] = str(row.get("milestone") or "")
            row["identity_scoped_endpoint_method"] = str(row.get("endpoint_method") or "")
            row["identity_scoped_endpoint_path"] = str(row.get("endpoint_path") or "")
            row["identity_scoped_systems"] = _join((row.get("integration"), row.get("target_system")))
            row["identity_scoped_target_systems"] = str(row.get("target_system") or "")
        elif binding_count > 1:
            status = "AMBIGUOUS_REUSED_EVIDENCE_EXCLUDED"
            row["identity_scoped_step_name"] = ""
            row["identity_scoped_milestone"] = ""
            row["identity_scoped_endpoint_method"] = ""
            row["identity_scoped_endpoint_path"] = ""
            row["identity_scoped_systems"] = ""
            row["identity_scoped_target_systems"] = ""
        else:
            status = "NO_PROCESS_BINDING_EVIDENCE"
            row["identity_scoped_step_name"] = ""
            row["identity_scoped_milestone"] = ""
            row["identity_scoped_endpoint_method"] = ""
            row["identity_scoped_endpoint_path"] = ""
            row["identity_scoped_systems"] = ""
            row["identity_scoped_target_systems"] = ""
        row["process_scope_status"] = status
        row["process_binding_candidate_count"] = binding_count


def _aggregate_field_records(rows: list[dict]) -> list[dict]:
    """Create the non-redundant export grain: one field per order category."""
    merge_text = (
        "field_semantic_class", "lineage_eligibility", "field_type", "object_name",
        "mapping_source", "mapping_target", "transformation", "type_resolution_status",
        "direction", "flow_role", "origin_system", "origin_basis", "origin_step",
        "target_system", "destination_systems", "step_name", "milestone", "path_kind",
        "bpmn_kind", "integration", "component", "endpoint_method", "endpoint_path",
        "endpoint_base_url", "request_dto", "response_dto", "repo", "file", "source_type",
        "evidence",
        "source_systems", "source_role", "source_stage", "source_evidence_type",
        "source_evidence_path", "coverage_status", "type_length_evidence",
        "type_length_suggestion_reason", "source_resolution_reason", "source_chain",
        "conditional_origin_status", "conditional_fallback_kind", "conditional_fallback_evidence",
        "source_conflicts",
        "source_provenance_candidate_systems", "source_provenance_candidate_basis",
        "data_type_candidates", "native_type_declarations", "data_format_candidates",
        "sample_contract_conformance_status", "sample_contract_nonconforming_types",
        "type_evidence_authorities", "type_evidence_assertions",
        "declared_min_length_candidates", "declared_max_length_candidates", "enum_values",
        "declared_pattern", "required_status", "nullable_status", "data_domain",
        "data_domain_status", "data_domain_reason", "data_owner_system", "data_owner_kind",
        "data_owner_status", "data_owner_role", "data_owner_evidence_type",
        "data_owner_evidence_path", "affected_systems", "affected_system_roles",
        "system_impact_chain", "system_impact_status", "unresolved_system_identities",
        "truth_status", "truth_evidence_families", "truth_assertion", "truth_conflicts",
        "truth_gaps", "truth_required_action", "truth_scope",
        "quality_gate_status", "quality_priority", "quality_failure_modes",
        "quality_required_action", "quality_dimension_scores", "quality_score_scope",
        "source_evidence_families",
        "order_observation_status",
        "process_scope_status", "identity_scoped_step_name",
        "identity_scoped_milestone", "identity_scoped_endpoint_method",
        "identity_scoped_endpoint_path", "identity_scoped_systems",
        "identity_scoped_target_systems",
    )
    grouped: dict[tuple[str, str], dict] = {}
    for row in rows:
        signature = (str(row.get("order_category") or ""), str(row.get("normalized_identity") or ""))
        if signature not in grouped:
            item = dict(row)
            item["_merge"] = {key: {str(row.get(key) or "")} - {""} for key in merge_text}
            item["_sequences"] = {int(row.get("step_sequence") or 0)} - {0}
            item["evidence_count"] = int(row.get("evidence_count") or 0)
            grouped[signature] = item
            continue
        item = grouped[signature]
        for key in merge_text:
            value = str(row.get(key) or "")
            if value:
                item["_merge"][key].add(value)
        sequence = int(row.get("step_sequence") or 0)
        if sequence:
            item["_sequences"].add(sequence)
        item["is_milestone"] = bool(item.get("is_milestone") or row.get("is_milestone"))
        item["confidence"] = max(float(item.get("confidence") or 0), float(row.get("confidence") or 0))
        for key in (
            "example_observation_count", "example_document_count",
            "example_document_coverage", "example_null_observation_count",
            "process_binding_candidate_count",
        ):
            item[key] = max(float(item.get(key) or 0), float(row.get(key) or 0))
        item["evidence_count"] += int(row.get("evidence_count") or 0)
        if row.get("transformed_before_response") == "EVIDENCE_IN_SAME_STEP":
            item["transformed_before_response"] = "EVIDENCE_IN_SAME_STEP"
        if _trust_rank(row.get("trust_tier")) > _trust_rank(item.get("trust_tier")):
            item["trust_tier"] = row.get("trust_tier")
    result = []
    for item in grouped.values():
        for key, values in item.pop("_merge").items():
            item[key] = _join(values)
        item["step_sequence"] = _join(sorted(item.pop("_sequences")))
        item["line"] = 0
        result.append(item)
    return result


def _portable_process_steps(model: dict) -> list[dict]:
    """Project the active process topology for the offline export contract.

    Field rows are deliberately not treated as the process inventory: one
    field can occur in several steps, while a real BPMN step can exist without
    a selected field.  The export resolver links selected field identities to
    this authoritative topology later.
    """
    result: list[dict] = []
    for step in model.get("steps") or []:
        endpoints: list[dict] = []
        seen_endpoints: set[tuple[str, ...]] = set()
        for endpoint in step.get("config_endpoints") or []:
            projected = {
                "component": str(endpoint.get("component") or step.get("component") or ""),
                "environment": str(endpoint.get("environment") or ""),
                "key": str(endpoint.get("key") or ""),
                "url": str(endpoint.get("url") or ""),
                "integration": str(endpoint.get("integration") or step.get("integration") or ""),
                "config_file": str(endpoint.get("config_file") or ""),
                "line": int(endpoint.get("line") or 0),
            }
            signature = tuple(str(projected[key]) for key in (
                "component", "environment", "key", "url", "integration", "config_file", "line",
            ))
            if signature in seen_endpoints:
                continue
            seen_endpoints.add(signature)
            endpoints.append(projected)
        result.append({
            "id": str(step.get("id") or ""),
            "category": str(step.get("category") or ""),
            "name": str(step.get("name") or ""),
            "sequence": int(step.get("sequence") or 0),
            "component": str(step.get("component") or ""),
            "integration": str(step.get("integration") or ""),
            "milestone": str(step.get("milestone_alias") or ""),
            "path_kind": str(step.get("path_kind") or "neutral"),
            "bpmn_kind": str(step.get("bpmn_kind") or ""),
            "is_milestone": bool(step.get("is_milestone")),
            "is_business_action": bool(step.get("is_business_action")),
            "source_file": str(step.get("source_file") or ""),
            "origin": str(step.get("origin") or ""),
            "confidence": float(step.get("confidence") or 0),
            "trust_tier": str(step.get("trust_tier") or ""),
            "config_endpoints": endpoints,
        })
    return sorted(result, key=lambda row: (
        row["category"].casefold(), row["sequence"], row["name"].casefold(), row["id"],
    ))


def _portable_config_endpoints(model: dict) -> list[dict]:
    """Return the value-safe config endpoint registry used by the map view."""
    rows: list[dict] = []
    seen: set[tuple[str, ...]] = set()
    for endpoint in model.get("config_endpoints") or []:
        row = {
            "component": str(endpoint.get("component") or ""),
            "environment": str(endpoint.get("environment") or ""),
            "key": str(endpoint.get("key") or ""),
            "url": str(endpoint.get("url") or ""),
            "integration": str(endpoint.get("integration") or ""),
            "config_file": str(endpoint.get("config_file") or ""),
            "line": int(endpoint.get("line") or 0),
        }
        signature = tuple(str(row[key]) for key in (
            "component", "environment", "key", "url", "integration", "config_file", "line",
        ))
        if signature in seen:
            continue
        seen.add(signature)
        rows.append(row)
    return sorted(rows, key=lambda row: (
        row["component"].casefold(), row["integration"].casefold(),
        row["environment"].casefold(), row["key"].casefold(), row["url"],
    ))


def build_field_export_index(model: dict) -> dict:
    steps = model.get("steps") or []
    process_steps = _portable_process_steps(model)
    config_endpoints = _portable_config_endpoints(model)
    all_raw_rows = model.get("data_io") or []
    excluded_lineage_rows = [
        {"reason": _lineage_exclusion_reason(row), "file": str(row.get("file") or ""), "field_name": str(row.get("field_name") or "")}
        for row in all_raw_rows if _lineage_exclusion_reason(row)
    ]
    raw_rows = [row for row in all_raw_rows if not _lineage_exclusion_reason(row)]
    lookups = _step_lookup(steps)
    system_resolver = _SystemResolver(model.get("systems_catalog") or [])
    codegen_truth = scan_codegen_contract_truth(model)
    mapstruct_contracts = _scan_mapstruct_mapper_contracts(model)
    workflow_variable_contracts = _scan_workflow_variable_contracts(model)
    system_steps = _system_step_lookup(steps, system_resolver)
    operation_catalog = _build_operation_catalog(model)
    response_usage = _response_usage_index(model, system_resolver)
    steps_by_id = {str(step.get("id") or ""): step for step in steps if step.get("id")}
    lifecycles: dict[tuple[str, str], dict] = {}
    source_detail_rows: list[dict] = []
    mapping_links: list[dict] = []
    response_source_facts = 0
    response_source_evidence_links = 0
    response_contract_terminal_fields = 0
    response_detail_seen: set[tuple[str, str, str]] = set()
    inbound_source_field_lives: list[dict] = []
    mapstruct_request_field_bridge_facts = 0

    # Pass 1: derive category-scoped field lifecycles from the current model.
    for row in raw_rows:
        direction = str(row.get("direction") or "")
        field = str(row.get("field_name") or "").strip()
        if not field:
            continue
        step = _find_step(row, lookups)
        system = _system(row, step, system_resolver)
        step = _effective_step(row, step, system, system_steps, system_resolver)
        category = str(row.get("category") or step.get("category") or "")
        source, target = _mapping_parts(field)
        mapping_target_system = ""
        source_object, target_object = _mapping_parts(row.get("object_name"))
        if direction == "transforms/maps" and target:
            mapping_target_system = system_resolver.mapping_target_component_match(
                row.get("repo"), row.get("integration"),
                f"{target_object} {row.get('file') or ''}",
            )
        names = [(target or source, row.get("field_type") or "", "target" if target else "")]
        if direction == "transforms/maps" and source and target:
            source_identity_candidate = _field_identity(source, row, "source")
            target_identity_candidate = _field_identity(target, row, "target")
            # Equal leaf names in different DTOs are still two distinct
            # lineage nodes.  Omitting the source node here made ordinary
            # ``id -> id`` mappings impossible to bind to their generated
            # source contract and silently reduced owner coverage.
            if _path_key(source_identity_candidate) != _path_key(target_identity_candidate):
                names.append((source, row.get("field_type") or "", "source"))
        for display, field_type, mapping_side in names:
            identity = _field_identity(display, row, mapping_side)
            key = _path_key(identity)
            if not key:
                continue
            life = lifecycles.setdefault((category, key), _new_lifecycle(display))
            life["identity"] = identity
            type_object = ""
            canonical_display = _canonical_path(display)
            if canonical_display and "." not in canonical_display and identity.endswith(f".{canonical_display}"):
                type_object = identity[: -(len(canonical_display) + 1)]
            _touch_lifecycle(
                life, row, step, system,
                field_type=str(field_type or ""), type_object=type_object,
            )
            step_id = str(step.get("id") or row.get("step_id") or row.get("step_name") or "")
            seq = int(step.get("sequence") or 0)
            step_name = str(step.get("milestone_alias") or step.get("name") or row.get("step_name") or "")
            if direction == "receives_field" and system:
                life["receives"].append((seq, system, step_name))
                life["receive_steps"][system].add(step_id)
                life["source_systems"].add(system)
                life["source_roles"].add("DIRECT_RECEIVE_SOURCE")
                life["source_stages"].add(step_name)
                life["source_evidence_types"].add("DATA_IO_RECEIVES_FIELD")
                life["source_evidence_paths"].add(str(row.get("file") or row.get("evidence") or ""))
                source_context = life["system_contexts"][system]
                source_context["source_roles"].add("DIRECT_RECEIVE_SOURCE")
                source_context["source_stages"].add(step_name)
                source_context["source_evidence_types"].add("DATA_IO_RECEIVES_FIELD")
                source_context["source_evidence_paths"].add(str(row.get("file") or row.get("evidence") or ""))
                life["source_candidates"].append({
                    "system": system, "role": "DIRECT_RECEIVE_SOURCE", "stage": step_name,
                    "sequence": seq, "evidence_type": "DATA_IO_RECEIVES_FIELD",
                    "evidence_path": str(row.get("file") or row.get("evidence") or ""),
                    "confidence": float(row.get("confidence") or step.get("confidence") or 0),
                })
            elif direction in {"sends_field", "sends_to_endpoint"} and system:
                life["targets"][system].add(step_id)
                life["sent_steps"][system].add(step_id)
            elif direction == "transforms/maps" and system:
                life["transforms"][system].add(f"{source} -> {target}" if target else source)
                life["transform_steps"][system].add(step_id)
            if mapping_side == "target" and mapping_target_system:
                life["targets"][mapping_target_system].add(step_id)
                _touch_system_context(
                    life["system_contexts"][mapping_target_system], row, step,
                    field_type=str(field_type or ""),
                )
        if direction == "transforms/maps" and source and target:
            source_identity = _field_identity(source, row, "source")
            target_identity = _field_identity(target, row, "target")
            mapping_links.append({
                "category": category,
                "system": system,
                "target_system": mapping_target_system,
                "source_identity": source_identity,
                "target_identity": target_identity,
                "source_key": _path_key(source_identity),
                "target_key": _path_key(target_identity),
                "source_leaf": norm(_leaf_name(source)),
                "source_object": source_object,
                "target_object": target_object,
                "source_display": source,
                "target_display": target,
                "row": row,
                "step": step,
                "evidence": f"{row.get('file') or ''}:{row.get('line') or 0}",
            })

    # Explicit inbound sources from current OpenAPI request examples.
    for participant in model.get("source_participants", []) or []:
        system = str(participant.get("name") or "")
        if not system:
            continue
        for field in participant.get("fields") or []:
            for category in field.get("categories") or participant.get("categories") or []:
                field_evidence = [
                    evidence for evidence in field.get("evidence") or []
                    if not evidence.get("category") or str(evidence.get("category")) == str(category)
                ]
                if field_evidence:
                    evidence_path = _join(
                        (
                            f"{e.get('spec')}#{e.get('operation_id')}:{e.get('example')}:"
                            f"{e.get('field_path')} [source-marker:{e.get('source_marker_path')}]"
                        )
                        for e in field_evidence
                    )
                else:
                    # Compatibility for cached/pre-2.8 participant models.  The
                    # participant marker remains valid source evidence, but is
                    # explicitly labelled instead of masquerading as the field
                    # occurrence path.
                    evidence_path = _join(
                        (
                            f"{e.get('spec')}#{e.get('operation_id')}:{e.get('example')}:"
                            f"participant-marker:{e.get('marker_path')}"
                        )
                        for e in participant.get("evidence") or []
                        if not e.get("category") or str(e.get("category")) == str(category)
                    )
                step = system_steps.get((category, system)) or {
                    "id": f"source-{norm(system)}-{norm(category)}", "category": category,
                    "name": "Order Capture & Cart Submit", "milestone_alias": "OrderCaptured",
                    "sequence": -2, "component": "api-source", "integration": system,
                    "is_milestone": True, "path_kind": "happy", "bpmn_kind": "subprocess",
                    "source_type": "openapi_explicit_example", "trust_tier": "HIGH",
                    "confidence": 1.0,
                    "code_truth": {"verb": "POST", "path": "/productOrder", "request_dto": "ProductOrder_FVO"},
                }
                # Keep the complete request path as the field identity.  Leaf
                # names such as ``id``/``name`` occur in many nested objects;
                # collapsing them would create false cross-system destinations.
                display = str(field.get("path") or field.get("name") or "")
                identity_value = _canonical_path(display)
                # The ordinary OpenAPI scanner namespaces top-level members by
                # the request DTO.  Use the identical identity here so the
                # explicit Cart2Order evidence and the contract row cannot
                # appear as two separate fields with different origins.
                if identity_value and "." not in identity_value and "[]" not in identity_value:
                    identity_value = f"ProductOrder_FVO.{identity_value}"
                key = _path_key(identity_value)
                if not key:
                    continue
                row = {
                    "category": category, "step_id": step["id"], "step_name": step["name"],
                    "direction": "receives_field", "field_name": display,
                    "field_type": str(field.get("declared_type") or ""),
                    "object_name": "ProductOrder_FVO", "repo": "Swaggers",
                    "file": evidence_path, "line": 0, "integration": system,
                    "confidence": 1.0, "source_type": "openapi_explicit_example",
                    "evidence": f"Explicit inbound payload field: {field.get('path') or display}",
                }
                source_detail_rows.append(row)
                life = lifecycles.setdefault((category, key), _new_lifecycle(display))
                life["identity"] = identity_value
                _apply_source_fact(
                    life, system=system, role="INBOUND_PAYLOAD_SOURCE", stage="Order Capture & Cart Submit",
                    evidence_type="OPENAPI_EXPLICIT_REQUEST_EXAMPLE", evidence_path=evidence_path,
                    row=row, step=step,
                )
                life["receives"].append((-2, system, "Order Capture & Cart Submit"))
                life["receive_steps"][system].add(step["id"])
                inbound_source_field_lives.append({
                    "participant": participant,
                    "field": field,
                    "category": str(category),
                    "life": life,
                    "row": row,
                    "step": step,
                    "request_type": identity_value.split(".", 1)[0] if "." in identity_value else "",
                })

    # Bridge served OpenAPI request DTOs to their internal DTOs through exact
    # one-input MapStruct contracts.  This closes the provenance gap between
    # ``ProductOrder_FVO.id`` and ``ProductOrder.id`` without relying on leaf
    # name coincidence: category, mapper source type, mapper target type and
    # the downstream mapping source object must all agree.
    for inbound in inbound_source_field_lives:
        field = inbound["field"]
        field_path = str(field.get("path") or "")
        if not field_path or "." in field_path or "[]" in field_path:
            continue
        category = str(inbound["category"])
        category_family_match = re.match(r"\s*(B2B|B2C)\b", category, re.I)
        category_family = category_family_match.group(1).upper() if category_family_match else ""
        request_type_key = _java_type_key(inbound.get("request_type") or "")
        field_key = norm(field.get("name") or field_path)
        source_life = inbound["life"]
        for contract in mapstruct_contracts:
            if (
                not contract.get("implicit_same_name_eligible")
                or _java_type_key(contract.get("source_type") or "") != request_type_key
                or field_path in set(contract.get("ignored_targets") or [])
            ):
                continue
            target_type_key = _java_type_key(contract.get("target_type") or "")
            matching_links = [
                link for link in mapping_links
                if (
                    str(link.get("category") or "") == category
                    or (
                        category_family
                        and re.match(r"\s*(B2B|B2C)\b", str(link.get("category") or ""), re.I)
                        and re.match(r"\s*(B2B|B2C)\b", str(link.get("category") or ""), re.I).group(1).upper() == category_family
                        and str(link.get("repo") or (link.get("row") or {}).get("repo") or "") == "api-source"
                    )
                )
                and norm(link.get("source_display") or "") == field_key
                and _java_type_key(link.get("source_object") or "") == target_type_key
            ]
            target_lives: dict[tuple[str, str], tuple[dict, dict]] = {}
            for link in matching_links:
                target_category = str(link.get("category") or "")
                target_life = lifecycles.get((target_category, str(link.get("source_key") or "")))
                if target_life:
                    target_lives[(target_category, str(link.get("source_key") or ""))] = (target_life, link)
            # Preserve the exact generated target DTO identity even when it is
            # only consumed later by a typed Java getter/builder edge.  This is
            # a contract bridge, not a leaf-name alias.
            target_fqcn = str(contract.get("target_fqcn") or "")
            if target_fqcn:
                exact_target_identity = f"{target_fqcn}.{field_path}"
                exact_target_key = _path_key(exact_target_identity)
                exact_target_life = lifecycles.setdefault(
                    (category, exact_target_key), _new_lifecycle(field_path),
                )
                exact_target_life["identity"] = exact_target_identity
                target_lives.setdefault(
                    (category, exact_target_key),
                    (exact_target_life, {"row": inbound["row"], "step": inbound["step"]}),
                )
            for (target_category, _target_key), (target_life, target_link) in target_lives.items():
                profile_alias = {
                    "path": field_path,
                    "category": category,
                    "evidence_path": str(contract.get("evidence_path") or ""),
                    "scope": "MAPSTRUCT_IMPLICIT_SAME_NAME",
                }
                if profile_alias not in target_life["profile_aliases"]:
                    target_life["profile_aliases"].append(profile_alias)
                for candidate in source_life.get("source_candidates") or []:
                    bridge_path = (
                        f"{candidate.get('evidence_path') or ''} -> "
                        f"{contract.get('evidence_path') or ''} implicit same-name "
                        f"{contract.get('source_type')}.{field_path}=>{contract.get('target_type')}.{field_path}"
                    )
                    bridge_row = {
                        **inbound["row"],
                        "category": target_category,
                        "field_name": field_path,
                        "object_name": str(contract.get("target_type") or ""),
                        "file": str(contract.get("file") or ""),
                        "line": int(contract.get("line") or 0),
                        "confidence": min(0.99, float(candidate.get("confidence") or 0)),
                        "source_type": "mapstruct_implicit_same_name_bridge",
                        "evidence": (
                            f"Exact @Mapper request bridge: {contract.get('source_type')}.{field_path} "
                            f"-> {contract.get('target_type')}.{field_path}"
                        ),
                    }
                    _apply_source_fact(
                        target_life,
                        system=str(candidate.get("system") or ""),
                        role="INBOUND_PAYLOAD_SOURCE_VIA_MAPSTRUCT",
                        stage="Order Capture & Cart Submit",
                        evidence_type=(
                            "MAPPING_CHAIN::MAPSTRUCT_IMPLICIT_SAME_NAME::"
                            f"{candidate.get('evidence_type') or 'OPENAPI_REQUEST'}"
                        ),
                        evidence_path=bridge_path,
                        row=bridge_row,
                        step={
                            **inbound["step"],
                            "category": target_category,
                            "id": f"source-mapstruct-{norm(candidate.get('system'))}-{norm(target_category)}",
                        },
                    )
                    mapstruct_request_field_bridge_facts += 1

    # Generic downstream response origins.  This closes the old two-system
    # regression without hard-coding SOM, Product Inventory, Customer
    # Orchestrator or any other service name: an origin is emitted only when
    # an exact current code-truth method/path binding or an exact Java client
    # ``operationId`` call selects a current OpenAPI operation with a 2xx
    # response contract.  The provider operation namespaces every field so
    # generic members such as ``id`` cannot cross-contaminate other DTOs.
    for operation in operation_catalog:
        system = system_resolver.resolve(operation.get("integration") or "")
        contract_response_fields = _successful_response_fields(operation)
        response_contract_terminal_fields += len(contract_response_fields)
        response_fields = [
            item for item in contract_response_fields
            if _response_field_is_used(operation, item[1], response_usage.get(system, set()))
        ]
        if (
            not response_fields
            or not operation.get("step_refs")
            or not system_resolver.is_canonical(system)
            or not _is_external_response_provider(system)
        ):
            continue
        operation_id = str(operation.get("operation_id") or "").strip()
        response_root = re.sub(
            r"[^A-Za-z0-9_$]+", "",
            f"{operation_id or Path(str(operation.get('spec_file') or 'operation')).stem}Response",
        ) or "OperationResponse"
        unique_refs: dict[tuple[str, str], dict] = {}
        for ref in operation.get("step_refs") or []:
            category = str(ref.get("category") or "")
            step_id = str(ref.get("id") or "")
            if category:
                unique_refs[(category, step_id)] = ref
        for ref in sorted(
            unique_refs.values(),
            key=lambda item: (str(item.get("category") or "").casefold(), int(item.get("sequence") or 0), str(item.get("name") or "").casefold()),
        ):
            category = str(ref.get("category") or "")
            actual_step = dict(steps_by_id.get(str(ref.get("id") or "")) or ref)
            actual_step["integration"] = system
            actual_step["code_truth"] = {
                **(actual_step.get("code_truth") or {}),
                "verb": str(operation.get("method") or ""),
                "path": str(operation.get("path") or ""),
                "response_dto": str(ref.get("response_dto") or response_root),
            }
            stage = str(actual_step.get("milestone_alias") or actual_step.get("name") or ref.get("name") or "")
            binding_type = str(ref.get("evidence") or "OPENAPI_OPERATION_BINDING")
            binding_path = str(ref.get("evidence_path") or "")
            for status, field in response_fields:
                field_path = str(field.get("path") or field.get("name") or "").strip()
                display = f"{response_root}.{field_path}"
                key = _path_key(display)
                if not key:
                    continue
                evidence_path = (
                    f"{operation.get('spec_file') or ''}#"
                    f"{operation.get('method') or ''} {operation.get('path') or ''}:"
                    f"HTTP {status}:{field_path}"
                    + (f" <- {binding_path}" if binding_path else "")
                )
                row = {
                    "category": category,
                    "step_id": str(actual_step.get("id") or ref.get("id") or ""),
                    "step_name": str(actual_step.get("name") or ref.get("name") or ""),
                    "direction": "receives_field",
                    "field_name": display,
                    "field_type": str(field.get("type") or ""),
                    "object_name": response_root,
                    "repo": str(actual_step.get("component") or ref.get("component") or ""),
                    "file": str(operation.get("spec_file") or binding_path),
                    "line": 0,
                    "integration": system,
                    "confidence": float(ref.get("binding_confidence") or 0),
                    "source_type": "openapi_code_bound_success_response",
                    "evidence": (
                        f"HTTP {status} success response field from exact current operation binding "
                        f"({binding_type}): {operation.get('method')} {operation.get('path')}"
                    ),
                }
                life = lifecycles.setdefault((category, key), _new_lifecycle(display))
                life["identity"] = display
                life["response_statuses"].add(str(status))
                detail_signature = (category, key, system)
                if detail_signature not in response_detail_seen:
                    source_detail_rows.append(row)
                    response_detail_seen.add(detail_signature)
                    response_source_facts += 1
                _apply_source_fact(
                    life,
                    system=system,
                    role="SUCCESS_RESPONSE_SOURCE",
                    stage=stage,
                    evidence_type=f"OPENAPI_2XX_RESPONSE::{binding_type}",
                    evidence_path=evidence_path,
                    row=row,
                    step=actual_step,
                )
                life["receives"].append((int(actual_step.get("sequence") or 0), system, stage))
                life["receive_steps"][system].add(str(actual_step.get("id") or ref.get("id") or stage))
                response_source_evidence_links += 1

    # EPC enrichments are discovered from the currently checked-out Java code,
    # including both catalog lookup fields and fields actually written back.
    epc_system = system_resolver.resolve("EPC / Product Catalog")
    enrichment_facts = _scan_epc_enrichment_facts(model, codegen_truth)
    current_categories = sorted({str(step.get("category") or "") for step in steps if step.get("category")})
    if epc_system:
        for category in current_categories:
            step = system_steps.get((category, epc_system)) or {
                "id": f"source-epc-{norm(category)}", "category": category,
                "name": "Data Enrichment (EPC Product Catalog)", "milestone_alias": "EpcDataEnrichmentCompleted",
                "sequence": -1, "component": "api-source", "integration": epc_system,
                "is_milestone": True, "path_kind": "happy", "bpmn_kind": "subprocess",
                "source_type": "java_static_analysis", "trust_tier": "MED", "confidence": 0.9,
                "code_truth": {"verb": "GET", "path": "/productOffering | /productSpecification | /productOfferingPrice"},
            }
            for fact in enrichment_facts:
                # The taint scanner emits the same FQCN or method-scoped
                # identity as the mapping scanner.  Generic leaf fallback is
                # deliberately unnecessary for this evidence family.
                display = str(fact.get("source_identity") or "")
                key = _path_key(display)
                if not key:
                    continue
                row = {
                    "category": category, "step_id": step["id"], "step_name": step["name"],
                    "direction": "receives_field", "field_name": display,
                    "field_type": str(fact.get("field_type") or ""),
                    "object_name": Path(fact["file"]).stem, "repo": "api-source",
                    "file": fact["file"], "line": fact["line"], "integration": epc_system,
                    "confidence": 0.9, "source_type": "java_static_analysis",
                    "evidence": f"{fact['role']} extracted from current EPC-aware data-enrichment code",
                }
                source_detail_rows.append(row)
                life = lifecycles.setdefault((category, key), _new_lifecycle(display))
                life["identity"] = display
                _apply_source_fact(
                    life, system=epc_system, role=fact["role"],
                    stage="Data Enrichment (EPC Product Catalog)", evidence_type="JAVA_EPC_ENRICHMENT_CODE",
                    evidence_path=f"{fact['file']}:{fact['line']}", row=row, step=step,
                )
                life["receives"].append((-1, epc_system, "Data Enrichment (EPC Product Catalog)"))
                life["receive_steps"][epc_system].add(step["id"])

    # Versioned Spring configuration and deterministic Java mapping rules are
    # internal origins, not fabricated external systems.  Add them only for
    # exact mapping-source identities present in the current scan, so unused
    # configuration and rule members do not pollute lineage.
    configuration_facts = _scan_configuration_origin_facts(model)
    java_rule_facts = _scan_versioned_java_rule_origin_facts(model)
    internal_system = system_resolver.resolve("POM internal service")
    mapped_categories_by_source: dict[str, set[str]] = defaultdict(set)
    for link in mapping_links:
        mapped_categories_by_source[str(link.get("source_key") or "")].add(
            str(link.get("category") or "")
        )
    object_creation_facts = _scan_java_object_member_creation_facts(model)
    java_object_member_creation_source_facts = 0
    java_member_population_rejections = 0
    java_member_value_flow_edges = 0

    def creation_fact_systems(repo_name: str) -> list[str]:
        component = re.sub(r"-source$", "", str(repo_name or ""), flags=re.I)
        exact = _uniq(
            entry.get("name")
            for entry in model.get("systems_catalog", []) or []
            if component and component in {str(value) for value in entry.get("components") or []}
        )
        if component == "api-source":
            internal = system_resolver.resolve("POM internal service")
            return [internal] if system_resolver.is_canonical(internal) else []
        specific = [
            system for system in exact
            if system not in {"POM internal service", "Database (JDBC)"}
        ]
        return specific or [system for system in exact if system != "Database (JDBC)"]

    for fact in object_creation_facts:
        display = str(fact.get("target_identity") or fact.get("source_identity") or "")
        key = _path_key(display)
        # An exact Java target identity already present in the production
        # lifecycle is sufficient scope for a literal/UUID creation fact.  It
        # does not have to appear later as a mapping *source*.  Requiring that
        # accidentally discarded terminal response/error fields even when the
        # code created their exact DTO member deterministically.
        relation = str(fact.get("relation") or "UNVERIFIED_VALUE_FLOW")
        upstream_identity = str(fact.get("upstream_identity") or "")
        upstream_key = _path_key(upstream_identity)
        scope_key = _path_key(fact.get("scope_identity"))
        exact_scope_keys = {candidate for candidate in (key, scope_key) if candidate}
        # A typed getter assignment is itself an exact edge.  Materialise its
        # target lifecycle when either its canonical/local target or exact
        # upstream identity already has category-scoped evidence.  This closes
        # inter-DTO chains such as ProductOrder entity -> ProcessFlowParameters
        # without any leaf-name or repository-proximity inference.
        value_preserving_relations = {
            "VALUE_PRESERVING_MAP",
            "CONDITIONAL_VALUE_WITH_INTERNAL_FALLBACK",
        }
        if relation in value_preserving_relations and upstream_key:
            exact_scope_keys.add(upstream_key)
        categories_for_fact = sorted({
            category for category, lifecycle_key in lifecycles
            if lifecycle_key in exact_scope_keys
        })
        systems_for_fact = creation_fact_systems(str(fact.get("repo") or ""))
        if not categories_for_fact:
            continue
        for category in categories_for_fact:
            audit_system = (systems_for_fact or [internal_system or "UNRESOLVED_SYSTEM::JAVA_MEMBER_POPULATION"])[0]
            known_step = system_steps.get((category, audit_system)) or {}
            step = {
                "id": f"source-java-member-{norm(audit_system)}-{norm(category)}",
                "category": category,
                "name": f"Java object member population ({fact.get('repo')})",
                "milestone_alias": "JavaObjectMemberPopulated", "sequence": -1,
                "component": str(known_step.get("component") or re.sub(r"-source$", "", str(fact.get("repo") or ""))),
                "integration": audit_system, "is_milestone": False,
                "path_kind": "happy", "bpmn_kind": "java-value-flow",
                "source_type": "java_object_member_population", "trust_tier": "HIGH",
                "confidence": 0.97, "code_truth": {},
            }
            row = {
                "category": category, "step_id": step["id"], "step_name": step["name"],
                "direction": "transforms/maps", "field_name": display,
                "field_type": str(fact.get("field_type") or ""),
                "object_name": fact["source_object"], "repo": fact["repo"],
                "file": fact["file"], "line": fact["line"], "integration": audit_system,
                "confidence": 0.97, "source_type": "java_object_member_population",
                "evidence": (
                    f"Exact Java member population; relation={fact.get('relation')}; "
                    f"expression_kind={fact.get('expression_kind')}"
                ),
            }
            life = lifecycles.setdefault((category, key), _new_lifecycle(display))
            life["identity"] = display
            if relation == "CREATE_INTERNAL" and system_resolver.is_canonical(internal_system):
                _apply_source_fact(
                    life, system=internal_system, role="INTERNAL_JAVA_VALUE_CREATION",
                    stage=step["name"], evidence_type="JAVA_EXACT_INTERNAL_VALUE_CREATION",
                    evidence_path=fact["evidence_path"], row=row, step=step,
                    relation="CREATE_INTERNAL",
                )
                life["receives"].append((-1, internal_system, step["name"]))
                life["receive_steps"][internal_system].add(step["id"])
                java_object_member_creation_source_facts += 1
                continue
            _reject_source_fact(
                life,
                system=audit_system,
                role="JAVA_OBJECT_MEMBER_POPULATION",
                stage=step["name"],
                evidence_type="JAVA_OBJECT_MEMBER_POPULATION_NOT_ORIGIN",
                evidence_path=fact["evidence_path"],
                row=row,
                step=step,
                reason=(
                    "REJECTED_CONDITIONAL_VALUE_POPULATION_NOT_ORIGIN"
                    if relation == "CONDITIONAL_VALUE_WITH_INTERNAL_FALLBACK"
                    else "REJECTED_VALUE_PRESERVING_POPULATION_NOT_ORIGIN"
                    if relation == "VALUE_PRESERVING_MAP"
                    else "REJECTED_UNVERIFIED_VALUE_SEMANTICS"
                ),
                relation=relation,
                source_identity=upstream_identity,
                target_identity=display,
            )
            java_member_population_rejections += 1
            if relation == "CONDITIONAL_VALUE_WITH_INTERNAL_FALLBACK":
                fallback = {
                    "source_identity": upstream_identity,
                    "target_identity": display,
                    "fallback_relation": str(fact.get("fallback_relation") or "CREATE_INTERNAL"),
                    "fallback_expression_kind": str(fact.get("fallback_expression_kind") or ""),
                    "evidence_path": str(fact.get("evidence_path") or ""),
                    "system": audit_system,
                }
                if fallback not in life["conditional_fallbacks"]:
                    life["conditional_fallbacks"].append(fallback)
                _reject_source_fact(
                    life,
                    system=audit_system,
                    role="CONDITIONAL_INTERNAL_FALLBACK",
                    stage=step["name"],
                    evidence_type="JAVA_CONDITIONAL_INTERNAL_FALLBACK",
                    evidence_path=fact["evidence_path"],
                    row=row,
                    step=step,
                    reason="REJECTED_CONDITIONAL_FALLBACK_NOT_PRIMARY_ORIGIN",
                    relation="FALLBACKS_TO",
                    source_identity=upstream_identity,
                    target_identity=display,
                )
            if relation in value_preserving_relations and upstream_identity:
                source_object = upstream_identity.rsplit(".", 1)[0]
                source_display = upstream_identity.rsplit(".", 1)[-1]
                mapping_links.append({
                    "category": category,
                    "system": audit_system,
                    "target_system": "",
                    "source_identity": upstream_identity,
                    "target_identity": display,
                    "source_key": _path_key(upstream_identity),
                    "target_key": key,
                    "source_leaf": norm(_leaf_name(upstream_identity)),
                    "source_object": source_object,
                    "target_object": str(fact.get("source_object") or ""),
                    "source_display": source_display,
                    "target_display": str(fact.get("field_name") or ""),
                    "row": row,
                    "step": step,
                    "evidence": fact["evidence_path"],
                    "relation": relation,
                    "scope_identity": str(fact.get("scope_identity") or ""),
                })
                java_member_value_flow_edges += 1
    if internal_system and not internal_system.startswith("UNRESOLVED_SYSTEM::"):
        for fact in configuration_facts:
            display = str(fact.get("source_identity") or "")
            key = _path_key(display)
            for category in sorted(mapped_categories_by_source.get(key, set())):
                step = system_steps.get((category, internal_system)) or {
                    "id": f"source-internal-config-{norm(category)}", "category": category,
                    "name": "Versioned internal configuration",
                    "milestone_alias": "InternalConfigurationBound", "sequence": -3,
                    "component": "api-source", "integration": internal_system,
                    "is_milestone": False, "path_kind": "happy", "bpmn_kind": "configuration",
                    "source_type": "spring_configuration_binding", "trust_tier": "HIGH",
                    "confidence": 0.98, "code_truth": {"verb": "CONFIG", "path": fact.get("config_prefix")},
                }
                row = {
                    "category": category, "step_id": step["id"], "step_name": step["name"],
                    "direction": "receives_field", "field_name": display, "field_type": "",
                    "object_name": fact["source_object"], "repo": "api-source",
                    "file": fact["file"], "line": fact["line"], "integration": internal_system,
                    "confidence": 0.98, "source_type": "spring_configuration_binding",
                    "evidence": "Spring ConfigurationProperties + Java member + versioned YAML key",
                }
                source_detail_rows.append(row)
                life = lifecycles.setdefault((category, key), _new_lifecycle(display))
                life["identity"] = display
                _apply_source_fact(
                    life, system=internal_system, role=fact["role"],
                    stage="Versioned internal configuration",
                    evidence_type="SPRING_CONFIGURATION_BINDING",
                    evidence_path=fact["evidence_path"], row=row, step=step,
                )
                life["receives"].append((-3, internal_system, "Versioned internal configuration"))
                life["receive_steps"][internal_system].add(step["id"])

        for fact in java_rule_facts:
            display = str(fact.get("source_identity") or "")
            key = _path_key(display)
            for category in sorted(mapped_categories_by_source.get(key, set())):
                step = system_steps.get((category, internal_system)) or {
                    "id": f"source-internal-java-rule-{norm(category)}", "category": category,
                    "name": "Versioned Java rule assignment",
                    "milestone_alias": "InternalJavaRuleApplied", "sequence": -2,
                    "component": str(fact.get("file") or "").split("/", 1)[0],
                    "integration": internal_system,
                    "is_milestone": False, "path_kind": "happy", "bpmn_kind": "code_rule",
                    "source_type": "versioned_java_rule_assignment", "trust_tier": "HIGH",
                    "confidence": 0.97, "code_truth": {"verb": "CODE_RULE", "path": display},
                }
                row = {
                    "category": category, "step_id": step["id"], "step_name": step["name"],
                    "direction": "receives_field", "field_name": display,
                    "field_type": str(fact.get("field_type") or ""),
                    "object_name": fact["source_object"],
                    "repo": str(fact.get("file") or "").split("/", 1)[0],
                    "file": fact["file"], "line": fact["line"], "integration": internal_system,
                    "confidence": 0.97, "source_type": "versioned_java_rule_assignment",
                    "evidence": (
                        "Deterministic production Java builder/default assignments only; "
                        f"{fact.get('assignment_count') or 0} versioned assignment(s)"
                    ),
                }
                source_detail_rows.append(row)
                life = lifecycles.setdefault((category, key), _new_lifecycle(display))
                life["identity"] = display
                _apply_source_fact(
                    life, system=internal_system, role=fact["role"],
                    stage="Versioned Java rule assignment",
                    evidence_type="JAVA_VERSIONED_RULE_ASSIGNMENT",
                    evidence_path=fact["evidence_path"], row=row, step=step,
                )
                life["receives"].append((-2, internal_system, "Versioned Java rule assignment"))
                life["receive_steps"][internal_system].add(step["id"])

    # Maven OpenAPI generator executions bind one exact generated Java package
    # to one exact local inputSpec.  When that generated object occurs on the
    # source side of an explicit mapper edge, the package binding is direct
    # technical-source evidence.  No leaf-only or fuzzy package matching is
    # permitted here.
    codegen_bindings = [
        binding for binding in codegen_truth.get("bindings", []) or []
        if binding.get("model_package") and binding.get("system")
        and binding.get("origin_eligible", True)
    ]
    codegen_source_facts = 0
    for link in mapping_links:
        source_object_names = _uniq(
            part.strip()
            for part in re.split(r"\s*\|\s*", str(link.get("source_object") or ""))
        )
        matched_bindings: dict[tuple[str, str, str], dict] = {}
        for object_name in source_object_names:
            package_matches = [
                binding for binding in codegen_bindings
                if object_name == str(binding.get("model_package") or "")
                or object_name.startswith(str(binding.get("model_package") or "") + ".")
            ]
            if not package_matches:
                continue
            longest = max(len(str(binding.get("model_package") or "")) for binding in package_matches)
            for binding in package_matches:
                if len(str(binding.get("model_package") or "")) != longest:
                    continue
                matched_bindings[(
                    str(binding.get("system") or ""),
                    str(binding.get("model_package") or ""),
                    str(binding.get("spec_file") or ""),
                )] = {**binding, "source_object": object_name}
        source_life = lifecycles.get((str(link.get("category") or ""), str(link.get("source_key") or "")))
        if not source_life:
            continue
        row = link.get("row") or {}
        step = link.get("step") or {}
        for binding in matched_bindings.values():
            alignment = str(binding.get("contract_alignment") or "")
            confidence = (
                0.99 if alignment == "CODEGEN_INPUT_MATCHES_ACTIVE_SWAGGER"
                else 0.96 if alignment in {
                    "CODEGEN_INPUT_ACTIVE_SWAGGER_VERSION_DRIFT",
                    "NO_ACTIVE_SWAGGER_FOR_CODEGEN_SYSTEM",
                }
                else 0.9
            )
            evidence_path = (
                f"{binding.get('pom_file')} inputSpec->{binding.get('spec_file')} "
                f"modelPackage={binding.get('model_package')} -> "
                f"{binding.get('source_object')}.{link.get('source_display')} -> "
                f"{link.get('evidence')}"
            )
            evidence_row = {**row, "confidence": confidence}
            _apply_source_fact(
                source_life,
                system=str(binding.get("system") or ""),
                role="CODEGEN_CONTRACT_MAPPING_SOURCE",
                stage=str(step.get("milestone_alias") or step.get("name") or row.get("step_name") or ""),
                evidence_type=f"MAVEN_CODEGEN_MODEL_PACKAGE_BINDING::{alignment}",
                evidence_path=evidence_path,
                row=evidence_row,
                step=step,
            )
            codegen_source_facts += 1

    # Propagate proven upstream origins through explicit mapping edges.  This
    # resolves derived target fields without pretending that the mapper system
    # created the incoming value.  Only exact scoped identities are followed.
    lifecycle_leaf_index: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for (indexed_category, _indexed_key), indexed_life in lifecycles.items():
        lifecycle_leaf_index[(
            indexed_category,
            norm(_leaf_name(indexed_life.get("identity") or indexed_life.get("display"))),
        )].append(indexed_life)
    for _ in range(12):
        changed = False
        for link in mapping_links:
            category = str(link["category"])
            source_key = str(link["source_key"])
            target_key = str(link["target_key"])
            source_life = lifecycles.get((category, source_key))
            target_life = lifecycles.get((category, target_key))
            resolution_kind = "EXACT_SCOPED_MAPPING_IDENTITY"
            resolved_source_key = source_key
            if not source_life or not source_life.get("source_candidates"):
                array_variant = _single_parent_array_element_variant(source_key)
                array_life = lifecycles.get((category, array_variant)) if array_variant else None
                if array_life and array_life.get("source_candidates"):
                    source_life = array_life
                    resolved_source_key = array_variant
                    resolution_kind = "EXACT_ARRAY_ELEMENT_SCOPED_MAPPING_IDENTITY"
                else:
                    leaf_only_candidates = [
                        candidate_life
                        for candidate_life in lifecycle_leaf_index.get((category, link["source_leaf"]), [])
                        if candidate_life.get("source_candidates")
                        and (
                            not any(
                                "OPENAPI_2XX_RESPONSE" in str(candidate.get("evidence_type") or "")
                                for candidate in candidate_life.get("source_candidates") or []
                            )
                            or str(link.get("system") or "") in candidate_life.get("system_contexts", {})
                        )
                    ]
                    # Even a unique short-name hit is not identity evidence.
                    # Preserve it in the debug audit, but never propagate an
                    # origin through DTO/object boundaries on leaf equality.
                    if target_life:
                        for candidate_life in leaf_only_candidates:
                            for candidate in _effective_source_candidates(candidate_life):
                                _reject_source_fact(
                                    target_life,
                                    system=str(candidate.get("system") or ""),
                                    role="MAPPING_SOURCE_SHORT_NAME_ONLY",
                                    stage=str((link.get("step") or {}).get("name") or ""),
                                    evidence_type="MAPPING_CHAIN_CANDIDATE::SHORT_NAME_ONLY",
                                    evidence_path=(
                                        f"{candidate.get('evidence_path') or ''} -> "
                                        f"leaf:{link.get('source_leaf') or ''} -> {link.get('evidence') or ''}"
                                    ),
                                    row=link.get("row") or {},
                                    step=link.get("step") or {},
                                    reason="REJECTED_SHORT_NAME_ONLY",
                                    relation="VALUE_PRESERVING_MAP_CANDIDATE",
                                    source_identity=str(candidate_life.get("identity") or candidate_life.get("display") or ""),
                                    target_identity=str(target_life.get("identity") or target_life.get("display") or ""),
                                )
            effective_source_candidates = _effective_source_candidates(source_life or {})
            if not source_life or not target_life or not effective_source_candidates:
                continue
            existing_origin_edges = {
                (str(item.get("origin_fact_id") or ""), source_key, target_key)
                for item in target_life.get("source_candidates") or []
                if item.get("origin_fact_id")
            }
            for candidate in effective_source_candidates:
                origin_evidence_type = str(
                    candidate.get("origin_evidence_type") or candidate.get("evidence_type") or "SOURCE"
                )
                origin_evidence_path = str(
                    candidate.get("origin_evidence_path") or candidate.get("evidence_path") or ""
                )
                origin_role = str(candidate.get("origin_role") or candidate.get("role") or "SOURCE")
                origin_fact_id = str(candidate.get("origin_fact_id") or _stable_contract_id(
                    "origin-fact",
                    category,
                    candidate.get("system"),
                    origin_role,
                    candidate.get("stage"),
                    int(candidate.get("sequence") or 0),
                    origin_evidence_type,
                    origin_evidence_path,
                ))
                origin_edge = (origin_fact_id, source_key, target_key)
                if origin_edge in existing_origin_edges:
                    continue
                propagated = {
                    **candidate,
                    "origin_fact_id": origin_fact_id,
                    "origin_role": origin_role,
                    "origin_evidence_type": origin_evidence_type,
                    "origin_evidence_path": origin_evidence_path,
                    "source_identity": str(source_life.get("identity") or source_life.get("display") or ""),
                    "target_identity": str(target_life.get("identity") or target_life.get("display") or ""),
                    "mapping_hop_count": int(candidate.get("mapping_hop_count") or 0) + 1,
                    "role": f"MAPPED_FROM_{origin_role}",
                    "evidence_type": f"MAPPING_CHAIN::{resolution_kind}::{origin_evidence_type}",
                    "evidence_path": (
                        f"{origin_evidence_path} -> "
                        f"mapping-source:{source_key}=>{resolved_source_key} -> "
                        f"{link.get('evidence') or ''} -> "
                        f"{target_life.get('identity') or target_life.get('display')}"
                    ),
                    "confidence": min(
                        float(candidate.get("confidence") or 0),
                        0.9 if resolution_kind.startswith("UNIQUE_")
                        else 0.95 if resolution_kind == "EXACT_ARRAY_ELEMENT_SCOPED_MAPPING_IDENTITY"
                        else 1.0,
                    ),
                }
                target_life["source_candidates"].append(propagated)
                existing_origin_edges.add(origin_edge)
                target_life["source_systems"].add(str(propagated.get("system") or ""))
                target_life["source_roles"].add(str(propagated.get("role") or ""))
                target_life["source_stages"].add(str(propagated.get("stage") or ""))
                target_life["source_evidence_types"].add(str(propagated.get("evidence_type") or ""))
                target_life["source_evidence_paths"].add(str(propagated.get("evidence_path") or ""))
                for profile_alias in source_life.get("profile_aliases") or []:
                    if profile_alias not in target_life["profile_aliases"]:
                        target_life["profile_aliases"].append(dict(profile_alias))
                propagated_system = str(propagated.get("system") or "")
                if propagated_system:
                    propagated_context = target_life["system_contexts"][propagated_system]
                    propagated_context["source_roles"].add(str(propagated.get("role") or ""))
                    propagated_context["source_stages"].add(str(propagated.get("stage") or ""))
                    propagated_context["source_evidence_types"].add(str(propagated.get("evidence_type") or ""))
                    propagated_context["source_evidence_paths"].add(str(propagated.get("evidence_path") or ""))
                changed = True
        if not changed:
            break

    lifecycle_truth_cache: dict[tuple[str, str], dict] = {}
    for lifecycle_key, lifecycle in lifecycles.items():
        resolution = _resolve_source(lifecycle)
        lifecycle_truth_cache[lifecycle_key] = {
            "source_resolution": resolution,
            "owner_profile": _data_owner_profile(resolution),
            "impact_profile": _affected_system_profile(lifecycle, resolution),
        }

    # A workflow-változó eredete csak az egzakt, típusos getter-assignmenttel
    # bizonyított bemeneti identityből örökíthető. A rövid változónév keresési
    # index marad; sem origin-, sem owner-feloldási kulcs nem lehet.
    for contract in workflow_variable_contracts:
        exact_source_keys = {
            _path_key(item.get("field_identity"))
            for item in contract.get("source_identities") or []
            if _path_key(item.get("field_identity"))
        }
        proven = []
        for (category, lifecycle_key), cached in lifecycle_truth_cache.items():
            if lifecycle_key not in exact_source_keys:
                continue
            resolution = cached["source_resolution"]
            status = str(resolution.get("source_resolution_status") or "")
            origin = str(resolution.get("origin_system") or "")
            if not status.startswith("RESOLVED_") or not origin or origin == "UNRESOLVED_EVIDENCE_GAP":
                continue
            proven.append((category, origin, cached))
        origins = _uniq(origin for _category, origin, _cached in proven)
        if len(origins) != 1:
            contract["origin_propagation_status"] = (
                "BLOCKED_NO_EXACT_VALUE_SOURCE_IDENTITY" if not exact_source_keys
                else "UNRESOLVED_NO_SINGLE_LIFECYCLE_ORIGIN" if not origins
                else "BLOCKED_CONFLICTING_LIFECYCLE_ORIGINS"
            )
            contract["origin_system"] = ""
            contract["data_owner_system"] = ""
            contract["origin_source_categories"] = _uniq(category for category, _origin, _cached in proven)
            continue
        origin = origins[0]
        owner_systems = _uniq(
            str(cached["owner_profile"].get("data_owner_system") or "")
            for _category, _origin, cached in proven
        )
        contract["origin_propagation_status"] = "PROVEN_SINGLE_ORIGIN_VIA_WORKFLOW_VARIABLE"
        contract["origin_system"] = origin
        contract["data_owner_system"] = owner_systems[0] if len(owner_systems) == 1 else origin
        contract["origin_source_categories"] = _uniq(category for category, _origin, _cached in proven)
        contract["origin_evidence_paths"] = _uniq(
            str(cached["source_resolution"].get("origin_evidence_path") or "")
            for _category, _origin, cached in proven
        )

    profile_resolver = _FieldProfileResolver(model, codegen_truth)
    type_profile_cache: dict[tuple[str, str], dict] = {}
    for (profile_category, profile_key), profile_life in lifecycles.items():
        profile_identity = str(profile_life.get("identity") or profile_life.get("display") or "")
        type_profile_cache[(profile_category, profile_key)] = profile_resolver.profile(
            profile_identity, str(profile_life.get("display") or ""), profile_life, profile_category,
        )
    # A direct Java getter/setter or builder argument is compile-time proof
    # that the same runtime value crosses the mapper edge.  Use an exact
    # contract on either endpoint to close method-local type gaps, but never
    # apply this rule to converter expressions or already conflicting types.
    direct_assignment_type_inferences = 0
    for _ in range(4):
        changed = False
        for link in mapping_links:
            if not _is_direct_java_value_assignment(link):
                continue
            category = str(link.get("category") or "")
            source_key = (category, str(link.get("source_key") or ""))
            target_key = (category, str(link.get("target_key") or ""))
            source_profile = type_profile_cache.get(source_key)
            target_profile = type_profile_cache.get(target_key)
            if not source_profile or not target_profile:
                continue
            source_unresolved = str(source_profile.get("type_resolution_status") or "").startswith("UNRESOLVED")
            target_unresolved = str(target_profile.get("type_resolution_status") or "").startswith("UNRESOLVED")
            source_resolved = bool(source_profile.get("detected_data_type")) and "CONFLICT" not in str(source_profile.get("type_resolution_status") or "")
            target_resolved = bool(target_profile.get("detected_data_type")) and "CONFLICT" not in str(target_profile.get("type_resolution_status") or "")
            if source_unresolved and target_resolved:
                type_profile_cache[source_key] = _direct_assignment_type_profile(
                    target_profile, link, direction="TARGET",
                )
                direct_assignment_type_inferences += 1
                changed = True
            elif target_unresolved and source_resolved:
                type_profile_cache[target_key] = _direct_assignment_type_profile(
                    source_profile, link, direction="SOURCE",
                )
                direct_assignment_type_inferences += 1
                changed = True
        if not changed:
            break
    # The same full Java method/local identity has one compile-time type in the
    # current source snapshot irrespective of which BPMN category reuses it.
    # Copy only unanimous resolved truth; a single differing signature makes
    # this rule abstain for every unresolved category.
    profiles_by_identity: dict[str, list[dict]] = defaultdict(list)
    for (_category, profile_key), profile in type_profile_cache.items():
        if profile.get("detected_data_type") and "CONFLICT" not in str(profile.get("type_resolution_status") or ""):
            profiles_by_identity[profile_key].append(profile)
    cross_category_type_inferences = 0
    for lifecycle_key, profile in list(type_profile_cache.items()):
        if not str(profile.get("type_resolution_status") or "").startswith("UNRESOLVED"):
            continue
        candidates = profiles_by_identity.get(lifecycle_key[1], [])
        signatures = {
            (
                str(candidate.get("detected_data_type") or ""),
                str(candidate.get("data_type_format") or ""),
                str(candidate.get("current_data_length") or ""),
                str(candidate.get("data_domain") or ""),
            )
            for candidate in candidates
        }
        if len(signatures) != 1:
            continue
        strongest = max(candidates, key=lambda candidate: float(candidate.get("type_confidence") or 0))
        inferred = dict(strongest)
        inferred["type_resolution_status"] = "EXACT_JAVA_IDENTITY_CROSS_CATEGORY_CONSENSUS"
        inferred["type_evidence_scope"] = f"EXACT_JAVA_IDENTITY::{strongest.get('type_evidence_scope') or 'CONTRACT'}"
        inferred["type_confidence"] = min(float(strongest.get("type_confidence") or 0), 0.92)
        inferred["domain_confidence"] = min(float(strongest.get("domain_confidence") or 0), 0.92)
        inferred["type_evidence_authorities"] = _join([
            *str(strongest.get("type_evidence_authorities") or "").split(" | "),
            "JAVA_FULL_IDENTITY_CROSS_CATEGORY_CONSENSUS",
        ])
        inferred["type_evidence"] = _join([
            strongest.get("type_evidence"),
            f"FULL_JAVA_IDENTITY:{lifecycle_key[1]}",
        ])
        inferred["type_resolution_reason"] = (
            "Ugyanennek a teljes Java metódus/lokális mezőidentitásnak minden feloldott BPMN-"
            "kontextusban azonos a típusszerződése; eltérő jelölt esetén a szabály abstainelne."
        )
        type_profile_cache[lifecycle_key] = inferred
        cross_category_type_inferences += 1

    # A workflow-változó category-vetítése ugyanazt a típust/hosszstátuszt csak
    # az egzakt, típusos value-source identityből kaphatja meg. Konfliktus vagy
    # hiány esetén nincs UI-fallback és nincs kitalált category contract.
    for contract in workflow_variable_contracts:
        exact_source_keys = {
            _path_key(item.get("field_identity"))
            for item in contract.get("source_identities") or []
            if _path_key(item.get("field_identity"))
        }
        matching_profiles = []
        for lifecycle_key, lifecycle in lifecycles.items():
            if lifecycle_key[1] not in exact_source_keys:
                continue
            profile = type_profile_cache.get(lifecycle_key, {})
            detected = str(profile.get("detected_data_type") or "")
            status = str(profile.get("type_resolution_status") or "")
            if detected and detected.casefold() != "any" and "CONFLICT" not in status:
                matching_profiles.append(profile)
        detected_types = _uniq(str(profile.get("detected_data_type") or "") for profile in matching_profiles)
        if len(detected_types) != 1:
            contract["type_propagation_status"] = (
                "BLOCKED_NO_EXACT_VALUE_SOURCE_IDENTITY" if not exact_source_keys
                else "UNRESOLVED_NO_SINGLE_LIFECYCLE_TYPE" if not detected_types
                else "BLOCKED_CONFLICTING_LIFECYCLE_TYPES"
            )
            contract["detected_data_type"] = ""
            continue
        contract["type_propagation_status"] = "PROVEN_SINGLE_TYPE_VIA_WORKFLOW_VARIABLE"
        contract["detected_data_type"] = detected_types[0]
        for source_key, target_key in (
            ("data_type_format", "data_type_format"),
            ("current_data_length", "current_data_length"),
            ("type_length_status", "type_length_status"),
            ("declared_max_length", "declared_max_length"),
            ("observed_max_length", "observed_max_length"),
            ("suggested_max_length", "suggested_max_length"),
        ):
            values = _uniq(str(profile.get(source_key)) for profile in matching_profiles if profile.get(source_key) not in (None, ""))
            if len(values) == 1:
                value = values[0]
                contract[target_key] = int(value) if target_key.endswith("max_length") and value.isdigit() else value
    details: list[dict] = []
    for row in [*raw_rows, *source_detail_rows]:
        direction = str(row.get("direction") or "")
        raw_field = str(row.get("field_name") or "").strip()
        if not raw_field:
            continue
        step = _find_step(row, lookups)
        category = str(row.get("category") or step.get("category") or "")
        source, target = _mapping_parts(raw_field)
        field_name = target or source
        field_identity = _field_identity(field_name, row, "target" if direction == "transforms/maps" and target else "")
        identity_key = _path_key(field_identity)
        field_key = norm(_leaf_name(field_name))
        life = lifecycles.get((category, identity_key), _new_lifecycle(field_name))
        life.setdefault("identity", field_identity)
        cached_truth = lifecycle_truth_cache.get((category, identity_key))
        if cached_truth is None:
            source_resolution = _resolve_source(life)
            cached_truth = {
                "source_resolution": source_resolution,
                "owner_profile": _data_owner_profile(source_resolution),
                "impact_profile": _affected_system_profile(life, source_resolution),
            }
        source_resolution = cached_truth["source_resolution"]
        origin_system = str(source_resolution["origin_system"])
        owner_profile = cached_truth["owner_profile"]
        impact_profile = cached_truth["impact_profile"]
        type_profile = type_profile_cache.get((category, identity_key))
        if type_profile is None:
            type_profile = profile_resolver.profile(field_identity, field_name, life, category)
        truth_profile = _truth_convergence_profile(
            type_profile, source_resolution, owner_profile, impact_profile,
        )
        reliability_profile = _evidence_reliability_profile(
            type_profile, source_resolution, owner_profile, impact_profile, truth_profile,
        )
        system = _system(row, step, system_resolver)
        step = _effective_step(row, step, system, system_steps, system_resolver)
        transformed = bool(system and system in life["transforms"])
        mapping_target_system = ""
        if direction == "transforms/maps" and target:
            _source_object, target_object = _mapping_parts(row.get("object_name"))
            mapping_target_system = system_resolver.mapping_target_component_match(
                row.get("repo"), row.get("integration"),
                f"{target_object} {row.get('file') or ''}",
            )
        target_system = (
            system if direction in {"sends_field", "sends_to_endpoint"}
            else mapping_target_system
        )
        same_step_roundtrip = False
        if system:
            same_step_roundtrip = bool(
                life["sent_steps"][system]
                & life["transform_steps"][system]
                & life["receive_steps"][system]
            )
        code = step.get("code_truth") or {}
        details.append({
            "field_name": field_name,
            "field_semantic_class": _field_semantic_class(direction),
            "lineage_eligibility": "EVIDENCE_BACKED_PRODUCTION_FIELD",
            "normalized_field": field_key,
            "field_identity": field_identity,
            "normalized_identity": identity_key,
            "field_type": str(row.get("field_type") or ""),
            "object_name": str(row.get("object_name") or ""),
            **type_profile,
            **truth_profile,
            **reliability_profile,
            "mapping_source": source if direction == "transforms/maps" else "",
            "mapping_target": target if direction == "transforms/maps" else "",
            "transformation": f"{source} -> {target}" if direction == "transforms/maps" and target else "",
            "direction": direction,
            "flow_role": _role_for(direction, system, origin_system, transformed),
            "system_role": "",
            "origin_system": origin_system,
            "origin_basis": source_resolution["origin_basis"],
            "origin_step": source_resolution["origin_step"],
            "origin_cardinality": source_resolution.get("origin_cardinality") or (
                "SINGLE_PROVEN_ORIGIN" if str(source_resolution.get("source_resolution_status") or "").startswith("RESOLVED")
                else "ABSTAINED_EVIDENCE_GAP"
            ),
            "origin_variant_count": int(source_resolution.get("origin_variant_count") or (
                1 if str(source_resolution.get("source_resolution_status") or "").startswith("RESOLVED") else 0
            )),
            "origin_variants": source_resolution.get("origin_variants") or "",
            **owner_profile,
            "source_resolution_status": source_resolution["source_resolution_status"],
            "source_evidence_grade": source_resolution["source_evidence_grade"],
            "source_confidence": source_resolution["source_confidence"],
            "source_resolution_reason": source_resolution["source_resolution_reason"],
            "source_provenance_candidate_systems": source_resolution["source_provenance_candidate_systems"],
            "source_provenance_candidate_basis": source_resolution["source_provenance_candidate_basis"],
            "source_chain": source_resolution["source_chain"],
            "conditional_origin_status": (
                "CONDITIONAL_WITH_INTERNAL_FALLBACK"
                if life["conditional_fallbacks"] else "NO_CONDITIONAL_FALLBACK_EVIDENCE"
            ),
            "conditional_fallback_kind": _join(
                item.get("fallback_expression_kind") for item in life["conditional_fallbacks"]
            ),
            "conditional_fallback_evidence": _join(
                item.get("evidence_path") for item in life["conditional_fallbacks"]
            ),
            "source_candidate_count": source_resolution["source_candidate_count"],
            "source_supporting_fact_count": source_resolution["source_supporting_fact_count"],
            "source_evidence_family_count": source_resolution["source_evidence_family_count"],
            "source_evidence_path_count": source_resolution["source_evidence_path_count"],
            "source_evidence_families": source_resolution["source_evidence_families"],
            "source_conflicts": source_resolution["source_conflicts"],
            "target_system": target_system,
            "destination_systems": _join(life["targets"].keys()),
            **impact_profile,
            "transformed_before_response": "EVIDENCE_IN_SAME_STEP" if same_step_roundtrip else "NO_STATIC_EVIDENCE",
            "system": "",
            "source_systems": _join(life["source_systems"]),
            "source_role": _join(life["source_roles"]),
            "source_stage": _join(life["source_stages"]),
            "source_evidence_type": _join(life["source_evidence_types"]),
            "source_evidence_path": _join(life["source_evidence_paths"]),
            "coverage_status": "EVIDENCE_BACKED_SOURCE_LINEAGE" if life["source_systems"] else "FIELD_EVIDENCE_ONLY",
            "order_category": category,
            "step_sequence": int(step.get("sequence") or 0),
            "step_name": str(step.get("name") or row.get("step_name") or ""),
            "milestone": str(step.get("milestone_alias") or (step.get("name") if step.get("is_milestone") else "") or ""),
            "is_milestone": bool(step.get("is_milestone")),
            "path_kind": str(step.get("path_kind") or ""),
            "bpmn_kind": str(step.get("bpmn_kind") or ""),
            "integration": system,
            "component": str(step.get("component") or ""),
            "endpoint_method": str(code.get("verb") or ""),
            "endpoint_path": str(code.get("path") or ""),
            "endpoint_base_url": str(code.get("base_url_tst1") or ""),
            "request_dto": str(code.get("request_dto") or ""),
            "response_dto": str(code.get("response_dto") or ""),
            "repo": str(row.get("repo") or ""),
            "file": str(row.get("file") or ""),
            "line": int(row.get("line") or 0),
            "confidence": float(row.get("confidence") or step.get("confidence") or 0),
            "trust_tier": str(step.get("trust_tier") or ""),
            "source_type": str(row.get("source_type") or step.get("source_type") or ""),
            "evidence": str(row.get("evidence") or ""),
            "evidence_count": 1,
            "snapshot_generated_at": str(model.get("generated_at") or ""),
        })

    raw_detail_rows = len(details)
    _annotate_identity_scoped_process_bindings(details)
    movement_rows = _dedupe_detail_records(details)
    details = _aggregate_field_records(movement_rows)

    system_records: list[dict] = []
    for (category, identity_key), life in sorted(lifecycles.items()):
        cached_truth = lifecycle_truth_cache[(category, identity_key)]
        source_resolution = cached_truth["source_resolution"]
        origin_system = str(source_resolution["origin_system"])
        origin_systems = set(_split_joined(source_resolution.get("origin_systems") or origin_system))
        origin_sequence = int(source_resolution["origin_sequence"] or 0)
        owner_profile = cached_truth["owner_profile"]
        impact_profile = cached_truth["impact_profile"]
        identity = str(life.get("identity") or life.get("display") or "")
        profile = type_profile_cache[(category, identity_key)]
        truth_profile = _truth_convergence_profile(
            profile, source_resolution, owner_profile, impact_profile,
        )
        reliability_profile = _evidence_reliability_profile(
            profile, source_resolution, owner_profile, impact_profile, truth_profile,
        )
        external_origins = {item[1] for item in life["receives"] if item[1]}
        relevant_systems = (
            set(external_origins) | set(life["targets"]) | set(life["transforms"])
            | set(life["source_systems"]) | set(life["system_contexts"])
        )
        relevant_systems = {
            system for system in relevant_systems
            if system and not str(system).startswith("UNRESOLVED_SYSTEM::")
        }
        for system in sorted(relevant_systems, key=str.casefold):
            context = life["system_contexts"].get(system) or _new_system_context()
            steps_sorted = sorted(context["steps"].values(), key=lambda item: (item[0] or 10**9, item[1].casefold()))
            origin_flag = bool(
                system in origin_systems
                and str(source_resolution.get("source_resolution_status") or "").startswith("RESOLVED")
            )
            sent_flag = system in life["targets"]
            transform_flag = system in life["transforms"]
            received_flag = system in life["receive_steps"]
            same_step_roundtrip = bool(
                life["sent_steps"][system]
                & life["transform_steps"][system]
                & life["receive_steps"][system]
            )
            transformations = _join(life["transforms"].get(system, set()))
            source_roles = context.get("source_roles") or set()
            if "INBOUND_PAYLOAD_SOURCE" in source_roles:
                explicit_role = "INBOUND_ORIGIN"
            elif source_roles & {"ENRICHMENT_LOOKUP_FIELD", "ENRICHED_OUTPUT_FIELD"}:
                explicit_role = "ENRICHMENT_SOURCE"
            else:
                explicit_role = ""
            mapping_sources, mapping_targets = [], []
            for transformation in life["transforms"].get(system, set()):
                src, tgt = _mapping_parts(transformation)
                mapping_sources.append(src)
                mapping_targets.append(tgt)
            system_records.append({
                "field_name": life["display"],
                "field_semantic_class": "PRODUCTION_FIELD_SYSTEM_CONTEXT",
                "lineage_eligibility": "EVIDENCE_BACKED_PRODUCTION_FIELD",
                "normalized_field": norm(_leaf_name(life["display"])),
                "field_identity": identity,
                "normalized_identity": identity_key,
                "field_type": _join(context["types"]),
                "object_name": _join(context["objects"]),
                **profile,
                **truth_profile,
                **reliability_profile,
                "mapping_source": _join(mapping_sources),
                "mapping_target": _join(mapping_targets),
                "transformation": transformations,
                "direction": _join(["ORIGIN" if origin_flag else "", "SENT" if sent_flag else "", "TRANSFORMED" if transform_flag else ""]),
                "flow_role": explicit_role or _system_role(origin=origin_flag, sent=sent_flag, transformed=transform_flag, received=received_flag),
                "system_role": explicit_role or _system_role(origin=origin_flag, sent=sent_flag, transformed=transform_flag, received=received_flag),
                "origin_system": origin_system,
                "origin_basis": source_resolution["origin_basis"],
                "origin_step": source_resolution["origin_step"],
                "origin_cardinality": source_resolution.get("origin_cardinality") or (
                    "SINGLE_PROVEN_ORIGIN" if str(source_resolution.get("source_resolution_status") or "").startswith("RESOLVED")
                    else "ABSTAINED_EVIDENCE_GAP"
                ),
                "origin_variant_count": int(source_resolution.get("origin_variant_count") or len(origin_systems)),
                "origin_variants": source_resolution.get("origin_variants") or "",
                **owner_profile,
                "source_resolution_status": source_resolution["source_resolution_status"],
                "source_evidence_grade": source_resolution["source_evidence_grade"],
                "source_confidence": source_resolution["source_confidence"],
                "source_resolution_reason": source_resolution["source_resolution_reason"],
                "source_provenance_candidate_systems": source_resolution["source_provenance_candidate_systems"],
                "source_provenance_candidate_basis": source_resolution["source_provenance_candidate_basis"],
                "source_chain": source_resolution["source_chain"],
                "conditional_origin_status": (
                    "CONDITIONAL_WITH_INTERNAL_FALLBACK"
                    if life["conditional_fallbacks"] else "NO_CONDITIONAL_FALLBACK_EVIDENCE"
                ),
                "conditional_fallback_kind": _join(
                    item.get("fallback_expression_kind") for item in life["conditional_fallbacks"]
                ),
                "conditional_fallback_evidence": _join(
                    item.get("evidence_path") for item in life["conditional_fallbacks"]
                ),
                "source_candidate_count": source_resolution["source_candidate_count"],
                "source_supporting_fact_count": source_resolution["source_supporting_fact_count"],
                "source_evidence_family_count": source_resolution["source_evidence_family_count"],
                "source_evidence_path_count": source_resolution["source_evidence_path_count"],
                "source_evidence_families": source_resolution["source_evidence_families"],
                "source_conflicts": source_resolution["source_conflicts"],
                "target_system": system if sent_flag else "",
                "destination_systems": _join(life["targets"].keys()),
                **impact_profile,
                "transformed_before_response": "EVIDENCE_IN_SAME_STEP" if same_step_roundtrip else "NO_STATIC_EVIDENCE",
                "system": system,
                "source_systems": _join(life["source_systems"]),
                "source_role": _join(context.get("source_roles") or []),
                "source_stage": _join(context.get("source_stages") or []),
                "source_evidence_type": _join(context.get("source_evidence_types") or []),
                "source_evidence_path": _join(context.get("source_evidence_paths") or []),
                "coverage_status": "EVIDENCE_BACKED_SOURCE_LINEAGE" if source_roles else "EVIDENCE_BACKED_SYSTEM_RELEVANCE",
                "order_category": category,
                "step_sequence": _join([seq for seq, _name in steps_sorted]),
                "step_name": _join([name for _seq, name in steps_sorted]),
                "milestone": _join(context["milestones"]),
                "is_milestone": bool(context["milestones"]),
                "path_kind": "",
                "bpmn_kind": "",
                "integration": system,
                "component": _join(context["components"]),
                "endpoint_method": _join(context["methods"]),
                "endpoint_path": _join(context["paths"]),
                "endpoint_base_url": _join(context["base_urls"]),
                "request_dto": _join(context["request_dtos"]),
                "response_dto": _join(context["response_dtos"]),
                "repo": _join(context["repos"]),
                "file": _join(context["files"]),
                "line": 0,
                "confidence": context["confidence"],
                "trust_tier": context["trust"],
                "source_type": _join(context["source_types"]),
                "evidence": f"Aggregated from {len(context['evidence'])} distinct system-relevant evidence rows.",
                "evidence_count": len(context["evidence"]),
                "snapshot_generated_at": str(model.get("generated_at") or ""),
                "origin_sequence": origin_sequence,
            })

    category_links: dict[str, dict[str, set[str]]] = defaultdict(lambda: {
        "origin_systems": set(), "target_systems": set(), "directions": set(),
        "milestones": set(), "steps": set(), "source_systems": set(),
        "truth_statuses": set(),
    })
    for row in details:
        link = category_links[row["order_category"]]
        if row["origin_system"] and row["origin_system"] != "UNRESOLVED_EVIDENCE_GAP":
            link["origin_systems"].update(_split_joined(row["origin_system"]))
        for target_system in (
            *str(row.get("target_system") or "").split(" | "),
            *str(row.get("destination_systems") or "").split(" | "),
        ):
            if target_system:
                link["target_systems"].add(target_system)
        for source_system in str(row.get("source_systems") or "").split(" | "):
            if source_system and not source_system.startswith("UNRESOLVED_SYSTEM::"):
                link["source_systems"].add(source_system)
        link["directions"].add(row["direction"])
        if row.get("truth_status"):
            link["truth_statuses"].add(row["truth_status"])
        if row["milestone"]:
            link["milestones"].add(row["milestone"])
        if row["step_name"]:
            link["steps"].add(row["step_name"])

    # Complete inventory: every catalog system remains visible even when the
    # current static snapshot has no field-level relationship for it.
    records_by_system: dict[str, list[dict]] = defaultdict(list)
    for row in system_records:
        records_by_system[str(row.get("system") or "")].append(row)
    system_inventory = []
    for catalog_entry in model.get("systems_catalog", []) or []:
        name = str(catalog_entry.get("name") or "")
        rows = records_by_system.get(name, [])
        source_rows = [row for row in rows if row.get("source_role")]
        if source_rows:
            status = "SOURCE_LINEAGE_MAPPED"
        elif rows:
            status = "FIELD_RELEVANCE_MAPPED"
        else:
            status = "CATALOG_ONLY_NO_FIELD_EVIDENCE"
        system_inventory.append({
            "system": name,
            "coverage_status": status,
            "source_roles": _join(
                role for row in source_rows
                for role in str(row.get("source_role") or "").split(" | ")
            ),
            "field_rows": len(rows),
            "source_field_rows": len(source_rows),
            "unresolved_source_rows": sum(
                1 for row in rows if str(row.get("source_resolution_status") or "").startswith("UNRESOLVED")
            ),
            "type_profile_rows": sum(1 for row in rows if row.get("detected_data_type")),
            "type_quality_issue_rows": sum(
                1 for row in rows if row.get("type_length_status") in _TYPE_QUALITY_STATUSES
            ),
            "domain_quality_issue_rows": sum(
                1 for row in rows if row.get("data_domain_status") in _DOMAIN_QUALITY_STATUSES
            ),
            "categories": _join(row.get("order_category") for row in rows),
            "steps": _join(row.get("step_name") for row in rows),
            "components": _join(catalog_entry.get("components") or []),
            "swagger_specs": _join(spec.get("file") for spec in catalog_entry.get("specs") or []),
            "swagger_operations": int(catalog_entry.get("ops_count") or 0),
            "config_endpoints": len(catalog_entry.get("config_urls") or []),
            "description": str(catalog_entry.get("description") or ""),
            "data_stored": str(catalog_entry.get("data_stored") or ""),
            "notes": str(catalog_entry.get("notes") or ""),
        })

    categories = _uniq(row["order_category"] for row in details)
    facets = {
        "categories": categories,
        "origin_systems": _uniq(
            value
            for row in details
            if row.get("origin_system") != "UNRESOLVED_EVIDENCE_GAP"
            for value in _split_joined(row.get("origin_system"))
        ),
        "target_systems": _uniq(
            value
            for row in details
            for value in (
                *str(row.get("target_system") or "").split(" | "),
                *str(row.get("destination_systems") or "").split(" | "),
            )
        ),
        "directions": _uniq(row["direction"] for row in details),
        "milestones": _uniq(row["milestone"] for row in details),
        "steps": _uniq(row["step_name"] for row in details),
        "systems": _uniq(row["system"] for row in system_records),
        "source_systems": _uniq(value for row in details for value in str(row.get("source_systems") or "").split(" | ")),
        "source_roles": _uniq(value for row in details for value in str(row.get("source_role") or "").split(" | ")),
        "source_stages": _uniq(value for row in details for value in str(row.get("source_stage") or "").split(" | ")),
        "source_resolution_statuses": _uniq(row.get("source_resolution_status") for row in details),
        "source_evidence_grades": _uniq(row.get("source_evidence_grade") for row in details),
        "type_length_statuses": _uniq(row.get("type_length_status") for row in details),
        "type_resolution_statuses": _uniq(row.get("type_resolution_status") for row in details),
        "type_evidence_scopes": _uniq(row.get("type_evidence_scope") for row in details),
        "detected_data_types": _uniq(row.get("detected_data_type") for row in details),
        "data_domain_statuses": _uniq(row.get("data_domain_status") for row in details),
        "data_owner_statuses": _uniq(row.get("data_owner_status") for row in details),
        "system_impact_statuses": _uniq(row.get("system_impact_status") for row in details),
        "truth_statuses": _uniq(row.get("truth_status") for row in details),
        "quality_gate_statuses": _uniq(row.get("quality_gate_status") for row in details),
        "quality_priorities": _uniq(row.get("quality_priority") for row in details),
        "affected_systems": _uniq(value for row in details for value in str(row.get("affected_systems") or "").split(" | ")),
    }
    drilldown = {
        category: {key: _uniq(values) for key, values in category_links[category].items()}
        for category in categories
    }
    default_columns = [column["key"] for column in EXPORT_COLUMNS if column.get("default")]
    canonical_contexts, evidence_records, truth_claims = _build_truth_contract(
        details, model.get("root") or "",
    )
    source_candidate_audit = _build_source_candidate_audit(lifecycles, lifecycle_truth_cache)
    lineage_graph_edges = _build_lineage_graph_edges(mapping_links, source_candidate_audit)
    priority_rank = {"P0": 0, "P1": 1, "P2": 2, "P3": 3, "P4": 4}
    quality_records = sorted(
        (
            row for row in details
            if row.get("quality_priority") in priority_rank
        ),
        key=lambda row: (
            priority_rank[str(row.get("quality_priority"))],
            float(row.get("evidence_reliability_score") or 0),
            str(row.get("order_category") or "").casefold(),
            str(row.get("field_identity") or row.get("field_name") or "").casefold(),
        ),
    )
    return {
        "schema_version": EXPORT_SCHEMA_VERSION,
        "metadata": {
            "dashboard_version": str(model.get("dashboard_version") or ""),
            "generated_at": str(model.get("generated_at") or ""),
            "workspace_root": str(model.get("root") or ""),
            "source_scope": "current BPMN + Git repository code + config + relevant OpenAPI + all imported value-free order-example profiles",
            "field_truth_target": "AT_LEAST_99_PERCENT_EVIDENCE_RESOLVED_COVERAGE_WITH_SEPARATE_GOLDEN_CORPUS_PRECISION",
            "detail_rows": len(details),
            "raw_detail_rows": raw_detail_rows,
            "raw_data_io_rows": len(all_raw_rows),
            "eligible_data_io_rows": len(raw_rows),
            "excluded_nonproduction_data_io_rows": len(excluded_lineage_rows),
            "excluded_test_data_io_rows": sum(1 for row in excluded_lineage_rows if row["reason"].startswith("TEST_")),
            "excluded_static_constant_rows": sum(1 for row in excluded_lineage_rows if row["reason"] == "STATIC_CONSTANT_NOT_PAYLOAD_FIELD"),
            "excluded_utility_method_rows": sum(1 for row in excluded_lineage_rows if row["reason"] == "UTILITY_METHOD_NOT_PAYLOAD_FIELD"),
            "excluded_diagnostic_context_rows": sum(1 for row in excluded_lineage_rows if row["reason"] == "DIAGNOSTIC_CONTEXT_NOT_PAYLOAD_FIELD"),
            "excluded_java_declaration_movement_rows": sum(1 for row in excluded_lineage_rows if row["reason"] == "JAVA_DECLARATION_NOT_MOVEMENT_EVIDENCE"),
            "excluded_unevidenced_synthetic_rows": sum(1 for row in excluded_lineage_rows if row["reason"] == "UNEVIDENCED_SYNTHETIC_FIELD_ASSOCIATION"),
            "movement_rows": len(movement_rows),
            "deduplicated_rows": raw_detail_rows - len(details),
            "system_rows": len(system_records),
            "catalog_systems": len(system_inventory),
            "process_step_records": len(process_steps),
            "process_milestone_records": sum(1 for step in process_steps if step["is_milestone"]),
            "config_endpoint_records": len(config_endpoints),
            "config_component_records": len(model.get("config_components") or []),
            "mapped_source_systems": sum(1 for row in system_inventory if row["coverage_status"] == "SOURCE_LINEAGE_MAPPED"),
            "catalog_only_systems": sum(1 for row in system_inventory if row["coverage_status"] == "CATALOG_ONLY_NO_FIELD_EVIDENCE"),
            "enrichment_facts": len(enrichment_facts),
            "configuration_origin_facts": len(configuration_facts),
            "configuration_origin_mapping_identities": sum(
                1 for fact in configuration_facts
                if _path_key(fact.get("source_identity")) in mapped_categories_by_source
            ),
            "java_rule_origin_facts": len(java_rule_facts),
            "java_rule_origin_mapping_identities": sum(
                1 for fact in java_rule_facts
                if _path_key(fact.get("source_identity")) in mapped_categories_by_source
            ),
            "adapter_mapping_target_rows": sum(
                1 for row in details
                if row.get("direction") == "transforms/maps" and row.get("target_system")
            ),
            "adapter_mapping_target_systems": len({
                value
                for row in details if row.get("direction") == "transforms/maps"
                for value in str(row.get("target_system") or "").split(" | ")
                if value
            }),
            "openapi_2xx_response_source_facts": response_source_facts,
            "openapi_2xx_response_source_evidence_links": response_source_evidence_links,
            "openapi_2xx_contract_terminal_fields": response_contract_terminal_fields,
            "openapi_2xx_response_source_systems": len({
                row.get("integration") for row in source_detail_rows
                if row.get("source_type") == "openapi_code_bound_success_response" and row.get("integration")
            }),
            "explicit_source_participants": len(model.get("source_participants") or []),
            "order_example_documents": int((model.get("order_example_summary") or {}).get("documents") or 0),
            "order_example_profiles": int((model.get("order_example_summary") or {}).get("profiles") or 0),
            "order_example_field_observations": int((model.get("order_example_summary") or {}).get("field_observations") or 0),
            "order_example_null_observations": int((model.get("order_example_summary") or {}).get("null_observations") or 0),
            "order_example_raw_values_embedded": int((model.get("order_example_summary") or {}).get("raw_values_embedded") or 0),
            "codegen_contract_bindings": int((codegen_truth.get("metadata") or {}).get("binding_count") or 0),
            "codegen_contract_profiles": int((codegen_truth.get("metadata") or {}).get("profile_count") or 0),
            "codegen_contract_alignment_counts": dict((codegen_truth.get("metadata") or {}).get("contract_alignment_counts") or {}),
            "direct_assignment_type_inferences": direct_assignment_type_inferences,
            "cross_category_type_inferences": cross_category_type_inferences,
            "java_object_member_creation_source_facts": java_object_member_creation_source_facts,
            "java_member_population_rejections": java_member_population_rejections,
            "java_member_value_flow_edges": java_member_value_flow_edges,
            "conditional_internal_fallback_rows": sum(
                1 for row in details
                if row.get("conditional_origin_status") == "CONDITIONAL_WITH_INTERNAL_FALLBACK"
            ),
            "conditional_internal_fallback_audit_rejections": sum(
                1 for life in lifecycles.values()
                for candidate in life.get("rejected_source_candidates") or []
                if candidate.get("rejection_reason") == "REJECTED_CONDITIONAL_FALLBACK_NOT_PRIMARY_ORIGIN"
            ),
            "codegen_mapping_source_facts": codegen_source_facts,
            "mapstruct_mapper_contracts": len(mapstruct_contracts),
            "mapstruct_request_field_bridge_facts": mapstruct_request_field_bridge_facts,
            "workflow_global_variable_contracts": len(workflow_variable_contracts),
            "resolved_source_rows": sum(
                1 for row in details if str(row.get("source_resolution_status") or "").startswith("RESOLVED")
            ),
            "unresolved_source_rows": sum(
                1 for row in details if str(row.get("source_resolution_status") or "").startswith("UNRESOLVED")
            ),
            "source_resolution_coverage": round(
                sum(1 for row in details if str(row.get("source_resolution_status") or "").startswith("RESOLVED"))
                / len(details), 6,
            ) if details else 0.0,
            "source_coverage_is_accuracy_certification": False,
            "source_accuracy_certification_status": "NOT_INDEPENDENTLY_CERTIFIED_USE_GOLDEN_CORPUS",
            "single_origin_rows": sum(1 for row in details if row.get("origin_cardinality") == "SINGLE_PROVEN_ORIGIN"),
            "context_dependent_origin_rows": sum(1 for row in details if row.get("origin_cardinality") == "CONTEXT_DEPENDENT_PROVEN_VARIANTS"),
            "abstained_origin_rows": sum(1 for row in details if str(row.get("origin_cardinality") or "").startswith("ABSTAINED")),
            "mapping_chain_resolved_source_rows": sum(
                1 for row in details if "MAPPING_CHAIN::" in str(row.get("source_evidence_type") or "")
            ),
            "array_element_mapping_resolved_source_rows": sum(
                1 for row in details
                if "MAPPING_CHAIN::EXACT_ARRAY_ELEMENT_SCOPED_MAPPING_IDENTITY::"
                in str(row.get("source_evidence_type") or "")
            ),
            "fqcn_scoped_field_identity_rows": sum(
                1 for row in details
                if re.match(r"^(?:[a-z_][A-Za-z0-9_$]*\.){2,}[A-Z][A-Za-z0-9_$]*\.", str(row.get("field_identity") or ""))
            ),
            "global_builder_field_identity_rows": sum(
                1 for row in details
                if str(row.get("field_identity") or "").casefold().startswith("builder.")
            ),
            "method_scoped_java_identity_rows": sum(
                1 for row in details if "::" in str(row.get("field_identity") or "")
            ),
            "typed_rows": sum(1 for row in details if row.get("detected_data_type")),
            "concrete_conflict_free_type_rows": sum(
                1 for row in details
                if row.get("detected_data_type")
                and str(row.get("detected_data_type") or "").casefold() != "any"
                and "CONFLICT" not in str(row.get("type_resolution_status") or "")
            ),
            "type_resolution_coverage": round(
                sum(
                    1 for row in details
                    if row.get("detected_data_type")
                    and str(row.get("detected_data_type") or "").casefold() != "any"
                    and "CONFLICT" not in str(row.get("type_resolution_status") or "")
                ) / len(details), 6,
            ) if details else 0.0,
            "type_coverage_is_accuracy_certification": False,
            "type_accuracy_certification_status": "NOT_INDEPENDENTLY_CERTIFIED_USE_GOLDEN_CORPUS",
            "unresolved_type_rows": sum(
                1 for row in details if str(row.get("type_resolution_status") or "").startswith("UNRESOLVED")
            ),
            "unconstrained_any_type_rows": sum(
                1 for row in details
                if str(row.get("detected_data_type") or "").casefold() == "any"
            ),
            "conflicted_type_rows": sum(
                1 for row in details if "CONFLICT" in str(row.get("type_resolution_status") or "")
            ),
            "type_gap_or_conflict_rows": sum(
                1 for row in details
                if not row.get("detected_data_type")
                or str(row.get("detected_data_type") or "").casefold() == "any"
                or "CONFLICT" in str(row.get("type_resolution_status") or "")
            ),
            "sample_contract_nonconformance_rows": sum(
                1 for row in details
                if row.get("type_resolution_status") == "OBSERVED_VALUE_SCHEMA_NONCONFORMANCE"
            ),
            "type_quality_issue_rows": sum(
                1 for row in details if row.get("type_length_status") in _TYPE_QUALITY_STATUSES
            ),
            "domain_quality_issue_rows": sum(
                1 for row in details if row.get("data_domain_status") in _DOMAIN_QUALITY_STATUSES
            ),
            "resolved_data_owner_rows": sum(1 for row in details if str(row.get("data_owner_status") or "").startswith("PROVEN")),
            "resolved_domain_rows": sum(
                1 for row in details
                if row.get("data_domain_status") not in _DOMAIN_QUALITY_STATUSES
                and row.get("data_domain_status") != ""
            ),
            "resolved_system_impact_rows": sum(1 for row in details if row.get("system_impact_status") == "EVIDENCE_BACKED_COMPLETE_FOR_CURRENT_SNAPSHOT"),
            "unresolved_system_impact_rows": sum(1 for row in details if row.get("system_impact_status") != "EVIDENCE_BACKED_COMPLETE_FOR_CURRENT_SNAPSHOT"),
            "suggested_type_length_rows": sum(
                1 for row in details if row.get("suggested_data_type") or row.get("suggested_max_length") is not None
            ),
            "declared_length_rows": sum(1 for row in details if row.get("declared_max_length") is not None),
            "observed_length_rows": sum(1 for row in details if row.get("observed_max_length") is not None),
            "recommended_length_rows": sum(1 for row in details if row.get("suggested_max_length") is not None),
            "current_length_contract_resolved_rows": sum(
                1 for row in details
                if row.get("current_data_length_status")
                and row.get("current_data_length_status") != "UNRESOLVED"
            ),
            "current_length_contract_coverage": round(
                sum(
                    1 for row in details
                    if row.get("current_data_length_status")
                    and row.get("current_data_length_status") != "UNRESOLVED"
                ) / len(details), 6,
            ) if details else 0.0,
            "truth_multi_source_consensus_rows": sum(
                1 for row in details if row.get("truth_status") == "PROVEN_MULTI_SOURCE_CONSENSUS"
            ),
            "quality_blocked_rows": sum(
                1 for row in details if str(row.get("quality_gate_status") or "").startswith("BLOCKED")
            ),
            "quality_p0_rows": sum(1 for row in details if row.get("quality_priority") == "P0"),
            "quality_p1_rows": sum(1 for row in details if row.get("quality_priority") == "P1"),
            "quality_p2_rows": sum(1 for row in details if row.get("quality_priority") == "P2"),
            "quality_p3_rows": sum(1 for row in details if row.get("quality_priority") == "P3"),
            "quality_p4_rows": sum(1 for row in details if row.get("quality_priority") == "P4"),
            "quality_p5_rows": sum(1 for row in details if row.get("quality_priority") == "P5"),
            "average_evidence_reliability_score": round(
                sum(float(row.get("evidence_reliability_score") or 0) for row in details) / len(details), 1,
            ) if details else 0.0,
            "average_source_quality_score": round(
                sum(float(row.get("source_quality_score") or 0) for row in details) / len(details), 1,
            ) if details else 0.0,
            "average_data_quality_score": round(
                sum(float(row.get("data_quality_score") or 0) for row in details) / len(details), 1,
            ) if details else 0.0,
            "truth_current_snapshot_proven_rows": sum(
                1 for row in details if row.get("truth_status") == "PROVEN_CURRENT_STATIC_SNAPSHOT"
            ),
            "truth_partial_gap_rows": sum(
                1 for row in details if row.get("truth_status") == "PARTIAL_STATIC_EVIDENCE_GAP"
            ),
            "truth_conflict_rows": sum(
                1 for row in details if row.get("truth_status") == "STATIC_EVIDENCE_CONFLICT"
            ),
            "canonical_context_records": len(canonical_contexts),
            "structured_evidence_records": len(evidence_records),
            "truth_claim_records": len(truth_claims),
            "truth_claim_namespace_records": sum(
                int(claim.get("claim_namespace_count") or 0) for claim in truth_claims
            ),
            "evidence_fact_records_with_repository_commit": sum(
                1 for fact in evidence_records if fact.get("commit_sha")
            ),
            "source_candidate_audit_records": len(source_candidate_audit),
            "typed_lineage_graph_edges": len(lineage_graph_edges),
            "published_origin_graph_edges": sum(
                1 for edge in lineage_graph_edges if edge.get("publishable_origin_support")
            ),
            "source_candidate_rejections": sum(
                1 for item in source_candidate_audit if item.get("decision") == "REJECTED"
            ),
            "source_candidate_conflict_blocks": sum(
                1 for item in source_candidate_audit if item.get("decision") == "BLOCKED_CONFLICTING_SCOPE"
            ),
            "raw_values_embedded_in_truth_contract": 0,
            "openapi_operations": len(operation_catalog),
            "code_truth_bound_operations": sum(1 for operation in operation_catalog if operation.get("step_refs")),
            "verified_mapping_rows": int((model.get("mapping_quality_report") or {}).get("verified_mappings") or len(model.get("mappings") or [])),
            "raw_mapping_candidates": int((model.get("mapping_quality_report") or {}).get("raw_candidates") or len(model.get("mappings") or [])),
            "rejected_mapping_candidates": int((model.get("mapping_quality_report") or {}).get("rejected_candidates") or 0),
        },
        "columns": EXPORT_COLUMNS,
        "default_columns": default_columns,
        "default_sort": [
            {"key": "order_category", "direction": "asc"},
            {"key": "step_sequence", "direction": "asc"},
            {"key": "field_name", "direction": "asc"},
        ],
        "facets": facets,
        "drilldown": drilldown,
        "records": details,
        "system_records": system_records,
        "system_inventory": system_inventory,
        "quality_records": quality_records,
        "operation_catalog": operation_catalog,
        "process_steps": process_steps,
        "config_endpoints": config_endpoints,
        "config_components": model.get("config_components") or [],
        "canonical_contexts": canonical_contexts,
        "evidence_records": evidence_records,
        "truth_claims": truth_claims,
        "source_candidate_audit": source_candidate_audit,
        "lineage_graph_edges": lineage_graph_edges,
        "workflow_variable_contracts": workflow_variable_contracts,
        "help_content": model.get("help_content") or {},
        "lineage_exclusion_summary": {
            "total": len(excluded_lineage_rows),
            "by_reason": {
                reason: sum(1 for row in excluded_lineage_rows if row["reason"] == reason)
                for reason in sorted({row["reason"] for row in excluded_lineage_rows})
            },
            "policy": "ONLY_EVIDENCE_BACKED_PRODUCTION_FIELD_MOVEMENTS; TEST_CONSTANT_UTILITY_DIAGNOSTIC_DECLARATION_ONLY_AND_UNEVIDENCED_SYNTHETIC_ROWS_ARE_EXCLUDED",
        },
    }


def ui_contract(index: dict) -> dict:
    """Return the compact contract embedded in the standalone master HTML.

    The compound field search must never guess an origin from the first sent
    step.  A field name can have several context-specific, evidence-backed
    sources, so the value-free summary below exposes every proven origin and
    destination while keeping unresolved contexts explicit.
    """
    truth: dict[str, dict] = {}
    for row in index.get("records", []):
        key = str(row.get("normalized_field") or "").strip()
        if not key:
            continue
        entry = truth.setdefault(key, {
            "name": str(row.get("field_name") or key),
            "categories": set(),
            "origins": set(),
            "data_owners": set(),
            "targets": set(),
            "affected_systems": set(),
            "source_roles": set(),
            "truth_statuses": set(),
            "quality_gate_statuses": set(),
            "quality_priorities": set(),
            "quality_blocked_contexts": 0,
            "evidence_reliability_scores": [],
            "source_quality_scores": [],
            "data_quality_scores": [],
            "truth_conflict_contexts": 0,
            "truth_gap_contexts": 0,
            "truth_consensus_contexts": 0,
            "resolved_contexts": 0,
            "unresolved_contexts": 0,
            "contexts": {},
        })
        if row.get("order_category"):
            entry["categories"].add(str(row["order_category"]))
        status = str(row.get("source_resolution_status") or "")
        origin = str(row.get("origin_system") or "")
        if status.startswith("RESOLVED_") and origin and origin != "UNRESOLVED_EVIDENCE_GAP":
            entry["origins"].update(_split_joined(origin))
            entry["resolved_contexts"] += 1
        else:
            entry["unresolved_contexts"] += 1
        if str(row.get("data_owner_status") or "").startswith("PROVEN") and row.get("data_owner_system"):
            entry["data_owners"].update(_split_joined(row["data_owner_system"]))
        destinations = str(row.get("destination_systems") or row.get("target_system") or "")
        for target in destinations.split(" | "):
            if target.strip():
                entry["targets"].add(target.strip())
        for role in str(row.get("source_role") or "").split(" | "):
            if role.strip():
                entry["source_roles"].add(role.strip())
        for system in str(row.get("affected_systems") or "").split(" | "):
            if system.strip():
                entry["affected_systems"].add(system.strip())
        truth_status = str(row.get("truth_status") or "")
        if truth_status:
            entry["truth_statuses"].add(truth_status)
        if truth_status == "STATIC_EVIDENCE_CONFLICT":
            entry["truth_conflict_contexts"] += 1
        elif truth_status == "PARTIAL_STATIC_EVIDENCE_GAP":
            entry["truth_gap_contexts"] += 1
        elif truth_status == "PROVEN_MULTI_SOURCE_CONSENSUS":
            entry["truth_consensus_contexts"] += 1
        quality_gate = str(row.get("quality_gate_status") or "")
        quality_priority = str(row.get("quality_priority") or "")
        if quality_gate:
            entry["quality_gate_statuses"].add(quality_gate)
        if quality_priority:
            entry["quality_priorities"].add(quality_priority)
        if quality_gate.startswith("BLOCKED"):
            entry["quality_blocked_contexts"] += 1
        entry["evidence_reliability_scores"].append(float(row.get("evidence_reliability_score") or 0))
        entry["source_quality_scores"].append(float(row.get("source_quality_score") or 0))
        entry["data_quality_scores"].append(float(row.get("data_quality_score") or 0))
        context_key = "::".join((str(row.get("order_category") or ""), str(row.get("normalized_identity") or "")))
        entry["contexts"][context_key] = {
            "identity": str(row.get("field_identity") or row.get("field_name") or ""),
            "field_identity": str(row.get("field_identity") or row.get("field_name") or ""),
            "category": str(row.get("order_category") or ""),
            "order_category": str(row.get("order_category") or ""),
            "step_name": str(row.get("step_name") or ""),
            "milestone": str(row.get("milestone") or ""),
            "process_scope_status": str(row.get("process_scope_status") or ""),
            "process_binding_candidate_count": int(float(row.get("process_binding_candidate_count") or 0)),
            "identity_scoped_step_name": str(row.get("identity_scoped_step_name") or ""),
            "identity_scoped_milestone": str(row.get("identity_scoped_milestone") or ""),
            "identity_scoped_endpoint_method": str(row.get("identity_scoped_endpoint_method") or ""),
            "identity_scoped_endpoint_path": str(row.get("identity_scoped_endpoint_path") or ""),
            "identity_scoped_systems": str(row.get("identity_scoped_systems") or ""),
            "identity_scoped_target_systems": str(row.get("identity_scoped_target_systems") or ""),
            "integration": str(row.get("integration") or ""),
            "origin": origin if status.startswith("RESOLVED_") else "",
            "origins": _split_joined(origin) if status.startswith("RESOLVED_") else [],
            "data_owner": str(row.get("data_owner_system") or "") if str(row.get("data_owner_status") or "").startswith("PROVEN") else "",
            "data_owner_status": str(row.get("data_owner_status") or ""),
            "targets": sorted(target.strip() for target in destinations.split(" | ") if target.strip()),
            "affected_systems": sorted(system.strip() for system in str(row.get("affected_systems") or "").split(" | ") if system.strip()),
            "system_impact_status": str(row.get("system_impact_status") or ""),
            "source_status": status,
            "source_resolution_status": status,
            "source_grade": str(row.get("source_evidence_grade") or "GAP"),
            "source_confidence": float(row.get("source_confidence") or 0),
            "source_provenance_candidate_systems": str(row.get("source_provenance_candidate_systems") or ""),
            "source_provenance_candidate_basis": str(row.get("source_provenance_candidate_basis") or ""),
            "detected_type": str(row.get("detected_data_type") or ""),
            "type_candidates": str(row.get("data_type_candidates") or ""),
            "type_status": str(row.get("type_resolution_status") or row.get("type_length_status") or ""),
            "type_resolution_status": str(row.get("type_resolution_status") or ""),
            "type_length_status": str(row.get("type_length_status") or ""),
            "sample_contract_conformance_status": str(row.get("sample_contract_conformance_status") or ""),
            "sample_contract_nonconforming_types": str(row.get("sample_contract_nonconforming_types") or ""),
            "type_scope": str(row.get("type_evidence_scope") or "EVIDENCE_GAP"),
            "type_confidence": float(row.get("type_confidence") or 0),
            "data_domain": str(row.get("data_domain") or ""),
            "data_domain_status": str(row.get("data_domain_status") or ""),
            "domain_confidence": float(row.get("domain_confidence") or 0),
            "truth_status": truth_status,
            "truth_confidence": float(row.get("truth_confidence") or 0),
            "truth_evidence_families": str(row.get("truth_evidence_families") or ""),
            "truth_assertion": str(row.get("truth_assertion") or ""),
            "truth_conflicts": str(row.get("truth_conflicts") or ""),
            "truth_gaps": str(row.get("truth_gaps") or ""),
            "truth_required_action": str(row.get("truth_required_action") or ""),
            "quality_gate_status": quality_gate,
            "quality_priority": quality_priority,
            "evidence_reliability_score": float(row.get("evidence_reliability_score") or 0),
            "source_quality_score": float(row.get("source_quality_score") or 0),
            "data_quality_score": float(row.get("data_quality_score") or 0),
            "type_quality_score": float(row.get("type_quality_score") or 0),
            "domain_quality_score": float(row.get("domain_quality_score") or 0),
            "system_impact_quality_score": float(row.get("system_impact_quality_score") or 0),
            "quality_failure_modes": str(row.get("quality_failure_modes") or ""),
            "quality_required_action": str(row.get("quality_required_action") or ""),
            "endpoint_method": str(row.get("endpoint_method") or ""),
            "endpoint_path": str(row.get("endpoint_path") or ""),
            "file": str(row.get("file") or ""),
            "line": int(row.get("line") or 0),
            "truth_scope": str(row.get("truth_scope") or ""),
        }

    field_truth = {}
    for key, entry in sorted(truth.items()):
        resolved = int(entry["resolved_contexts"])
        unresolved = int(entry["unresolved_contexts"])
        resolution = "RESOLVED" if resolved and not unresolved else "PARTIAL" if resolved else "UNRESOLVED"
        field_truth[key] = {
            "name": entry["name"],
            "categories": sorted(entry["categories"]),
            "origins": sorted(entry["origins"]),
            "data_owners": sorted(entry["data_owners"]),
            "targets": sorted(entry["targets"]),
            "affected_systems": sorted(entry["affected_systems"]),
            "source_roles": sorted(entry["source_roles"]),
            "truth_statuses": sorted(entry["truth_statuses"]),
            "quality_gate_statuses": sorted(entry["quality_gate_statuses"]),
            "quality_priorities": sorted(entry["quality_priorities"]),
            "quality_blocked_contexts": int(entry["quality_blocked_contexts"]),
            "minimum_evidence_reliability_score": min(entry["evidence_reliability_scores"], default=0),
            "average_source_quality_score": round(sum(entry["source_quality_scores"]) / len(entry["source_quality_scores"]), 1) if entry["source_quality_scores"] else 0,
            "average_data_quality_score": round(sum(entry["data_quality_scores"]) / len(entry["data_quality_scores"]), 1) if entry["data_quality_scores"] else 0,
            "truth_conflict_contexts": int(entry["truth_conflict_contexts"]),
            "truth_gap_contexts": int(entry["truth_gap_contexts"]),
            "truth_consensus_contexts": int(entry["truth_consensus_contexts"]),
            "resolution": resolution,
            "resolved_contexts": resolved,
            "unresolved_contexts": unresolved,
            "contexts": sorted(entry["contexts"].values(), key=lambda item: (item["category"].casefold(), item["identity"].casefold())),
        }

    for workflow_contract in index.get("workflow_variable_contracts", []) or []:
        key = str(workflow_contract.get("field_key") or "")
        if key in field_truth:
            field_truth[key]["workflow_scope"] = workflow_contract

    contract = {
        key: index[key]
        for key in ("schema_version", "metadata", "columns", "default_columns", "default_sort", "facets", "drilldown", "help_content")
    }
    contract["lineage_exclusion_summary"] = index.get("lineage_exclusion_summary") or {}
    contract["field_truth"] = field_truth
    return contract
