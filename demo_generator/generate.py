"""Generate a coherent fictional source pack and read model."""

from __future__ import annotations

import hashlib
import json
import random
import re
import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Any, Iterable
from xml.etree import ElementTree as ET

from .blueprint import DEFAULT_GENERATOR_VERSION, normalise_blueprint
from .domains import CategorySpec, DomainPack, FieldSpec, SystemSpec, get_domain_pack

_BPMN_NS = "http://www.omg.org/spec/BPMN/20100524/MODEL"
_BPMNDI_NS = "http://www.omg.org/spec/BPMN/20100524/DI"
_DC_NS = "http://www.omg.org/spec/DD/20100524/DC"
_DI_NS = "http://www.omg.org/spec/DD/20100524/DI"
_DEMO_NS = "https://demo.invalid/bpmn-lineage"
ET.register_namespace("bpmn", _BPMN_NS)
ET.register_namespace("bpmndi", _BPMNDI_NS)
ET.register_namespace("dc", _DC_NS)
ET.register_namespace("di", _DI_NS)
ET.register_namespace("demo", _DEMO_NS)


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _slug(value: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return text or "demo"


def _operation_id(system: SystemSpec, action: str) -> str:
    """Return the shared operation identity used by BPMN, config and OpenAPI."""

    return f"{_slug(system.name).replace('-', '')}-{action}"


def _camel_to_snake(value: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", value).lower()


def _java_name(value: str) -> str:
    return value[:1].upper() + value[1:]


def _stable_id(seed: int, namespace: str, *parts: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, ":".join([namespace, str(seed), *parts])))


def _write_text(root: Path, relative: str, content: str) -> None:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.rstrip() + "\n", encoding="utf-8", newline="\n")


def _write_json(root: Path, relative: str, value: Any) -> None:
    _write_text(root, relative, json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))


def _schema_for_field(field: FieldSpec) -> dict[str, Any]:
    if field.json_type == "array":
        schema: dict[str, Any] = {"type": "array", "items": {"type": field.item_type or "string"}}
    else:
        schema = {"type": field.json_type}
    if field.format:
        schema["format"] = field.format
    if field.max_length:
        schema["maxLength"] = field.max_length
    return schema


def _value_for_field(field: FieldSpec, seed: int, index: int) -> Any:
    name = field.name.lower()
    if field.json_type == "boolean":
        return (seed + index) % 2 == 0
    if field.json_type == "integer":
        return 2 + ((seed + index * 7) % 28)
    if field.json_type == "number":
        return round(120.0 + ((seed + index * 37) % 8000) / 10.0, 2)
    if field.json_type == "array":
        return [f"demo-tag-{(seed + index + offset) % 9 + 1}" for offset in range(2)]
    if field.format == "uuid" or name.endswith("id") or name.endswith("ref"):
        return _stable_id(seed, "demo-value", field.name, str(index))
    if field.format == "date-time" or name.endswith("at") or "date" in name:
        day = 1 + ((seed + index) % 25)
        hour = (seed + index * 3) % 24
        return f"2026-01-{day:02d}T{hour:02d}:00:00Z"
    if "amount" in name:
        return round(250.0 + ((seed + index * 11) % 5000) / 10.0, 2)
    if "currency" in name:
        return "DMC"
    if "priority" in name or "band" in name or "class" in name:
        return "standard"
    if "code" in name or "hub" in name or "sector" in name:
        return f"DEMO-{(seed + index) % 90 + 10:02d}"
    return f"demo-{_slug(field.name)}-{(seed + index) % 97 + 1:02d}"


def _pick_categories(pack: DomainPack, shape: dict[str, int]) -> list[CategorySpec]:
    result = list(pack.categories[: shape["category_count"]])
    while len(result) < shape["category_count"]:
        index = len(result) + 1
        result.append(CategorySpec(f"{pack.key}-scenario-{index}", f"Scenario {index}", "Synthetic orchestration scenario."))
    return result


def _pick_systems(pack: DomainPack, shape: dict[str, int]) -> list[SystemSpec]:
    result = list(pack.systems[: shape["system_count"]])
    while len(result) < shape["system_count"]:
        index = len(result) + 1
        result.append(SystemSpec(f"auxiliary-relay-{index}", f"Auxiliary Relay {index}", "supporting integration", "Demo Platform Team"))
    return result


def _pick_fields(pack: DomainPack, shape: dict[str, int]) -> list[FieldSpec]:
    result = list(pack.fields[: shape["field_count"]])
    while len(result) < shape["field_count"]:
        index = len(result) + 1
        result.append(FieldSpec(f"extensionField{index}", "string", "Synthetic extension field.", None, 32, required=False))
    return result


