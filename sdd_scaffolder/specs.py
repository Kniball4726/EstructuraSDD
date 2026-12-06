"""Servicio para crear nuevas iteraciones secuenciales en `specs/<NNN>/`."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from .app_types import DEFAULT_APP_TYPE
from .config import SpecResult
from .presets import DEFAULT_PRESET_NAME
from .project_discovery import InvalidProjectError, detect_src_dir
from .templates import render_plan_md, render_spec_md, render_tasks_md
from .validators import (
    validate_app_type,
    validate_directory_name,
    validate_preset_name,
    validate_templates_dir,
)

_LEADING_DIGITS_PATTERN = re.compile(r"^(\d+)")

__all__ = ["InvalidProjectError", "add_spec_iteration", "detect_src_dir", "find_next_spec_id"]


def find_next_spec_id(specs_dir: Path, width: int = 3) -> str:
    """Calcula el siguiente identificador secuencial (p. ej. `002`) dentro de `specs/`."""
    max_num = 0
    detected_width = width

    if specs_dir.is_dir():
        for entry in specs_dir.iterdir():
            if not entry.is_dir():
                continue
            match = _LEADING_DIGITS_PATTERN.match(entry.name)
            if not match:
                continue
            digits = match.group(1)
            max_num = max(max_num, int(digits))
            detected_width = max(detected_width, len(digits))

    next_num = max_num + 1
    return str(next_num).zfill(detected_width)


def _resolve_specs_dir(project_root: Path) -> tuple[Path, Path]:
    """Valida que `project_root` exista y contenga una carpeta `specs/`."""
    resolved_root = project_root.resolve()
    if not resolved_root.is_dir():
        raise InvalidProjectError(
            f"La ruta del proyecto '{project_root}' no existe o no es una carpeta."
        )
    specs_dir = resolved_root / "specs"
    if not specs_dir.is_dir():
        raise InvalidProjectError(
            f"La carpeta '{resolved_root}' no contiene un directorio 'specs/'."
        )
    return resolved_root, specs_dir


def _render_spec_iteration_files(
    spec_dir: Path,
    *,
    project_name: str,
    spec_id: str,
    effective_date: date,
    effective_src_dir: str,
    preset_name: str,
    app_type_name: str,
    title: str | None,
    templates_dir: Path | None,
) -> tuple[tuple[Path, str], ...]:
    """Renderiza el trío `(spec.md, plan.md, tasks.md)` para una nueva iteración SDD."""
    return (
        (
            spec_dir / "spec.md",
            render_spec_md(
                project_name,
                spec_id,
                effective_date,
                feature_title=title,
                app_type_name=app_type_name,
                templates_dir=templates_dir,
            ),
        ),
        (
            spec_dir / "plan.md",
            render_plan_md(
                project_name,
                spec_id,
                effective_src_dir,
                preset_name=preset_name,
                feature_title=title,
                app_type_name=app_type_name,
                templates_dir=templates_dir,
            ),
        ),
        (
            spec_dir / "tasks.md",
            render_tasks_md(
                project_name,
                spec_id,
                feature_title=title,
                app_type_name=app_type_name,
                templates_dir=templates_dir,
            ),
        ),
    )


def add_spec_iteration(
    project_root: Path,
    title: str | None = None,
    src_dir: str | None = None,
    preset: str = DEFAULT_PRESET_NAME,
    app_type: str = DEFAULT_APP_TYPE,
    templates_dir: Path | None = None,
    created_on: date | None = None,
) -> SpecResult:
    """Crea la siguiente carpeta `specs/<NNN>/` con `spec.md`, `plan.md` y `tasks.md`."""
    resolved_root, specs_dir = _resolve_specs_dir(project_root)
    validated_preset = validate_preset_name(preset)
    validated_app_type = validate_app_type(app_type)
    validated_templates = validate_templates_dir(templates_dir)
    effective_src_dir = (
        validate_directory_name(src_dir, field_label="carpeta de código")
        if src_dir is not None
        else detect_src_dir(resolved_root)
    )

    spec_id = find_next_spec_id(specs_dir)
    spec_dir = specs_dir / spec_id
    spec_dir.mkdir(parents=True, exist_ok=False)

    files_to_create = _render_spec_iteration_files(
        spec_dir,
        project_name=resolved_root.name,
        spec_id=spec_id,
        effective_date=created_on or date.today(),
        effective_src_dir=effective_src_dir,
        preset_name=validated_preset,
        app_type_name=validated_app_type,
        title=title,
        templates_dir=validated_templates,
    )
    created_files: list[Path] = []
    for file_path, content in files_to_create:
        file_path.write_text(content, encoding="utf-8")
        created_files.append(file_path)

    return SpecResult(
        spec_id=spec_id,
        spec_dir=spec_dir,
        created_files=tuple(created_files),
    )
