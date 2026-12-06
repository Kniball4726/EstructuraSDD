"""Registro y orquestador declarativo de scaffolding por lenguaje/stack."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType

from .compiled_stacks import (
    build_dotnet_stack,
    build_go_stack,
    build_java_stack,
    build_rust_stack,
)
from .context import StackArtifacts, StackContext
from .scripting_stacks import (
    build_generic_stack,
    build_node_stack,
    build_php_stack,
    build_python_stack,
)

StackBuilderFn = Callable[[StackContext], tuple[list[Path], list[tuple[Path, str]]]]

STACK_BUILDERS: Mapping[str, StackBuilderFn] = MappingProxyType(
    {
        "generic": build_generic_stack,
        "python": build_python_stack,
        "node": build_node_stack,
        "go": build_go_stack,
        "rust": build_rust_stack,
        "java": build_java_stack,
        "dotnet": build_dotnet_stack,
        "php": build_php_stack,
    }
)

__all__ = ["STACK_BUILDERS", "StackArtifacts", "StackContext", "build_stack_artifacts"]


def build_stack_artifacts(
    preset_name: str,
    project_name: str,
    src_dir: str,
    templates_dir: Path | None = None,
) -> StackArtifacts:
    """Construye carpetas y archivos base del stack/lenguaje seleccionado."""
    builder = STACK_BUILDERS[preset_name]
    ctx = StackContext(
        project_name=project_name,
        src_dir=src_dir,
        templates_dir=templates_dir,
    )
    directories, files = builder(ctx)
    return StackArtifacts(
        directories=tuple(dict.fromkeys(directories)),
        files=tuple(files),
    )
