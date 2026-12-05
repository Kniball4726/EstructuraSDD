"""Renderizadores de plantillas de iteraciones SDD (`spec.md`, `plan.md`, `tasks.md`)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from .presets import DEFAULT_PRESET_NAME, get_preset
from .template_loader import render_template


def _format_title_suffix(feature_title: str | None) -> str:
    """Formatea el título opcional de una iteración para los encabezados Markdown."""
    if not feature_title or not feature_title.strip():
        return ""
    return f": {feature_title.strip()}"


def render_spec_md(
    project_name: str,
    spec_id: str,
    created_on: date,
    feature_title: str | None = None,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para specs/<NNN>/spec.md."""
    return render_template(
        "spec.md.tmpl",
        {
            "project_name": project_name,
            "spec_id": spec_id,
            "title_suffix": _format_title_suffix(feature_title),
            "created_on": created_on.isoformat(),
        },
        templates_dir=templates_dir,
    )


def render_plan_md(
    project_name: str,
    spec_id: str,
    src_dir: str,
    preset_name: str = DEFAULT_PRESET_NAME,
    feature_title: str | None = None,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para specs/<NNN>/plan.md."""
    preset = get_preset(preset_name)
    return render_template(
        "plan.md.tmpl",
        {
            "project_name": project_name,
            "spec_id": spec_id,
            "src_dir": src_dir,
            "title_suffix": _format_title_suffix(feature_title),
            "test_strategy": preset.test_strategy,
        },
        templates_dir=templates_dir,
    )


def render_tasks_md(
    project_name: str,
    spec_id: str,
    feature_title: str | None = None,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para specs/<NNN>/tasks.md."""
    return render_template(
        "tasks.md.tmpl",
        {
            "project_name": project_name,
            "spec_id": spec_id,
            "title_suffix": _format_title_suffix(feature_title),
        },
        templates_dir=templates_dir,
    )
