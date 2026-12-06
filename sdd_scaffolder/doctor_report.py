"""Formateo de consola y serialización JSON para los reportes de `status` y `doctor`."""

from __future__ import annotations

import json
from collections.abc import Sequence

from .cli_style import CliStyler
from .doctor_models import ProjectAudit, SpecAudit
from .ide_profiles import IDE_PROFILES


def audit_to_dict(audit: ProjectAudit) -> dict[str, object]:
    """Serializa `ProjectAudit` a un diccionario JSON-safe para CI y scripts."""
    return {
        "project_name": audit.project_root.name,
        "project_root": str(audit.project_root),
        "is_healthy": audit.is_healthy,
        "constitution_path": (
            audit.constitution_path.as_posix() if audit.constitution_path is not None else None
        ),
        "detected_ides": list(audit.detected_ides),
        "missing_items": list(audit.missing_items),
        "config_errors": list(audit.config_errors),
        "warnings": list(audit.warnings),
        "specs": [
            {
                "spec_id": spec.spec_id,
                "is_complete_structure": spec.is_complete_structure,
                "has_spec": spec.has_spec,
                "has_plan": spec.has_plan,
                "has_tasks": spec.has_tasks,
                "done_tasks": spec.done_tasks,
                "pending_tasks": spec.pending_tasks,
                "total_tasks": spec.total_tasks,
            }
            for spec in audit.specs
        ],
    }


def format_audit_json(audit: ProjectAudit) -> str:
    """Formatea `ProjectAudit` como JSON legible para consumo programático."""
    return json.dumps(audit_to_dict(audit), indent=2, ensure_ascii=False)


def _append_bullet_section(lines: list[str], heading: str, items: Sequence[str]) -> None:
    if not items:
        return
    lines.append(f"\n{heading}")
    for item in items:
        lines.append(f"  - {item}")


def _format_spec_audit_line(spec: SpecAudit) -> str:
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
        "completa" if not missing_parts else f"faltan: {', '.join(missing_parts)}"
    )
    return (
        f"  - {spec.spec_id}: estructura {structure_note} | "
        f"tareas: {spec.done_tasks}/{spec.total_tasks} completadas"
    )


def format_audit_report(audit: ProjectAudit, styler: CliStyler | None = None) -> str:
    """Formatea un reporte claro y legible para consola a partir de `ProjectAudit`."""
    style = styler or CliStyler(enabled=False)
    status_label = (
        style.success("OK (saludable)")
        if audit.is_healthy
        else style.warn("ATENCIÓN (elementos pendientes o faltantes)")
    )
    ide_names = (
        ", ".join(IDE_PROFILES[key].display_name for key in audit.detected_ides)
        if audit.detected_ides
        else "Ninguno detectado"
    )
    constitution_text = (
        audit.constitution_path.as_posix()
        if audit.constitution_path is not None
        else style.warn("No encontrada")
    )

    lines = [
        f"{style.bold('Proyecto SDD:')} {audit.project_root.name}",
        f"Ruta: {audit.project_root}",
        f"Estado general: {status_label}",
        f"Constitución: {constitution_text}",
        f"IDEs detectados: {ide_names}",
    ]
    _append_bullet_section(lines, style.warn("Elementos faltantes:"), audit.missing_items)
    _append_bullet_section(lines, style.error("Errores de configuración:"), audit.config_errors)
    _append_bullet_section(lines, style.warn("Advertencias:"), audit.warnings)

    lines.append(f"\nEspecificaciones ({len(audit.specs)}):")
    if not audit.specs:
        lines.append("  - No se encontraron carpetas dentro de specs/.")
    else:
        lines.extend(_format_spec_audit_line(spec) for spec in audit.specs)

    return "\n".join(lines)
