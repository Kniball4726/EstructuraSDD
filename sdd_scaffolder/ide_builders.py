"""Orquestador declarativo que compone y deduplica artefactos de múltiples IDEs."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from .builders import IDE_BUILDERS, BuilderContext, IdeArtifacts
from .ide_profiles import IDE_PROFILES, primary_constitution_path

__all__ = ["IdeArtifacts", "build_ide_artifacts"]


def build_ide_artifacts(
    ides: tuple[str, ...],
    project_name: str,
    src_dir: str,
    preset_name: str,
    created_on: date,
    mcps: tuple[str, ...] = (),
    app_type_name: str = "general",
    templates_dir: Path | None = None,
    constitution_path_override: str | None = None,
) -> IdeArtifacts:
    """Construye y deduplica carpetas y archivos para los IDEs seleccionados."""
    ctx = BuilderContext(
        project_name=project_name,
        src_dir=src_dir,
        preset_name=preset_name,
        constitution_path=constitution_path_override or primary_constitution_path(ides),
        created_on=created_on,
        mcps=mcps,
        templates_dir=templates_dir,
        app_type_name=app_type_name,
    )

    dirs: list[Path] = []
    seen_dirs: set[Path] = set()
    files_by_path: dict[Path, str] = {}
    summary_lines: list[str] = []

    for ide_key in ides:
        builder = IDE_BUILDERS[ide_key]
        ide_dirs, ide_files = builder(ctx)
        for directory in ide_dirs:
            if directory not in seen_dirs:
                seen_dirs.add(directory)
                dirs.append(directory)
        for file_path, content in ide_files:
            if file_path not in files_by_path:
                files_by_path[file_path] = content
        summary_lines.append(IDE_PROFILES[ide_key].summary_bullet)

    return IdeArtifacts(
        directories=tuple(dirs),
        files=tuple(files_by_path.items()),
        summary_lines=tuple(summary_lines),
    )
