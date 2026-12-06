"""Formateadores de presentación para consola (`list`, `--dry-run` y próximos pasos)."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from .app_types import APP_TYPE_ORDER, APP_TYPES
from .cli_style import CliStyler
from .ide_profiles import IDE_ORDER, IDE_PROFILES
from .mcp_catalog import MCP_CATALOG, MCP_ORDER, MCP_SUPPORTED_IDES
from .presets import PRESET_ORDER, PRESETS
from .user_prefs import UserPreferences

_IDE_HINTS: dict[str, str] = {
    "opencode": "OpenCode: ejecuta `/spec`, `/plan`, `/tasks` e `/implement` en tu proyecto.",
    "antigravity": "Antigravity: abre el proyecto; leerá `GEMINI.md` y `.agents/rules/sdd.md`.",
    "spec-kit": "GitHub Spec Kit: usa los prompts `/speckit.specify` y `/speckit.plan`.",
    "claude-code": "Claude Code: usa `/spec`, `/plan`, `/tasks` e `/implement` (lee `CLAUDE.md`).",
    "cursor": "Cursor: las reglas activas están en `.cursor/rules/sdd.mdc`.",
    "vscode-copilot": "VS Code Copilot: revisa `.github/copilot-instructions.md` y `.github/prompts/`.",
    "codex": "Codex: lee `AGENTS.md` y `.codex/config.toml` automáticamente.",
    "grok": "Grok: lee `GROK.md`, `.grok/config.toml` y `.grok/rules/sdd.md`.",
}


def format_catalog_list(styler: CliStyler | None = None) -> str:
    """Construye la vista tabular de IDEs, perfiles y servidores MCP disponibles."""
    style = styler or CliStyler(enabled=False)
    lines: list[str] = [style.bold("IDEs y agentes soportados (--ide):")]
    for index, key in enumerate(IDE_ORDER, start=1):
        profile = IDE_PROFILES[key]
        mcp_badge = style.info(" [MCP]") if key in MCP_SUPPORTED_IDES else ""
        default_badge = style.dim(" (por defecto)") if index == 1 else ""
        lines.append(f"  {index}. {key:<15} {profile.display_name}{mcp_badge}{default_badge}")

    lines.append("")
    lines.append(style.bold("Tipos de desarrollo (--type):"))
    for index, key in enumerate(APP_TYPE_ORDER, start=1):
        profile = APP_TYPES[key]
        default_badge = style.dim(" (por defecto)") if index == 1 else ""
        lines.append(
            f"  {index}. {key:<15} {profile.display_name} - {profile.description}{default_badge}"
        )

    lines.append("")
    lines.append(style.bold("Perfiles de stack (--preset):"))
    for index, key in enumerate(PRESET_ORDER, start=1):
        preset = PRESETS[key]
        default_badge = style.dim(" (por defecto)") if index == 1 else ""
        lines.append(f"  {index}. {key:<15} {preset.runtime_stack}{default_badge}")

    lines.append("")
    lines.append(style.bold("Servidores MCP preconfigurables (--mcp):"))
    for index, key in enumerate(MCP_ORDER, start=1):
        server = MCP_CATALOG[key]
        lines.append(f"  {index}. {key:<15} {server.display_name} - {server.description}")

    return "\n".join(lines)


def format_next_steps(
    project_root: Path,
    ides: tuple[str, ...],
    styler: CliStyler | None = None,
) -> str:
    """Genera un bloque breve de próximos pasos adaptado al proyecto y los IDEs elegidos."""
    style = styler or CliStyler(enabled=False)
    project_name = project_root.name
    lines = [
        style.bold("Próximos pasos:"),
        f"  1. cd {project_name}",
        "  2. Completa `specs/001/spec.md` (o usa los comandos SDD de tu IDE).",
        "  3. Verifica el estado del proyecto con `sdd-init status` o `sdd-init doctor`.",
    ]
    hints = [_IDE_HINTS[ide] for ide in ides if ide in _IDE_HINTS]
    if hints:
        lines.append(style.dim("  Sugerencias por IDE:"))
        for hint in hints[:3]:
            lines.append(f"    - {hint}")
    return "\n".join(lines)


def format_dry_run_preview(
    project_root: Path,
    planned_files: Sequence[Path],
    styler: CliStyler | None = None,
    *,
    skipped_files: Sequence[Path] = (),
    action_label: str = "Archivos que se crearían/actualizarían",
) -> str:
    """Formatea una vista previa legible en modo `--dry-run` sin modificar el disco."""
    style = styler or CliStyler(enabled=False)
    lines = [
        style.warn(f"[DRY-RUN] Ningún archivo fue modificado en: {project_root}"),
        f"{style.bold(action_label)} ({len(planned_files)}):",
    ]
    for file_path in planned_files:
        try:
            display = file_path.relative_to(project_root).as_posix()
        except ValueError:
            display = file_path.as_posix()
        lines.append(f"  + {display}")

    if skipped_files:
        lines.append(
            f"{style.dim('Archivos existentes que se conservarían')} ({len(skipped_files)}):"
        )
        for file_path in skipped_files:
            try:
                display = file_path.relative_to(project_root).as_posix()
            except ValueError:
                display = file_path.as_posix()
            lines.append(f"  = {display}")

    return "\n".join(lines)


def format_user_preferences(
    prefs: UserPreferences,
    config_path: Path,
    styler: CliStyler | None = None,
) -> str:
    """Formatea un resumen legible de las preferencias actuales del usuario."""
    style = styler or CliStyler(enabled=False)
    lines = [f"{style.bold('Archivo de preferencias:')} {config_path}"]
    if prefs.is_empty:
        lines.append(
            style.dim(
                "Sin preferencias guardadas. Usa 'sdd-init config --ide ... --preset ...' para definirlas."
            )
        )
        return "\n".join(lines)

    if prefs.ides is not None:
        lines.append(f"  - ides: {', '.join(prefs.ides)}")
    if prefs.mcps is not None:
        lines.append(f"  - mcps: {', '.join(prefs.mcps) if prefs.mcps else 'none'}")
    if prefs.app_type is not None:
        lines.append(f"  - app_type: {prefs.app_type}")
    if prefs.preset is not None:
        lines.append(f"  - preset: {prefs.preset}")
    if prefs.src_dir is not None:
        lines.append(f"  - src_dir: {prefs.src_dir}")
    if prefs.output_dir is not None:
        lines.append(f"  - output_dir: {prefs.output_dir}")
    return "\n".join(lines)
