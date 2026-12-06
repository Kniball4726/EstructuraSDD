"""Renderizadores de plantillas de iteraciones SDD (`spec.md`, `plan.md`, `tasks.md`)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from .app_types import DEFAULT_APP_TYPE, get_app_type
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
    app_type_name: str = DEFAULT_APP_TYPE,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para specs/<NNN>/spec.md."""
    app_type = get_app_type(app_type_name)
    return render_template(
        "spec.md.tmpl",
        {
            "project_name": project_name,
            "spec_id": spec_id,
            "title_suffix": _format_title_suffix(feature_title),
            "app_type_label": app_type.display_name,
            "nfr_focus": app_type.nfr_focus,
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
    app_type_name: str = DEFAULT_APP_TYPE,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para specs/<NNN>/plan.md."""
    preset = get_preset(preset_name)
    app_type = get_app_type(app_type_name)
    return render_template(
        "plan.md.tmpl",
        {
            "project_name": project_name,
            "spec_id": spec_id,
            "src_dir": src_dir,
            "title_suffix": _format_title_suffix(feature_title),
            "app_type_label": app_type.display_name,
            "plan_layers": app_type.plan_layers,
            "test_strategy": preset.test_strategy,
        },
        templates_dir=templates_dir,
    )


def render_tasks_md(
    project_name: str,
    spec_id: str,
    feature_title: str | None = None,
    app_type_name: str = DEFAULT_APP_TYPE,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para specs/<NNN>/tasks.md."""
    app_type = get_app_type(app_type_name)
    return render_template(
        "tasks.md.tmpl",
        {
            "project_name": project_name,
            "spec_id": spec_id,
            "title_suffix": _format_title_suffix(feature_title),
            "verification_focus": app_type.verification_focus,
        },
        templates_dir=templates_dir,
    )