def _java_type(field: FieldSpec) -> str:
    if field.json_type == "boolean":
        return "Boolean"
    if field.json_type == "integer":
        return "Integer"
    if field.json_type == "number":
        return "BigDecimal"
    if field.json_type == "array":
        return "List<String>"
    return "String"


def _java_record(package: str, name: str, fields: list[FieldSpec]) -> str:
    imports = ["import java.util.List;"]
    if any(field.json_type == "number" for field in fields):
        imports.append("import java.math.BigDecimal;")
    annotations = "import jakarta.validation.constraints.NotBlank;\nimport jakarta.validation.constraints.Size;"
    declarations = []
    methods = []
    for field in fields:
        java_type = _java_type(field)
        annotation = ""
        if field.required and field.json_type == "string":
            annotation += "@NotBlank "
        if field.max_length and field.json_type == "string":
            annotation += f"@Size(max = {field.max_length}) "
        declarations.append(f"    {annotation}private {java_type} {field.name};")
        cap = _java_name(field.name)
        methods.extend([
            f"    public {java_type} get{cap}() {{ return {field.name}; }}",
            f"    public void set{cap}({java_type} {field.name}) {{ this.{field.name} = {field.name}; }}",
            "",
        ])
    return "\n".join(
        [
            f"package {package}.model;",
            "",
            *imports,
            annotations,
            "",
            f"/** Synthetic contract generated by BPMN Lineage Demo Generator. */",
            f"public class {name} {{",
            *declarations,
            "",
            f"    public {name}() {{}}",
            "",
            *methods,
            "}",
        ]
    )


def _java_mapper(package: str, fields: list[FieldSpec]) -> str:
    assignments = "\n".join(f"        target.set{_java_name(field.name)}(source.get{_java_name(field.name)}());" for field in fields)
    return "\n".join(
        [
            f"package {package}.mapping;",
            "",
            f"import {package}.model.OrderRequest;",
            f"import {package}.model.OrderResponse;",
            "",
            "/** Explicit value-preserving mapping used as demo lineage evidence. */",
            "public final class OrderMapper {",
            "    private OrderMapper() {}",
            "",
            "    public static OrderResponse toResponse(OrderRequest source) {",
            "        OrderResponse target = new OrderResponse();",
            assignments,
            "        return target;",
            "    }",
            "}",
        ]
    )


def _java_service(package: str, system: SystemSpec, fields: list[FieldSpec]) -> str:
    class_name = _java_name(_slug(system.name).replace("-", " ").title().replace(" ", "")) + "Client"
    return "\n".join(
        [
            f"package {package}.client;",
            "",
            f"import {package}.model.OrderRequest;",
            "import org.springframework.web.service.annotation.HttpExchange;",
            "import org.springframework.web.service.annotation.PostExchange;",
            "",
            f"/** Typed HTTP boundary for the fictional {system.name}. */",
            "@HttpExchange",
            f"public interface {class_name} {{",
            "    @PostExchange(\"/v1/records\")",
            "    void submit(OrderRequest request);",
            "}",
        ]
    )


def _java_orchestrator(package: str, system: SystemSpec) -> str:
    client_name = _java_name(_slug(system.name).replace('-', ' ').title().replace(' ', '')) + "Client"
    client_variable = _slug(system.name).replace('-', '') + "Client"
    return "\n".join(
        [
            f"package {package}.service;",
            "",
            "import org.springframework.stereotype.Service;",
            f"import {package}.client.{client_name};",
            "",
            "/** Coordinates the fictional process without external side effects in the demo. */",
            "@Service",
            "public final class OrderOrchestrator {",
            f"    private final {client_name} {client_variable};",
            "",
            f"    public OrderOrchestrator({client_name} {client_variable}) {{ this.{client_variable} = {client_variable}; }}",
            "",
            "    public String accept(String requestId) {",
            "        return \"accepted:\" + requestId;",
            "    }",
            "}",
        ]
    )


def _java_controller(package: str) -> str:
    return "\n".join(
        [
            f"package {package}.web;",
            "",
            f"import {package}.service.OrderOrchestrator;",
            "import org.springframework.web.bind.annotation.PostMapping;",
            "import org.springframework.web.bind.annotation.RequestMapping;",
            "import org.springframework.web.bind.annotation.RestController;",
            "",
            "@RestController",
            "@RequestMapping(\"/v1/records\")",
            "public final class OrderController {",
            "    private final OrderOrchestrator orchestrator;",
            "",
            "    public OrderController(OrderOrchestrator orchestrator) { this.orchestrator = orchestrator; }",
            "",
            "    @PostMapping",
            "    public String submit(String requestId) { return orchestrator.accept(requestId); }",
            "}",
        ]
    )


