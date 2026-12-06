"""Formateo de consola y serialización JSON para los reportes de `status` y `doctor`."""

from __future__ import annotations

import json

from .cli_style import CliStyler
from .doctor_models import ProjectAudit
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

    if audit.missing_items:
        lines.append(f"\n{style.warn('Elementos faltantes:')}")
        for item in audit.missing_items:
            lines.append(f"  - {item}")

    if audit.config_errors:
        lines.append(f"\n{style.error('Errores de configuración:')}")
        for err in audit.config_errors:
            lines.append(f"  - {err}")

    if audit.warnings:
        lines.append(f"\n{style.warn('Advertencias:')}")
        for warning in audit.warnings:
            lines.append(f"  - {warning}")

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
