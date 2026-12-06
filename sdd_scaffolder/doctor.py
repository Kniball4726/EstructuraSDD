"""Auditoría estructural y de avance de tareas de proyectos Spec-Driven Development."""

from __future__ import annotations

import re
from pathlib import Path

from .doctor_checks import collect_audit_warnings, validate_project_config_files
from .doctor_models import ProjectAudit, SpecAudit
from .doctor_report import audit_to_dict, format_audit_json, format_audit_report
from .project_discovery import InvalidProjectError, detect_ides, find_constitution_path

_TASK_DONE_RE = re.compile(r"^\s*-\s*\[[xX]\]", re.MULTILINE)
_TASK_PENDING_RE = re.compile(r"^\s*-\s*\[\s\]", re.MULTILINE)

__all__ = [
    "ProjectAudit",
    "SpecAudit",
    "audit_sdd_project",
    "audit_to_dict",
    "detect_ides",
    "find_constitution_path",
    "format_audit_json",
    "format_audit_report",
]


def _audit_spec_dir(spec_dir: Path) -> SpecAudit:
    """Inspecciona los archivos y checkboxes de una carpeta de spec."""
    spec_file = spec_dir / "spec.md"
    plan_file = spec_dir / "plan.md"
    tasks_file = spec_dir / "tasks.md"

    done_tasks = 0
    pending_tasks = 0
    if tasks_file.is_file():
        content = tasks_file.read_text(encoding="utf-8")
        done_tasks = len(_TASK_DONE_RE.findall(content))
        pending_tasks = len(_TASK_PENDING_RE.findall(content))

    return SpecAudit(
        spec_id=spec_dir.name,
        has_spec=spec_file.is_file(),
        has_plan=plan_file.is_file(),
        has_tasks=tasks_file.is_file(),
        done_tasks=done_tasks,
        pending_tasks=pending_tasks,
    )


def audit_sdd_project(project_root: Path) -> ProjectAudit:
    """Audita un proyecto SDD existente y devuelve métricas y faltantes."""
    resolved = project_root.resolve()
    if not resolved.is_dir():
        raise InvalidProjectError(
            f"La ruta del proyecto '{project_root}' no existe o no es una carpeta."
        )

    missing: list[str] = []
    if not (resolved / "AGENTS.md").is_file():
        missing.append("AGENTS.md")
    if not (resolved / "MEMORY.md").is_file():
        missing.append("MEMORY.md")

    constitution = find_constitution_path(resolved)
    if constitution is None:
        missing.append("docs/constitution.md (o .specify/memory/constitution.md)")

    if not (resolved / "tests").is_dir():
        missing.append("tests/")

    specs_dir = resolved / "specs"
    specs: list[SpecAudit] = []
    if not specs_dir.is_dir():
        missing.append("specs/")
    else:
        for entry in sorted(specs_dir.iterdir(), key=lambda p: p.name.lower()):
            if entry.is_dir():
                specs.append(_audit_spec_dir(entry))

    specs_tuple = tuple(specs)
    config_errors = validate_project_config_files(resolved)
    warnings = collect_audit_warnings(resolved, constitution, specs_tuple)

    return ProjectAudit(
        project_root=resolved,
        constitution_path=constitution,
        detected_ides=detect_ides(resolved),
        missing_items=tuple(missing),
        specs=specs_tuple,
        config_errors=config_errors,
        warnings=warnings,
    )