def _java_application(package: str) -> str:
    return "\n".join(
        [
            f"package {package};",
            "",
            "import org.springframework.boot.SpringApplication;",
            "import org.springframework.boot.autoconfigure.SpringBootApplication;",
            "",
            "@SpringBootApplication",
            "public class DemoApplication {",
            "    public static void main(String[] args) { SpringApplication.run(DemoApplication.class, args); }",
            "}",
        ]
    )


def _pom_xml(group_id: str, artifact_id: str) -> str:
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>{group_id}</groupId>
  <artifactId>{artifact_id}</artifactId>
  <version>1.0.0-demo</version>
  <properties>
    <java.version>21</java.version>
    <spring-boot.version>3.3.0</spring-boot.version>
  </properties>
  <dependencies>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId><version>${{spring-boot.version}}</version></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-validation</artifactId><version>${{spring-boot.version}}</version></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-test</artifactId><version>${{spring-boot.version}}</version><scope>test</scope></dependency>
  </dependencies>
</project>'''


def _generate_bpmn(category: CategorySpec, systems: list[SystemSpec], fields: list[FieldSpec], seed: int, step_count: int, operations_per_spec: int) -> str:
    definitions = ET.Element(f"{{{_BPMN_NS}}}definitions", {"id": f"Definitions_{_slug(category.key)}", "targetNamespace": _DEMO_NS})
    process = ET.SubElement(definitions, f"{{{_BPMN_NS}}}process", {"id": f"Process_{_slug(category.key)}", "name": category.name, "isExecutable": "true"})
    doc = ET.SubElement(process, f"{{{_BPMN_NS}}}documentation")
    doc.text = category.description
    start_id = f"Start_{_slug(category.key)}"
    ET.SubElement(process, f"{{{_BPMN_NS}}}startEvent", {"id": start_id, "name": "Start"})
    task_names = ["Capture request", "Validate request", "Enrich context", "Reserve capacity", "Plan execution", "Submit downstream", "Confirm result", "Close workflow"]
    while len(task_names) < step_count:
        task_names.insert(-1, f"Policy checkpoint {len(task_names) - 6}")
    node_ids = [start_id]
    operation_actions = ("submit", "validate", "retrieve", "amend", "cancel", "search")[:operations_per_spec]
    for index in range(step_count):
        node_id = f"Task_{_slug(category.key)}_{index + 1:02d}"
        task = ET.SubElement(process, f"{{{_BPMN_NS}}}serviceTask", {"id": node_id, "name": task_names[index]})
        ext = ET.SubElement(task, f"{{{_BPMN_NS}}}extensionElements")
        system = systems[index % len(systems)]
        operation = _operation_id(system, operation_actions[index % len(operation_actions)])
        ET.SubElement(ext, f"{{{_DEMO_NS}}}binding", {"system": system.key, "operationId": operation, "fieldPath": f"$.{fields[index % len(fields)].name}"})
        node_ids.append(node_id)
    end_id = f"End_{_slug(category.key)}"
    ET.SubElement(process, f"{{{_BPMN_NS}}}endEvent", {"id": end_id, "name": "End"})
    node_ids.append(end_id)
    for index in range(len(node_ids) - 1):
        ET.SubElement(process, f"{{{_BPMN_NS}}}sequenceFlow", {"id": f"Flow_{_slug(category.key)}_{index + 1:02d}", "sourceRef": node_ids[index], "targetRef": node_ids[index + 1]})

    diagram = ET.SubElement(definitions, f"{{{_BPMNDI_NS}}}BPMNDiagram", {"id": f"Diagram_{_slug(category.key)}"})
    plane = ET.SubElement(diagram, f"{{{_BPMNDI_NS}}}BPMNPlane", {"id": f"Plane_{_slug(category.key)}", "bpmnElement": f"Process_{_slug(category.key)}"})
    for index, node_id in enumerate(node_ids):
        shape = ET.SubElement(plane, f"{{{_BPMNDI_NS}}}BPMNShape", {"id": f"Shape_{node_id}", "bpmnElement": node_id})
        ET.SubElement(shape, f"{{{_DC_NS}}}Bounds", {"x": str(80 + index * 180), "y": "120", "width": "150", "height": "70"})
    for index in range(len(node_ids) - 1):
        edge = ET.SubElement(plane, f"{{{_BPMNDI_NS}}}BPMNEdge", {"id": f"Edge_Flow_{_slug(category.key)}_{index + 1:02d}", "bpmnElement": f"Flow_{_slug(category.key)}_{index + 1:02d}"})
        ET.SubElement(edge, f"{{{_DI_NS}}}waypoint", {"x": str(230 + index * 180), "y": "155"})
        ET.SubElement(edge, f"{{{_DI_NS}}}waypoint", {"x": str(260 + index * 180), "y": "155"})
    ET.indent(definitions, space="  ")
    return ET.tostring(definitions, encoding="unicode")


def _generate_svg(category: CategorySpec, step_count: int) -> str:
    width = max(900, 220 * (step_count + 1))
    boxes = []
    arrows = []
    for index in range(step_count):
        x = 40 + index * 190
        boxes.append(f'<rect x="{x}" y="70" width="160" height="70" rx="10" fill="#e9f3ff" stroke="#246bce"/>')
        boxes.append(f'<text x="{x + 12}" y="100" font-family="Arial" font-size="13" fill="#102a43">Step {index + 1}</text>')
        boxes.append(f'<text x="{x + 12}" y="122" font-family="Arial" font-size="11" fill="#52606d">synthetic evidence</text>')
        if index:
            arrows.append(f'<path d="M {x - 30} 105 H {x - 2}" stroke="#6b8fc7" stroke-width="2" marker-end="url(#arrow)"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="210" viewBox="0 0 {width} 210">
  <title>{category.name} — synthetic process</title>
  <defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#6b8fc7"/></marker></defs>
  <rect width="100%" height="100%" fill="#f8fbff"/>
  <text x="40" y="35" font-family="Arial" font-size="18" font-weight="600" fill="#102a43">{category.name}</text>
  {''.join(arrows)}{''.join(boxes)}
</svg>'''


