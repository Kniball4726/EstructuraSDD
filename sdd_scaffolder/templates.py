"""Carga y renderizado de plantillas externas para Spec-Driven Development (SDD)."""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping
from datetime import date
from importlib import resources
from pathlib import Path
from string import Template

from .presets import DEFAULT_PRESET_NAME, get_preset

OPENCODE_COMMAND_NAMES: tuple[str, ...] = (
    "spec.md",
    "plan.md",
    "tasks.md",
    "implement.md",
)


def _load_template_text(relative_path: str, templates_dir: Path | None = None) -> str:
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


def _render(
    relative_path: str,
    context: Mapping[str, str],
    templates_dir: Path | None = None,
) -> str:
    """Renderiza una plantilla usando sustitución segura (`string.Template`)."""
    raw_text = _load_template_text(relative_path, templates_dir=templates_dir)
    return Template(raw_text).substitute(context)


def render_ide_template(
    template_name: str,
    context: Mapping[str, str],
    templates_dir: Path | None = None,
) -> str:
    """Renderiza una plantilla específica de IDE desde `template_files/ide/`."""
    return _render(f"ide/{template_name}", context, templates_dir=templates_dir)


def _format_agent_dirs_list(agent_dirs: tuple[str, ...]) -> str:
    """Formatea las carpetas de agentes como lista legible en Markdown."""
    if not agent_dirs:
        return "carpetas de agentes"
    formatted = [f"`{directory}/`" for directory in agent_dirs]
    if len(formatted) == 1:
        return formatted[0]
    return ", ".join(formatted[:-1]) + f" y {formatted[-1]}"


def _format_agent_dirs_description(agent_dirs: tuple[str, ...]) -> str:
    """Construye las líneas descriptivas de carpetas de agentes para AGENTS.md."""
    agents_summary = _format_agent_dirs_list(agent_dirs)
    present = {directory.lower() for directory in agent_dirs}
    notes: list[str] = []
    if ".agents" in present:
        notes.append("`.agents/skills/` para skills")
    if ".opencode" in present:
        notes.append("`.opencode/commands/` para comandos")
    if not notes:
        return f"- {agents_summary}: configuración, reglas y skills de agentes."
    lines = [f"- {agents_summary}: configuración de agentes ({' y '.join(notes)})."]
    if ".opencode" in present:
        lines.append("- `opencode.json`: configuración de servidores MCP del proyecto.")
    return "\n".join(lines)


def _format_title_suffix(feature_title: str | None) -> str:
    """Formatea el título opcional de una iteración para los encabezados Markdown."""
    if not feature_title or not feature_title.strip():
        return ""
    return f": {feature_title.strip()}"


def render_agents_md(
    project_name: str,
    src_dir: str,
    agent_dirs: tuple[str, ...] = (".opencode", ".agents"),
    constitution_path: str = "docs/constitution.md",
    agents_section: str | None = None,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para AGENTS.md."""
    agents_line = (
        agents_section
        if agents_section is not None
        else _format_agent_dirs_description(agent_dirs)
    )
    return _render(
        "AGENTS.md.tmpl",
        {
            "project_name": project_name,
            "src_dir": src_dir,
            "constitution_path": constitution_path,
            "agents_line": agents_line,
        },
        templates_dir=templates_dir,
    )


def render_memory_md(
    project_name: str,
    created_on: date,
    preset_name: str = DEFAULT_PRESET_NAME,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para MEMORY.md."""
    preset = get_preset(preset_name)
    return _render(
        "MEMORY.md.tmpl",
        {
            "project_name": project_name,
            "preset_name": preset.name,
            "created_on": created_on.isoformat(),
        },
        templates_dir=templates_dir,
    )


def render_constitution_md(
    project_name: str,
    src_dir: str,
    preset_name: str = DEFAULT_PRESET_NAME,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para constitution.md según el perfil."""
    preset = get_preset(preset_name)
    return _render(
        "constitution.md.tmpl",
        {
            "project_name": project_name,
            "src_dir": src_dir,
            "runtime_stack": preset.runtime_stack,
            "code_conventions": preset.code_conventions,
            "test_strategy": preset.test_strategy,
        },
        templates_dir=templates_dir,
    )


def render_spec_md(
    project_name: str,
    spec_id: str,
    created_on: date,
    feature_title: str | None = None,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para specs/<NNN>/spec.md."""
    return _render(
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
    return _render(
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
    return _render(
        "tasks.md.tmpl",
        {
            "project_name": project_name,
            "spec_id": spec_id,
            "title_suffix": _format_title_suffix(feature_title),
        },
        templates_dir=templates_dir,
    )


def render_gitignore(
    preset_name: str = DEFAULT_PRESET_NAME,
    templates_dir: Path | None = None,
) -> str:
    """Genera el archivo `.gitignore` correspondiente al perfil elegido."""
    preset = get_preset(preset_name)
    return _load_template_text(preset.gitignore_template, templates_dir=templates_dir)


def render_opencode_commands(
    src_dir: str,
    templates_dir: Path | None = None,
) -> tuple[tuple[str, str], ...]:
    """Genera los comandos SDD listos para `.opencode/commands/`."""
    rendered: list[tuple[str, str]] = []
    for filename in OPENCODE_COMMAND_NAMES:
        content = _render(
            f"opencode_commands/{filename}.tmpl",
            {"src_dir": src_dir},
            templates_dir=templates_dir,
        )
        rendered.append((filename, content))
    return tuple(rendered)


def render_opencode_json() -> str:
    """Genera el archivo base opencode.json con un servidor MCP de referencia."""
    payload = {
        "$schema": "https://opencode.ai/config.json",
        "mcp": {
            "filesystem-ejemplo": {
                "type": "local",
                "command": [
                    "npx",
                    "-y",
                    "@modelcontextprotocol/server-filesystem",
                    ".",
                ],
                "environment": {},
                "enabled": False,
            }
        },
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def render_mcp_servers_json() -> str:
    """Genera configuración MCP estándar (`mcpServers`) para Claude Code y Cursor."""
    payload = {
        "mcpServers": {
            "filesystem-ejemplo": {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
                "disabled": True,
            }
        }
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def render_vscode_mcp_json() -> str:
    """Genera configuración MCP nativa de VS Code (`.vscode/mcp.json`)."""
    payload = {
        "servers": {
            "filesystem-ejemplo": {
                "type": "stdio",
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
            }
        }
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
