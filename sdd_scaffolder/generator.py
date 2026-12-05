"""Servicio de ejecución en disco para crear el scaffolding SDD."""

from __future__ import annotations

from pathlib import Path

from .blueprint import build_scaffold_plan
from .config import ScaffoldConfig, ScaffoldResult
from .git_ops import init_git_repository
from .validators import normalize_config


class ProjectExistsError(FileExistsError):
    """Error lanzado cuando la carpeta del proyecto ya existe y overwrite es False."""


def create_sdd_project(config: ScaffoldConfig) -> ScaffoldResult:
    """Valida la configuración y materializa el scaffolding SDD en el sistema de archivos."""
    normalized_config = normalize_config(config)
    plan = build_scaffold_plan(normalized_config)
    project_root = normalized_config.project_root

    if project_root.exists() and not normalized_config.overwrite:
        raise ProjectExistsError(
            f"La carpeta '{project_root}' ya existe. "
            "Usa --force para sobrescribir o elige otro nombre de proyecto."
        )

    project_root.mkdir(parents=True, exist_ok=True)

    created_dirs: list[Path] = []
    for rel_dir in plan.directories:
        target_dir = project_root / rel_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        created_dirs.append(target_dir)

    created_files: list[Path] = []
    for rel_file, content in plan.files:
        target_file = project_root / rel_file
        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_text(content, encoding="utf-8")
        created_files.append(target_file)

    git_initialized = False
    if normalized_config.init_git:
        init_git_repository(project_root)
        git_initialized = True

    return ScaffoldResult(
        project_root=project_root,
        created_directories=tuple(created_dirs),
        created_files=tuple(created_files),
        git_initialized=git_initialized,
    )
