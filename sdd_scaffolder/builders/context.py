"""Tipos y contexto compartido por los constructores de scaffolding por IDE."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class IdeArtifacts:
    """Carpetas, archivos y descripciones generadas por la combinación de IDEs."""

    directories: tuple[Path, ...]
    files: tuple[tuple[Path, str], ...]
    summary_lines: tuple[str, ...]


@dataclass(frozen=True)
class BuilderContext:
    """Contexto inmutable entregado a cada constructor específico de IDE."""

    project_name: str
    src_dir: str
    preset_name: str
    constitution_path: str
    created_on: date
    mcps: tuple[str, ...]
    templates_dir: Path | None
    app_type_name: str = "general"


def base_template_vars(ctx: BuilderContext) -> dict[str, str]:
    """Variables base comunes para plantillas de reglas, skills e instrucciones."""
    return {
        "project_name": ctx.project_name,
        "src_dir": ctx.src_dir,
        "constitution_path": ctx.constitution_path,
    }