def _openapi_spec(pack: DomainPack, system: SystemSpec, fields: list[FieldSpec], operations_per_spec: int, seed: int) -> dict[str, Any]:
    resource = _slug(pack.product_name).replace("-", "")
    entity = _java_name(resource[:1] + resource[1:]) or "DemoRecord"
    properties = {field.name: _schema_for_field(field) for field in fields}
    required = [field.name for field in fields if field.required]
    request_name = f"{entity}Request"
    response_name = f"{entity}Response"
    paths: dict[str, Any] = {}
    operation_templates = [
        ("submit", "post", f"/v1/{resource}", "Create a synthetic record."),
        ("validate", "post", f"/v1/{resource}/validate", "Validate a synthetic record."),
        ("retrieve", "get", f"/v1/{resource}/{{id}}", "Retrieve a synthetic record."),
        ("amend", "patch", f"/v1/{resource}/{{id}}", "Amend a synthetic record."),
        ("cancel", "delete", f"/v1/{resource}/{{id}}", "Cancel a synthetic record."),
        ("search", "get", f"/v1/{resource}", "Search synthetic records."),
    ]
    for action, method, path, summary in operation_templates[:operations_per_spec]:
        operation: dict[str, Any] = {
            "operationId": _operation_id(system, action),
            "summary": summary,
            "tags": [system.key],
            "responses": {"200": {"description": "Synthetic success", "content": {"application/json": {"schema": {"$ref": f"#/components/schemas/{response_name}"}}}}},
        }
        if method in {"post", "put", "patch"}:
            operation["requestBody"] = {"required": True, "content": {"application/json": {"schema": {"$ref": f"#/components/schemas/{request_name}"}}}}
        if "{id}" in path:
            operation["parameters"] = [{"name": "id", "in": "path", "required": True, "schema": {"type": "string", "format": "uuid"}}]
        paths.setdefault(path, {})[method] = operation
    return {
        "openapi": "3.0.3",
        "info": {"title": f"{system.name} API", "version": "1.0.0-demo", "description": f"Fictional contract for {system.name}."},
        "servers": [{"url": f"https://{system.key}.demo.invalid"}],
        "tags": [{"name": system.key, "description": system.role}],
        "paths": paths,
        "components": {"schemas": {
            request_name: {"type": "object", "properties": properties, "required": required, "additionalProperties": False},
            response_name: {"type": "object", "properties": properties, "required": required, "additionalProperties": False},
        }},
        "x-demo": {"synthetic": True, "generator": DEFAULT_GENERATOR_VERSION, "seed": seed, "system": system.key},
    }


def _config(pack: DomainPack, systems: list[SystemSpec], categories: list[CategorySpec], operations_per_spec: int) -> dict[str, Any]:
    endpoints = []
    for system in systems:
        endpoints.append({
            "system": system.name,
            "system_key": system.key,
            "role": system.role,
            "base_url": f"https://{system.key}.demo.invalid",
            "credential_ref": f"${{{_slug(system.key).upper()}_TOKEN}}",
            "operations": [_operation_id(system, action) for action in ("submit", "validate", "retrieve", "amend", "cancel", "search")[:operations_per_spec]],
        })
    return {
        "schema_version": "demo-config/1.0",
        "project": {"name": pack.product_name, "company": pack.company_name, "description": "Fictional, source-free demonstration profile."},
        "paths": {"repos_subdir": "pom-repos", "configs_subdir": "pom-configs", "swaggers_subdir": "Swaggers", "output_subdir": "_lineage_output"},
        "order_categories": [category.name for category in categories],
        "integrations": [system.name for system in systems],
        "endpoint_catalog": endpoints,
        "url_integration_rules": [[f"{system.key}.demo.invalid", system.name] for system in systems],
        "task_prefix_to_component": {system.key: system.key for system in systems},
        "swagger_title_to_integration": [[f"{system.name} API", system.name] for system in systems],
        "security": {"tokens_from_environment_only": True, "demo_hosts_only": True},
    }


