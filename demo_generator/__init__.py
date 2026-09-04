"""Offline, deterministic synthetic source-pack generator for BPMN Lineage.

The package deliberately has no dependency on the production repositories or
on an AI service.  It can generate a structurally rich, fictional input pack
from a sanitised shape blueprint after the original sources have been removed.
"""

from .blueprint import BLUEPRINT_VERSION, DEFAULT_GENERATOR_VERSION, default_blueprint
from .generate import generate_dataset
from .validate import validate_dataset

__all__ = [
    "BLUEPRINT_VERSION",
    "DEFAULT_GENERATOR_VERSION",
    "default_blueprint",
    "generate_dataset",
    "validate_dataset",
]
