"""Modelos inmutables de auditoría para proyectos Spec-Driven Development."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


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
    config_errors: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()

    @property
    def is_healthy(self) -> bool:
        """Indica si el proyecto cumple la estructura mínima SDD sin errores ni faltantes."""
        return (
            not self.missing_items
            and not self.config_errors
            and bool(self.specs)
            and all(spec.is_complete_structure for spec in self.specs)
        )
