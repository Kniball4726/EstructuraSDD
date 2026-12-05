"""Servicio para crear nuevas iteraciones secuenciales en `specs/<NNN>/`."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from .config import DEFAULT_SRC_DIR, SpecResult
from .presets import DEFAULT_PRESET_NAME
from .templates import render_plan_md, render_spec_md, render_tasks_md
from .validators import (
    validate_directory_name,
    validate_preset_name,
    validate_templates_dir,
)

_LEADING_DIGITS_PATTERN = re.compile(r"^(\d+)")
_NON_SOURCE_DIRS = frozenset({"docs", "specs", "tests"})


class InvalidProjectError(FileNotFoundError):
    """Error lanzado cuando la ruta destino no es un proyecto SDD válido."""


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


def _detect_src_dir(project_root: Path) -> str:
    """Detecta la carpeta de código fuente existente o usa el valor por defecto."""
    if (project_root / DEFAULT_SRC_DIR).is_dir():
        return DEFAULT_SRC_DIR

    candidates = [
        entry.name
        for entry in project_root.iterdir()
        if entry.is_dir()
        and not entry.name.startswith(".")
        and entry.name.lower() not in _NON_SOURCE_DIRS
    ]
    if len(candidates) == 1:
        return candidates[0]
    return DEFAULT_SRC_DIR


def add_spec_iteration(
    project_root: Path,
    title: str | None = None,
    src_dir: str | None = None,
    preset: str = DEFAULT_PRESET_NAME,
    templates_dir: Path | None = None,
    created_on: date | None = None,
) -> SpecResult:
    """Crea la siguiente carpeta `specs/<NNN>/` con `spec.md`, `plan.md` y `tasks.md`."""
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

    validated_preset = validate_preset_name(preset)
    validated_templates = validate_templates_dir(templates_dir)
    effective_src_dir = (
        validate_directory_name(src_dir, field_label="carpeta de código")
        if src_dir is not None
        else _detect_src_dir(resolved_root)
    )
    effective_date = created_on or date.today()
    project_name = resolved_root.name

    spec_id = find_next_spec_id(specs_dir)
    spec_dir = specs_dir / spec_id
    spec_dir.mkdir(parents=True, exist_ok=False)

    files_to_create = (
        (
            spec_dir / "spec.md",
            render_spec_md(
                project_name,
                spec_id,
                effective_date,
                feature_title=title,
                templates_dir=validated_templates,
            ),
        ),
        (
            spec_dir / "plan.md",
            render_plan_md(
                project_name,
                spec_id,
                effective_src_dir,
                preset_name=validated_preset,
                feature_title=title,
                templates_dir=validated_templates,
            ),
        ),
        (
            spec_dir / "tasks.md",
            render_tasks_md(
                project_name,
                spec_id,
                feature_title=title,
                templates_dir=validated_templates,
            ),
        ),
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
