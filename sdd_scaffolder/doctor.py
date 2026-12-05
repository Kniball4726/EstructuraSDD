"""Auditoría y estado de proyectos Spec-Driven Development (`status` / `doctor`)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .ide_profiles import IDE_PROFILES
from .specs import InvalidProjectError

_TASK_DONE_RE = re.compile(r"^\s*-\s*\[[xX]\]", re.MULTILINE)
_TASK_PENDING_RE = re.compile(r"^\s*-\s*\[\s\]", re.MULTILINE)


@dataclass(frozen=True)
class SpecAudit:
    """Estado de una iteración dentro de `specs/<NNN>/`."""

    spec_id: str
    has_spec: bool
    has_plan: bool
    has_tasks: bool
    done_tasks: int
    pending_tasks: int

    @property
    def is_complete_structure(self) -> bool:
        """Indica si cuenta con `spec.md`, `plan.md` y `tasks.md`."""
        return self.has_spec and self.has_plan and self.has_tasks

    @property
    def total_tasks(self) -> int:
        return self.done_tasks + self.pending_tasks


@dataclass(frozen=True)
class ProjectAudit:
    """Resultado completo de la auditoría de un proyecto SDD."""

    project_root: Path
    constitution_path: Path | None
    detected_ides: tuple[str, ...]
    missing_items: tuple[str, ...]
    specs: tuple[SpecAudit, ...]

    @property
    def is_healthy(self) -> bool:
        """Indica si el proyecto cumple la estructura mínima SDD sin faltantes."""
        return (
            not self.missing_items
            and bool(self.specs)
            and all(spec.is_complete_structure for spec in self.specs)
        )


def _detect_ides(project_root: Path) -> tuple[str, ...]:
    """Detecta los IDEs/agentes configurados según sus archivos o carpetas nativas."""
    checks: tuple[tuple[str, tuple[Path, ...]], ...] = (
        ("opencode", (Path("opencode.json"), Path(".opencode"))),
        ("antigravity", (Path("GEMINI.md"), Path(".agents") / "rules")),
        ("spec-kit", (Path(".specify"),)),
        ("claude-code", (Path("CLAUDE.md"), Path(".claude"))),
        ("cursor", (Path(".cursor"),)),
        ("vscode-copilot", (Path(".github") / "copilot-instructions.md", Path(".vscode") / "mcp.json")),
        ("codex", (Path(".codex"),)),
        ("grok", (Path("GROK.md"), Path(".grok"))),
    )
    detected: list[str] = []
    for key, markers in checks:
        if any((project_root / marker).exists() for marker in markers):
            detected.append(key)
    return tuple(detected)


def _find_constitution(project_root: Path) -> Path | None:
    """Localiza `constitution.md` en `docs/` o en `.specify/memory/`."""
    for rel in (Path("docs") / "constitution.md", Path(".specify") / "memory" / "constitution.md"):
        candidate = project_root / rel
        if candidate.is_file():
            return rel
    return None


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

    constitution = _find_constitution(resolved)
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

    return ProjectAudit(
        project_root=resolved,
        constitution_path=constitution,
        detected_ides=_detect_ides(resolved),
        missing_items=tuple(missing),
        specs=tuple(specs),
    )


def format_audit_report(audit: ProjectAudit) -> str:
    """Formatea un reporte claro y legible para consola a partir de `ProjectAudit`."""
    status_label = "OK (saludable)" if audit.is_healthy else "ATENCIÓN (elementos pendientes o faltantes)"
    ide_names = (
        ", ".join(IDE_PROFILES[key].display_name for key in audit.detected_ides)
        if audit.detected_ides
        else "Ninguno detectado"
    )
    constitution_text = (
        audit.constitution_path.as_posix()
        if audit.constitution_path is not None
        else "No encontrada"
    )

    lines = [
        f"Proyecto SDD: {audit.project_root.name}",
        f"Ruta: {audit.project_root}",
        f"Estado general: {status_label}",
        f"Constitución: {constitution_text}",
        f"IDEs detectados: {ide_names}",
    ]

    if audit.missing_items:
        lines.append("\nElementos faltantes:")
        for item in audit.missing_items:
            lines.append(f"  - {item}")

    lines.append(f"\nEspecificaciones ({len(audit.specs)}):")
    if not audit.specs:
        lines.append("  - No se encontraron carpetas dentro de specs/.")
    else:
        for spec in audit.specs:
            missing_parts = [
                name
                for name, present in (
                    ("spec.md", spec.has_spec),
                    ("plan.md", spec.has_plan),
                    ("tasks.md", spec.has_tasks),
                )
                if not present
            ]
            structure_note = (
                "completa"
                if not missing_parts
                else f"faltan: {', '.join(missing_parts)}"
            )
            lines.append(
                f"  - {spec.spec_id}: estructura {structure_note} | "
                f"tareas: {spec.done_tasks}/{spec.total_tasks} completadas"
            )

    return "\n".join(lines)
