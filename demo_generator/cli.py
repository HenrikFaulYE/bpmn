"""Command line interface for the offline synthetic dataset generator."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .blueprint import default_blueprint, load_blueprint, save_blueprint
from .bootstrap import bootstrap
from .generate import generate_dataset
from .validate import validate_dataset


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="demo-generator", description="Generate a fictional, source-free BPMN Lineage demo pack")
    sub = parser.add_subparsers(dest="command", required=True)

    boot = sub.add_parser("bootstrap", help="create a sanitised shape blueprint from a local source tree")
    boot.add_argument("--input", required=True, type=Path)
    boot.add_argument("--output", required=True, type=Path)
    boot.add_argument("--domain", default="logistics", choices=["logistics", "banking", "pharma", "starship"])

    gen = sub.add_parser("generate", help="generate a fictional source pack from a blueprint or defaults")
    gen.add_argument("--output", required=True, type=Path)
    gen.add_argument("--blueprint", type=Path)
    gen.add_argument("--domain", default=None, choices=["logistics", "banking", "pharma", "starship"], help="fictional domain; when --blueprint is used its domain is the default")
    gen.add_argument("--seed", default=20260904, type=int)
    gen.add_argument("--validate", action="store_true", help="run all privacy and structure gates after generation")

    validate = sub.add_parser("validate", help="validate an already generated dataset")
    validate.add_argument("--input", required=True, type=Path)

    all_command = sub.add_parser("all", help="generate and validate in one command")
    all_command.add_argument("--output", required=True, type=Path)
    all_command.add_argument("--blueprint", type=Path)
    all_command.add_argument("--domain", default=None, choices=["logistics", "banking", "pharma", "starship"], help="fictional domain; when --blueprint is used its domain is the default")
    all_command.add_argument("--seed", default=20260904, type=int)
    return parser


def _generation_inputs(blueprint_path: Path | None, domain: str | None) -> tuple[dict, str]:
    """Resolve domain without accidentally overriding a blueprint's domain."""

    if blueprint_path:
        blueprint = load_blueprint(blueprint_path, domain=domain)
        return blueprint, blueprint["domain"]
    selected_domain = domain or "logistics"
    return default_blueprint(selected_domain), selected_domain


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "bootstrap":
            path = bootstrap(args.input, args.output, domain=args.domain)
            print(json.dumps({"status": "PASS", "blueprint": str(path.resolve())}, ensure_ascii=False))
            return 0
        if args.command == "generate":
            blueprint, selected_domain = _generation_inputs(args.blueprint, args.domain)
            manifest = generate_dataset(args.output, domain=selected_domain, seed=args.seed, blueprint=blueprint)
            result = {"status": "PASS", "manifest": manifest}
            if args.validate:
                result["validation"] = validate_dataset(args.output)
                if result["validation"]["status"] != "PASS":
                    result["status"] = "FAIL"
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["status"] == "PASS" else 1
        if args.command == "all":
            blueprint, selected_domain = _generation_inputs(args.blueprint, args.domain)
            manifest = generate_dataset(args.output, domain=selected_domain, seed=args.seed, blueprint=blueprint)
            validation = validate_dataset(args.output)
            print(json.dumps({"status": validation["status"], "manifest_id": manifest["manifest_id"], "validation": validation}, ensure_ascii=False, indent=2))
            return 0 if validation["status"] == "PASS" else 1
        if args.command == "validate":
            report = validate_dataset(args.input)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0 if report["status"] == "PASS" else 1
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 2
