"""Validaciones profundas para `status` y `doctor` (sintaxis JSON/TOML y advertencias)."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

from .doctor_models import SpecAudit

_JSON_CONFIG_FILES: tuple[Path, ...] = (
    Path("opencode.json"),
    Path(".mcp.json"),
    Path(".cursor") / "mcp.json",
    Path(".vscode") / "mcp.json",
)

_TOML_CONFIG_FILES: tuple[Path, ...] = (
    Path(".grok") / "config.toml",
    Path(".codex") / "config.toml",
)

_PLACEHOLDER_MARKERS: tuple[str, ...] = (
    "_Describe brevemente el problema que resuelve el proyecto._",
    "_Describe qué necesidad o funcionalidad aborda esta especificación._",
    "_Objetivo medible 1_",
)


def validate_project_config_files(project_root: Path) -> tuple[str, ...]:
    """Verifica que los archivos JSON/TOML presentes en el proyecto tengan sintaxis válida."""
    errors: list[str] = []

    for rel_path in _JSON_CONFIG_FILES:
        candidate = project_root / rel_path
        if not candidate.is_file():
            continue
        try:
            parsed = json.loads(candidate.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{rel_path.as_posix()}: JSON inválido ({exc})")
            continue
        if not isinstance(parsed, dict):
            errors.append(f"{rel_path.as_posix()}: debe contener un objeto JSON en la raíz")

    for rel_path in _TOML_CONFIG_FILES:
        candidate = project_root / rel_path
        if not candidate.is_file():
            continue
        try:
            tomllib.loads(candidate.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"{rel_path.as_posix()}: TOML inválido ({exc})")

    return tuple(errors)


def collect_audit_warnings(
    project_root: Path,
    constitution_path: Path | None,
    specs: tuple[SpecAudit, ...],
) -> tuple[str, ...]:
    """Detecta advertencias no bloqueantes (specs sin tareas o placeholders sin completar)."""
    warnings: list[str] = []

    if constitution_path is not None:
        const_file = project_root / constitution_path
        if const_file.is_file():
            content = const_file.read_text(encoding="utf-8")
            if any(marker in content for marker in _PLACEHOLDER_MARKERS):
                warnings.append(
                    f"{constitution_path.as_posix()}: contiene marcadores placeholder sin completar"
                )

    for spec in specs:
        if spec.has_tasks and spec.total_tasks == 0:
            warnings.append(f"specs/{spec.spec_id}/tasks.md: no contiene checkboxes de tareas")
        spec_file = project_root / "specs" / spec.spec_id / "spec.md"
        if spec_file.is_file():
            content = spec_file.read_text(encoding="utf-8")
            if any(marker in content for marker in _PLACEHOLDER_MARKERS):
                warnings.append(
                    f"specs/{spec.spec_id}/spec.md: contiene texto placeholder pendiente de completar"
                )

    return tuple(warnings)
