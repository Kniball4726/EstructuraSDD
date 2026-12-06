"""Carga y sustitución segura de plantillas externas (paquete, PyInstaller o custom)."""

from __future__ import annotations

import sys
from collections.abc import Mapping
from importlib import resources
from pathlib import Path
from string import Template


def load_template_text(relative_path: str, templates_dir: Path | None = None) -> str:
    """Lee el texto crudo de una plantilla desde `templates_dir`, PyInstaller o el paquete."""
    if templates_dir is not None:
        override = templates_dir / Path(relative_path)
        if override.is_file():
            return override.read_text(encoding="utf-8")

    meipass = getattr(sys, "_MEIPASS", None)
    if meipass is not None:
        frozen_path = (
            Path(meipass) / "sdd_scaffolder" / "template_files" / Path(relative_path)
        )
        if frozen_path.is_file():
            return frozen_path.read_text(encoding="utf-8")

    traversable = resources.files("sdd_scaffolder").joinpath("template_files")
    for part in Path(relative_path).parts:
        traversable = traversable.joinpath(part)
    return traversable.read_text(encoding="utf-8")


def render_template(
    relative_path: str,
    context: Mapping[str, str],
    templates_dir: Path | None = None,
) -> str:
    """Renderiza una plantilla usando sustitución segura (`string.Template`)."""
    raw_text = load_template_text(relative_path, templates_dir=templates_dir)
    return Template(raw_text).substitute(context)


def render_ide_template(
    template_name: str,
    context: Mapping[str, str],
    templates_dir: Path | None = None,
) -> str:
    """Renderiza una plantilla específica de IDE desde `template_files/ide/`."""
    return render_template(f"ide/{template_name}", context, templates_dir=templates_dir)


def render_stack_template(
    template_name: str,
    context: Mapping[str, str],
    templates_dir: Path | None = None,
) -> str:
    """Renderiza una plantilla de scaffolding de lenguaje desde `template_files/stacks/`."""
    return render_template(f"stacks/{template_name}", context, templates_dir=templates_dir)
