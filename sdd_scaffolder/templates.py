"""Renderizadores de documentos raíz de Spec-Driven Development (SDD)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from .app_types import DEFAULT_APP_TYPE, get_app_type
from .mcp_renderers import (
    render_mcp_servers_config_json,
    render_opencode_mcp_json,
    render_vscode_mcp_config_json,
)
from .presets import DEFAULT_PRESET_NAME, get_preset
from .spec_templates import render_plan_md, render_spec_md, render_tasks_md
from .template_loader import load_template_text, render_ide_template, render_template

OPENCODE_COMMAND_NAMES: tuple[str, ...] = (
    "spec.md",
    "plan.md",
    "tasks.md",
    "implement.md",
)

__all__ = [
    "OPENCODE_COMMAND_NAMES",
    "render_agents_md",
    "render_constitution_md",
    "render_gitignore",
    "render_ide_template",
    "render_mcp_servers_json",
    "render_memory_md",
    "render_opencode_commands",
    "render_opencode_json",
    "render_plan_md",
    "render_spec_md",
    "render_tasks_md",
    "render_vscode_mcp_json",
]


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
    return render_template(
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
    return render_template(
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
    app_type_name: str = DEFAULT_APP_TYPE,
    templates_dir: Path | None = None,
) -> str:
    """Genera la plantilla base para constitution.md según el perfil y tipo de desarrollo."""
    preset = get_preset(preset_name)
    app_type = get_app_type(app_type_name)
    return render_template(
        "constitution.md.tmpl",
        {
            "project_name": project_name,
            "src_dir": src_dir,
            "app_type_label": app_type.display_name,
            "architecture_focus": app_type.architecture_focus,
            "runtime_stack": preset.runtime_stack,
            "code_conventions": preset.code_conventions,
            "test_strategy": preset.test_strategy,
        },
        templates_dir=templates_dir,
    )


def render_gitignore(
    preset_name: str = DEFAULT_PRESET_NAME,
    templates_dir: Path | None = None,
) -> str:
    """Genera el archivo `.gitignore` correspondiente al perfil elegido."""
    preset = get_preset(preset_name)
    return load_template_text(preset.gitignore_template, templates_dir=templates_dir)


def render_opencode_commands(
    src_dir: str,
    templates_dir: Path | None = None,
) -> tuple[tuple[str, str], ...]:
    """Genera los comandos SDD listos para `.opencode/commands/`."""
    rendered: list[tuple[str, str]] = []
    for filename in OPENCODE_COMMAND_NAMES:
        content = render_template(
            f"opencode_commands/{filename}.tmpl",
            {"src_dir": src_dir},
            templates_dir=templates_dir,
        )
        rendered.append((filename, content))
    return tuple(rendered)


def render_opencode_json(mcps: tuple[str, ...] = ()) -> str:
    """Genera el archivo base opencode.json con los servidores MCP configurados."""
    return render_opencode_mcp_json(mcps)


def render_mcp_servers_json(mcps: tuple[str, ...] = ()) -> str:
    """Genera configuración MCP estándar (`mcpServers`) para Claude Code y Cursor."""
    return render_mcp_servers_config_json(mcps)


def render_vscode_mcp_json(mcps: tuple[str, ...] = ()) -> str:
    """Genera configuración MCP nativa de VS Code (`.vscode/mcp.json`)."""
    return render_vscode_mcp_config_json(mcps)
