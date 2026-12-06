"""Contexto inmutable y normalizadores de identificadores por lenguaje."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_NON_ALNUM_RE = re.compile(r"[^a-zA-Z0-9]+")


@dataclass(frozen=True)
class StackArtifacts:
    """Carpetas y archivos de código base generados para un perfil de lenguaje."""

    directories: tuple[Path, ...]
    files: tuple[tuple[Path, str], ...]


@dataclass(frozen=True)
class StackContext:
    """Contexto inmutable pasado a cada constructor de stack."""

    project_name: str
    src_dir: str
    templates_dir: Path | None


def _tokens(project_name: str) -> list[str]:
    """Divide el nombre del proyecto en tokens alfanuméricos válidos."""
    parts = [part for part in _NON_ALNUM_RE.split(project_name) if part]
    return parts or ["app"]


def to_slug(project_name: str) -> str:
    """Convierte el nombre del proyecto en slug kebab-case válido (p. ej. `mi-api`)."""
    slug = "-".join(part.lower() for part in _tokens(project_name))
    return slug if slug[0].isalpha() else f"app-{slug}"


def to_snake_case(project_name: str) -> str:
    """Convierte el nombre del proyecto en identificador `snake_case` válido (Python/Rust)."""
    ident = "_".join(part.lower() for part in _tokens(project_name))
    return ident if ident[0].isalpha() else f"app_{ident}"


def to_pascal_case(project_name: str) -> str:
    """Convierte el nombre del proyecto en `PascalCase` válido (C#/PHP)."""
    ident = "".join(part[:1].upper() + part[1:].lower() for part in _tokens(project_name))
    return ident if ident[0].isalpha() else f"App{ident}"


def to_java_package(project_name: str) -> str:
    """Convierte el nombre del proyecto en segmento de paquete Java en minúsculas."""
    ident = "".join(part.lower() for part in _tokens(project_name))
    return ident if ident[0].isalpha() else f"app{ident}"


def stack_template_vars(ctx: StackContext) -> dict[str, str]:
    """Variables comunes compartidas por las plantillas de stacks."""
    return {
        "project_name": ctx.project_name,
        "src_dir": ctx.src_dir,
        "slug": to_slug(ctx.project_name),
        "package_name": to_snake_case(ctx.project_name),
        "pascal_name": to_pascal_case(ctx.project_name),
        "java_pkg": to_java_package(ctx.project_name),
    }
