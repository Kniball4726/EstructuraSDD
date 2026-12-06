"""Constructores de scaffolding para suites de editores (GitHub Spec Kit, Cursor, VS Code Copilot)."""

from __future__ import annotations

from pathlib import Path

from ..template_loader import render_ide_template
from ..templates import (
    render_constitution_md,
    render_mcp_servers_json,
    render_plan_md,
    render_spec_md,
    render_tasks_md,
    render_vscode_mcp_json,
)
from .context import BuilderContext, base_template_vars
from .prompts import SDD_PHASE_PROMPTS, SPECKIT_PROMPTS, render_prompt_files


def build_speckit(ctx: BuilderContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Construye carpetas y archivos nativos de GitHub Spec Kit."""
    dirs = [
        Path(".specify"),
        Path(".specify") / "memory",
        Path(".specify") / "templates",
        Path(".specify") / "scripts",
        Path(".github"),
        Path(".github") / "prompts",
    ]
    files: list[tuple[Path, str]] = [
        (
            Path(".specify") / "memory" / "constitution.md",
            render_constitution_md(
                ctx.project_name,
                ctx.src_dir,
                preset_name=ctx.preset_name,
                app_type_name=ctx.app_type_name,
                templates_dir=ctx.templates_dir,
            ),
        ),
        (
            Path(".specify") / "templates" / "spec-template.md",
            render_spec_md(
                ctx.project_name,
                "NNN",
                ctx.created_on,
                app_type_name=ctx.app_type_name,
                templates_dir=ctx.templates_dir,
            ),
        ),
        (
            Path(".specify") / "templates" / "plan-template.md",
            render_plan_md(
                ctx.project_name,
                "NNN",
                ctx.src_dir,
                preset_name=ctx.preset_name,
                app_type_name=ctx.app_type_name,
                templates_dir=ctx.templates_dir,
            ),
        ),
        (
            Path(".specify") / "templates" / "tasks-template.md",
            render_tasks_md(
                ctx.project_name,
                "NNN",
                app_type_name=ctx.app_type_name,
                templates_dir=ctx.templates_dir,
            ),
        ),
        *render_prompt_files(
            SPECKIT_PROMPTS,
            "github_prompt.md.tmpl",
            Path(".github") / "prompts",
            ".prompt.md",
            ctx,
        ),
    ]
    return dirs, files


def build_cursor(ctx: BuilderContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Construye carpetas y archivos nativos de Cursor."""
    variables = base_template_vars(ctx)
    dirs = [Path(".cursor"), Path(".cursor") / "rules"]
    files = [
        (
            Path(".cursor") / "rules" / "sdd.mdc",
            render_ide_template("cursor_rule.mdc.tmpl", variables, ctx.templates_dir),
        ),
        (Path(".cursor") / "mcp.json", render_mcp_servers_json(ctx.mcps)),
    ]
    return dirs, files


def build_vscode_copilot(ctx: BuilderContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Construye carpetas y archivos nativos de VS Code + GitHub Copilot."""
    variables = base_template_vars(ctx)
    dirs = [Path(".github"), Path(".github") / "prompts", Path(".vscode")]
    files: list[tuple[Path, str]] = [
        (
            Path(".github") / "copilot-instructions.md",
            render_ide_template(
                "copilot_instructions.md.tmpl", variables, ctx.templates_dir
            ),
        ),
        (Path(".vscode") / "mcp.json", render_vscode_mcp_json(ctx.mcps)),
        *render_prompt_files(
            SDD_PHASE_PROMPTS,
            "github_prompt.md.tmpl",
            Path(".github") / "prompts",
            ".prompt.md",
            ctx,
        ),
    ]
    return dirs, files
