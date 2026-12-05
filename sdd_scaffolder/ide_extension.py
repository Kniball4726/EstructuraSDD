"""Servicio para agregar scaffolding de nuevos IDEs a un proyecto SDD existente."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .ide_builders import build_ide_artifacts
from .ide_profiles import includes_docs_constitution
from .presets import DEFAULT_PRESET_NAME
from .project_discovery import (
    detect_src_dir,
    find_constitution_path,
    resolve_existing_sdd_project,
)
from .templates import render_constitution_md
from .validators import (
    validate_directory_name,
    validate_ides,
    validate_mcps,
    validate_preset_name,
    validate_templates_dir,
)


@dataclass(frozen=True)
class IdeAdditionResult:
    """Resultado de agregar uno o más IDEs a un proyecto SDD existente."""

    project_root: Path
    added_ides: tuple[str, ...]
    created_files: tuple[Path, ...]
    skipped_files: tuple[Path, ...]


def _materialize_ide_files(
    resolved_root: Path,
    directories: list[Path],
    files: list[tuple[Path, str]],
    *,
    overwrite: bool,
    dry_run: bool = False,
) -> tuple[tuple[Path, ...], tuple[Path, ...]]:
    """Escribe (o simula con `dry_run`) directorios y archivos de IDEs preservando existentes."""
    unique_dirs = tuple(dict.fromkeys(directories))
    if not dry_run:
        for rel_dir in unique_dirs:
            (resolved_root / rel_dir).mkdir(parents=True, exist_ok=True)

    created_files: list[Path] = []
    skipped_files: list[Path] = []
    for rel_file, content in files:
        target_file = resolved_root / rel_file
        if target_file.exists() and not overwrite:
            skipped_files.append(target_file)
            continue
        if not dry_run:
            target_file.parent.mkdir(parents=True, exist_ok=True)
            target_file.write_text(content, encoding="utf-8")
        created_files.append(target_file)

    if not dry_run:
        for rel_dir in unique_dirs:
            target_dir = resolved_root / rel_dir
            if target_dir.is_dir() and not any(target_dir.iterdir()):
                gitkeep = target_dir / ".gitkeep"
                gitkeep.write_text("", encoding="utf-8")
                created_files.append(gitkeep)

    return tuple(created_files), tuple(skipped_files)


def add_ides_to_project(
    project_root: Path,
    ides: tuple[str, ...] | str,
    mcps: tuple[str, ...] | str = (),
    src_dir: str | None = None,
    preset: str = DEFAULT_PRESET_NAME,
    templates_dir: Path | None = None,
    overwrite: bool = False,
    dry_run: bool = False,
    created_on: date | None = None,
) -> IdeAdditionResult:
    """Agrega archivos y carpetas de nuevos IDEs a un proyecto SDD sin romper lo existente."""
    resolved_root = resolve_existing_sdd_project(project_root)
    validated_ides = validate_ides(ides)
    validated_mcps = validate_mcps(mcps)
    validated_preset = validate_preset_name(preset)
    validated_templates = validate_templates_dir(templates_dir)
    effective_src_dir = (
        validate_directory_name(src_dir, field_label="carpeta de código")
        if src_dir is not None
        else detect_src_dir(resolved_root)
    )
    effective_date = created_on or date.today()

    existing_constitution = find_constitution_path(resolved_root)
    constitution_override = (
        existing_constitution.as_posix() if existing_constitution is not None else None
    )

    artifacts = build_ide_artifacts(
        ides=validated_ides,
        project_name=resolved_root.name,
        src_dir=effective_src_dir,
        preset_name=validated_preset,
        created_on=effective_date,
        mcps=validated_mcps,
        templates_dir=validated_templates,
        constitution_path_override=constitution_override,
    )

    files_to_write = list(artifacts.files)
    directories_to_create = list(artifacts.directories)

    if existing_constitution is None and includes_docs_constitution(validated_ides):
        directories_to_create.append(Path("docs"))
        files_to_write.append(
            (
                Path("docs") / "constitution.md",
                render_constitution_md(
                    resolved_root.name,
                    effective_src_dir,
                    preset_name=validated_preset,
                    templates_dir=validated_templates,
                ),
            )
        )

    created_files, skipped_files = _materialize_ide_files(
        resolved_root=resolved_root,
        directories=directories_to_create,
        files=files_to_write,
        overwrite=overwrite,
        dry_run=dry_run,
    )

    return IdeAdditionResult(
        project_root=resolved_root,
        added_ides=validated_ides,
        created_files=created_files,
        skipped_files=skipped_files,
    )