def _build_read_model(pack: DomainPack, categories: list[CategorySpec], systems: list[SystemSpec], fields: list[FieldSpec], operations_per_spec: int, seed: int, manifest_id: str, shape: dict[str, int]) -> dict[str, Any]:
    categories_out = []
    steps_out = []
    endpoints_out = []
    fields_out = []
    mappings_out = []
    field_lineage: list[dict[str, Any]] = []
    payloads: dict[str, Any] = {}
    step_payloads: dict[str, Any] = {}
    evidence: list[dict[str, Any]] = []
    operation_actions = ("submit", "validate", "retrieve", "amend", "cancel", "search")[:operations_per_spec]

    for system in systems:
        for action in operation_actions:
            endpoint_id = f"endpoint:{system.key}:{action}"
            endpoints_out.append({"id": endpoint_id, "system": system.name, "system_key": system.key, "method": "GET" if action in {"retrieve", "search"} else ("DELETE" if action == "cancel" else ("PATCH" if action == "amend" else "POST")), "path": f"/v1/{_slug(pack.product_name)}/{action}", "status": "ACTIVE", "synthetic": True})
    for cat_index, category in enumerate(categories):
        category_id = f"category:{_slug(category.key)}"
        category_steps: list[str] = []
        for step_index in range(shape["steps_per_category"]):
            step_id = f"step:{_slug(category.key)}:{step_index + 1:02d}"
            system = systems[(cat_index + step_index) % len(systems)]
            action = operation_actions[step_index % len(operation_actions)]
            endpoint_id = f"endpoint:{system.key}:{action}"
            field_ids = []
            for field_index, field in enumerate(fields):
                if field_index % max(1, shape["steps_per_category"] // 3) == step_index % max(1, shape["steps_per_category"] // 3) or field_index == step_index % len(fields):
                    field_id = f"field:{_slug(category.key)}:{field.name}"
                    field_ids.append(field_id)
                    if not any(item.get("id") == field_id for item in fields_out):
                        origin = systems[(cat_index + field_index) % len(systems)]
                        affected = []
                        for offset, role in enumerate(("ORIGIN", "TRANSFORMER", "TARGET")):
                            affected_system = systems[(cat_index + field_index + offset) % len(systems)]
                            if not any(item["system"] == affected_system.name for item in affected):
                                affected.append({"system": affected_system.name, "system_key": affected_system.key, "roles": [role]})
                        observed = _value_for_field(field, seed, field_index)
                        observed_length = len(observed) if isinstance(observed, str) else None
                        fields_out.append({
                            "id": field_id,
                            "name": field.name,
                            "normalized_field": field.name.lower(),
                            "full_identity": {"system": origin.name, "object_type": f"{_java_name(_slug(pack.product_name).replace('-', ''))}Record", "java_path": f"{_java_name(_slug(pack.product_name).replace('-', ''))}Record.{field.name}", "json_path": f"$.{field.name}", "direction": "INBOUND", "operation": {"method": "POST", "path": f"/v1/{_slug(pack.product_name)}/records"}, "contract_version": "1.0.0-demo", "order_category": category.name},
                            "origin": {"system": origin.name, "system_key": origin.key, "status": "PROVEN", "basis": [f"evidence:{field_id}:origin"]},
                            "data_owner": {"system": origin.name, "system_key": origin.key, "status": "PROVEN", "basis": [f"evidence:{field_id}:origin"]},
                            "current_type": {"value": field.json_type, "format": field.format, "status": "PROVEN", "basis": [f"evidence:{field_id}:contract"]},
                            "current_length": {"value": field.max_length, "status": "PROVEN" if field.max_length else "NO_DECLARED_UPPER_BOUND", "basis": [f"evidence:{field_id}:contract"]},
                            "observed_profile": {"observed_type": field.json_type, "min": observed_length, "max": observed_length, "p95": observed_length, "document_count": shape["order_example_count"], "coverage": 1.0, "status": "OBSERVED_PROFILE_AVAILABLE"},
                            "suggestion": {"type": field.json_type, "format": field.format, "max_length": field.max_length, "status": "RECOMMENDED", "basis": ["synthetic-contract", "synthetic-profile"]},
                            "affected_systems": affected,
                            "truth_status": "PROVEN_SYNTHETIC_STATIC",
                            "quality": {"publishable": True, "synthetic_only": True, "conflicts": [], "gaps": []},
                        })
                    origin_field = next(item for item in fields_out if item["id"] == field_id)
                    mappings_out.append({"id": f"mapping:{step_id}:{field.name}", "step_id": step_id, "field_id": field_id, "source": origin_field["full_identity"], "target": {"system": system.name, "object_type": "DownstreamRecord", "java_path": f"DownstreamRecord.{field.name}", "json_path": f"$.{field.name}"}, "relation": "VALUE_PRESERVING_MAP", "status": "PROVEN", "synthetic": True})
            category_steps.append(step_id)
            steps_out.append({"id": step_id, "step_id": step_id, "bpmn_node_id": f"Task_{_slug(category.key)}_{step_index + 1:02d}", "name": ["Capture request", "Validate request", "Enrich context", "Reserve capacity", "Plan execution", "Submit downstream", "Confirm result", "Close workflow"][step_index % 8], "step_name": ["Capture request", "Validate request", "Enrich context", "Reserve capacity", "Plan execution", "Submit downstream", "Confirm result", "Close workflow"][step_index % 8], "order_category": category.name, "category": category.name, "sequence_index": step_index + 1, "milestone": f"M{step_index + 1:02d}", "systems": [system.name], "integration": system.name, "endpoint_ids": [endpoint_id], "field_ids": sorted(set(field_ids)), "evidence_status": "PROVEN_SYNTHETIC_STATIC", "synthetic": True})
            step_payloads[step_id] = {"request": {"endpoint_id": endpoint_id, "fields": sorted(set(field_ids))}, "response": {"endpoint_id": endpoint_id, "fields": sorted(set(field_ids))}, "synthetic": True}
        categories_out.append({"id": category_id, "key": category.key, "name": category.name, "description": category.description, "confidence": 1.0, "step_ids": category_steps, "steps": category_steps, "synthetic": True})

    field_index_by_name = {field.name: index for index, field in enumerate(fields)}
    for item in fields_out:
        origin_repo = f"{_slug(item['origin']['system'])}-service"
        origin_package = f"demo.{_slug(pack.key)}.orchestrator.{_slug(item['origin']['system_key']).replace('-', '')}"
        field_lineage.append({"field_id": item["id"], "field_name": item["name"], "category": item["full_identity"]["order_category"], "origin": item["origin"], "owner": item["data_owner"], "affected_systems": item["affected_systems"], "steps": [step["id"] for step in steps_out if item["id"] in step.get("field_ids", [])], "mappings": [mapping["id"] for mapping in mappings_out if mapping["field_id"] == item["id"]], "synthetic": True})
        evidence.extend([
            {"id": f"evidence:{item['id']}:origin", "claim_type": "CLAIM_ORIGIN", "field_id": item["id"], "family": "SYNTHETIC_JAVA_MAPPING", "file": f"pom-repos/{origin_repo}/src/main/java/{origin_package.replace('.', '/')}/mapping/OrderMapper.java", "line": 12 + field_index_by_name.get(item["name"], 0), "grade": "HIGH", "confidence": 1.0, "synthetic": True},
            {"id": f"evidence:{item['id']}:contract", "claim_type": "CLAIM_CURRENT_TYPE", "field_id": item["id"], "family": "SYNTHETIC_OPENAPI", "file": f"Swaggers/{_slug(item['origin']['system'])}.openapi.json", "path": f"#/components/schemas/Record/properties/{item['name']}", "grade": "HIGH", "confidence": 1.0, "synthetic": True},
        ])
    for field in fields:
        payloads[f"{_java_name(_slug(pack.product_name).replace('-', ''))}Record"] = {"kind": "synthetic", "fields": [{"name": item.name, "type": item.json_type, "format": item.format} for item in fields], "sample": {item.name: _value_for_field(item, seed, index) for index, item in enumerate(fields)}}
    process_graph = {"nodes": [{"id": step["id"], "kind": "serviceTask", "label": step["name"], "category": step["category"]} for step in steps_out], "edges": [{"source": categories[cat_index].name, "target": steps_out[cat_index * shape["steps_per_category"]]["id"], "relation": "STARTS"} for cat_index in range(len(categories))]}
    analysis = {
        "schema_version": "demo-read-model/1.0",
        "dashboard_version": "demo-1.0.0",
        "project": {"name": pack.product_name, "company": pack.company_name, "domain": pack.key},
        "categories": categories_out,
        "order_categories": categories_out,
        "steps": steps_out,
        "process_steps": steps_out,
        "systems": [{"id": f"system:{system.key}", "key": system.key, "name": system.name, "role": system.role, "owner_team": system.owner_team, "confidence": 1.0, "synthetic": True} for system in systems],
        "endpoints": endpoints_out,
        "fields": fields_out,
        "mappings": mappings_out,
        "field_lineage": field_lineage,
        "evidence": evidence,
        "payloads": payloads,
        "step_payloads": step_payloads,
        "process_graph": process_graph,
        "quality": {"publishable": True, "synthetic_only": True, "origin_conflicts": 0, "identity_gaps": 0, "source_free": True},
    }
    process_view = {"categories": categories_out, "steps": steps_out, "category_count": len(categories_out), "step_count": len(steps_out)}
    return {"contract_version": "lineage-core-contract/1.0", "scope": {"tenant_id": "demo-tenant", "workspace_id": "demo-workspace", "project_id": _slug(pack.key)}, "manifest_id": manifest_id, "analysis": analysis, "process_view": process_view}


def _manifest_id(blueprint: dict[str, Any], domain: str, seed: int) -> str:
    return _sha256(_canonical({"blueprint": blueprint, "domain": domain, "seed": seed}))[:32]


def _file_inventory(root: Path) -> list[dict[str, Any]]:
    entries = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name in {"manifest.json", "SECURITY_REPORT.md"}:
            continue
        data = path.read_bytes()
        relative = path.relative_to(root).as_posix()
        entries.append({"path": relative, "bytes": len(data), "sha256": _sha256(data)})
    return entries


def generate_dataset(output_dir: str | Path, *, domain: str = "logistics", seed: int = 20260904, blueprint: dict[str, Any] | None = None) -> dict[str, Any]:
    """Generate a complete fictional source pack and return its manifest."""

    root = Path(output_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    value = normalise_blueprint(blueprint or {"domain": domain}, domain=domain)
    chosen_domain = value["domain"]
    pack = get_domain_pack(chosen_domain)
    shape = value["shape"]
    categories = _pick_categories(pack, shape)
    systems = _pick_systems(pack, shape)
    fields = _pick_fields(pack, shape)
    manifest_id = _manifest_id(value, chosen_domain, seed)

    _write_text(root, "README.md", f"# {pack.product_name} — synthetic demo source pack\n\nThis directory is fictional, deterministic and source-free. Generator version: {DEFAULT_GENERATOR_VERSION}; seed: {seed}; manifest: {manifest_id}.\n\nIt is safe to publish as demo input after validation. No production repository, BPMN, Swagger or order content is copied here.")
    project_config = _config(pack, systems, categories, shape["operations_per_spec"])
    _write_json(root, "config/project.json", project_config)
    _write_json(root, "pom-configs/endpoints.json", {"schema_version": "demo-endpoints/1.0", "endpoints": project_config["endpoint_catalog"]})
    config_rows = []
    for system in systems:
        for operation in project_config["endpoint_catalog"]:
            if operation["system_key"] != system.key:
                continue
            for action in operation["operations"]:
                config_rows.append({
                    "component": system.key,
                    "environment": "demo",
                    "file": f"pom-configs/{system.key}.json",
                    "line": 1,
                    "key": f"{system.key}.{action}.url",
                    "value": f"https://{system.key}.demo.invalid/v1/records",
                    "url": f"https://{system.key}.demo.invalid/v1/records",
                })
    _write_json(root, "pom-configs/_config_index/config_endpoints.json", config_rows)
    _write_text(root, "pom-configs/application.yml", "\n".join(["demo:", f"  product: {pack.product_name}", "  credentials:", "    source: environment", "  network:", "    external_calls_enabled: false"]))

    package_base = f"demo.{_slug(pack.key)}.orchestrator"
    primary_repo = _slug(pack.product_name) + "-orchestrator"
    # Keep the process definitions in a real, self-describing orchestrator
    # repository rather than an orphan directory.  This gives scanners and
    # reviewers a complete repository-shaped source boundary while keeping
    # integration services independent.
    process_repo = root / "pom-repos" / primary_repo
    process_package = f"{package_base}.process"
    _write_text(process_repo, "pom.xml", _pom_xml(f"{package_base}.platform", primary_repo))
    _write_text(process_repo, "README.md", f"# {pack.product_name} Orchestrator\n\nFictional process repository containing BPMN definitions for the {pack.product_name} demo. It has no production source, credentials or proprietary data.")
    _write_text(process_repo, f"src/main/java/{'/'.join(process_package.split('.'))}/DemoApplication.java", _java_application(process_package))
    _write_text(process_repo, "src/main/resources/application.yml", "spring:\n  application:\n    name: demo-orchestrator\nserver:\n  port: 0\n")
    for repo_index, system in enumerate(systems[: shape["repository_count"]]):
        repo_slug = _slug(system.name) + "-service"
        package = f"{package_base}.{_slug(system.key).replace('-', '')}"
        repo_root = root / "pom-repos" / repo_slug
        _write_text(repo_root, "pom.xml", _pom_xml(f"{package_base}.platform", repo_slug))
        _write_text(repo_root, "README.md", f"# {system.name}\n\nFictional {system.role} service generated for offline BPMN Lineage demonstrations. It contains no production credentials or proprietary implementation.")
        java_root = f"src/main/java/{'/'.join(package.split('.'))}"
        _write_text(repo_root, f"{java_root}/DemoApplication.java", _java_application(package))
        _write_text(repo_root, f"{java_root}/model/OrderRequest.java", _java_record(package, "OrderRequest", fields))
        _write_text(repo_root, f"{java_root}/model/OrderResponse.java", _java_record(package, "OrderResponse", fields))
        _write_text(repo_root, f"{java_root}/mapping/OrderMapper.java", _java_mapper(package, fields))
        _write_text(repo_root, f"{java_root}/client/{_java_name(_slug(system.name).replace('-', ' ').title().replace(' ', ''))}Client.java", _java_service(package, system, fields))
        _write_text(repo_root, f"{java_root}/service/OrderOrchestrator.java", _java_orchestrator(package, system))
        _write_text(repo_root, f"{java_root}/web/OrderController.java", _java_controller(package))
        _write_text(repo_root, "src/main/resources/application.yml", "spring:\n  application:\n    name: demo-service\nserver:\n  port: 0\n")
        _write_text(repo_root, f"src/test/java/{'/'.join(package.split('.'))}/DemoApplicationTest.java", f"package {package};\n\nimport org.junit.jupiter.api.Test;\n\nclass DemoApplicationTest {{\n    @Test void contractIsSynthetic() {{ org.junit.jupiter.api.Assertions.assertTrue(true); }}\n}}")

    for category in categories[: shape["bpmn_file_count"]]:
        bpmn_relative = f"pom-repos/{primary_repo}/src/main/resources/processes/{_slug(category.key)}.bpmn"
        svg_relative = f"pom-repos/{primary_repo}/src/main/resources/processes/{_slug(category.key)}.svg"
        _write_text(root, bpmn_relative, _generate_bpmn(category, systems, fields, seed, shape["steps_per_category"], shape["operations_per_spec"]))
        _write_text(root, svg_relative, _generate_svg(category, shape["steps_per_category"]))

    for system in systems[: shape["swagger_spec_count"]]:
        spec = _openapi_spec(pack, system, fields, shape["operations_per_spec"], seed)
        _write_json(root, f"Swaggers/{system.key}.openapi.json", spec)

    for index in range(shape["order_example_count"]):
        category = categories[index % len(categories)]
        order_id = f"DEMO-{_slug(pack.key).upper()}-{index + 1:04d}"
        order = {"humanReadableId": order_id, "id": _stable_id(seed, "order", order_id), "@type": "SyntheticOrder", "category": category.name, "createdAt": "2026-01-01T00:00:00Z", "attributes": {field.name: _value_for_field(field, seed + index, field_index) for field_index, field in enumerate(fields)}}
        _write_json(root, f"orders/{order_id}.json", order)

    for index, system in enumerate(systems):
        for action in ("submit", "validate", "retrieve")[: shape["operations_per_spec"]]:
            payload = {field.name: _value_for_field(field, seed + index, field_index) for field_index, field in enumerate(fields)}
            _write_json(root, f"payloads/{system.key}.{action}.request.json", payload)
            _write_json(root, f"payloads/{system.key}.{action}.response.json", {"status": "accepted", "data": payload})

    read_model = _build_read_model(pack, categories, systems, fields, shape["operations_per_spec"], seed, manifest_id, shape)
    _write_json(root, "expected_read_model/read_model.json", read_model)
    _write_json(root, "expected_read_model/common_export_package.json", {"schema_version": "bpmn-lineage-export-package/2.4-demo", "manifest_id": manifest_id, "scope": read_model["scope"], "data": read_model, "synthetic_only": True})

    files = _file_inventory(root)
    content_hash = _sha256(_canonical(files))
    manifest = {"schema_version": "demo-source-manifest/1.0", "generator_version": DEFAULT_GENERATOR_VERSION, "generator": "bpmn-lineage-demo-generator", "manifest_id": manifest_id, "snapshot_id": manifest_id, "seed": seed, "domain": chosen_domain, "source_free": True, "raw_source_included": False, "content_hash": content_hash, "files": files, "shape": shape}
    _write_json(root, "manifest.json", manifest)
    return manifest
