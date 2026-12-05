"""Constructores de scaffolding para agentes CLI (OpenCode, Antigravity, Claude Code, Codex, Grok)."""

from __future__ import annotations

from pathlib import Path

from ..mcp_renderers import render_grok_mcp_toml_section
from ..template_loader import render_ide_template
from ..templates import (
    render_mcp_servers_json,
    render_opencode_commands,
    render_opencode_json,
)
from .context import BuilderContext, base_template_vars
from .prompts import SDD_PHASE_PROMPTS, render_prompt_files


def build_opencode(ctx: BuilderContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Construye carpetas y archivos nativos de OpenCode."""
    dirs = [
        Path(".opencode"),
        Path(".opencode") / "commands",
        Path(".agents"),
        Path(".agents") / "skills",
    ]
    files: list[tuple[Path, str]] = [
        (Path("opencode.json"), render_opencode_json(ctx.mcps)),
        *(
            (Path(".opencode") / "commands" / filename, content)
            for filename, content in render_opencode_commands(
                ctx.src_dir, templates_dir=ctx.templates_dir
            )
        ),
    ]
    return dirs, files


def build_antigravity(ctx: BuilderContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Construye carpetas y archivos nativos de Antigravity."""
    variables = base_template_vars(ctx)
    dirs = [
        Path(".agents"),
        Path(".agents") / "rules",
        Path(".agents") / "skills",
        Path(".agents") / "skills" / "sdd-workflow",
    ]
    files = [
        (
            Path("GEMINI.md"),
            render_ide_template("gemini.md.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path(".agents") / "rules" / "sdd.md",
            render_ide_template("sdd_rule.md.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path(".agents") / "skills" / "sdd-workflow" / "SKILL.md",
            render_ide_template("sdd_skill.md.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return dirs, files


def build_claude_code(ctx: BuilderContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Construye carpetas y archivos nativos de Claude Code."""
    variables = base_template_vars(ctx)
    dirs = [
        Path(".claude"),
        Path(".claude") / "commands",
        Path(".claude") / "skills",
        Path(".claude") / "skills" / "sdd-workflow",
    ]
    files: list[tuple[Path, str]] = [
        (
            Path("CLAUDE.md"),
            render_ide_template("claude.md.tmpl", variables, ctx.templates_dir),
        ),
        (Path(".mcp.json"), render_mcp_servers_json(ctx.mcps)),
        (
            Path(".claude") / "skills" / "sdd-workflow" / "SKILL.md",
            render_ide_template("sdd_skill.md.tmpl", variables, ctx.templates_dir),
        ),
        *render_prompt_files(
            SDD_PHASE_PROMPTS,
            "claude_command.md.tmpl",
            Path(".claude") / "commands",
            ".md",
            ctx,
        ),
    ]
    return dirs, files


def build_codex(ctx: BuilderContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Construye carpetas y archivos nativos de ChatGPT / Codex."""
    variables = base_template_vars(ctx)
    dirs = [
        Path(".codex"),
        Path(".agents"),
        Path(".agents") / "skills",
        Path(".agents") / "skills" / "sdd-workflow",
    ]
    files = [
        (
            Path(".codex") / "config.toml",
            render_ide_template("codex_config.toml.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path(".agents") / "skills" / "sdd-workflow" / "SKILL.md",
            render_ide_template("sdd_skill.md.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return dirs, files


def build_grok(ctx: BuilderContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Construye carpetas y archivos nativos de Grok."""
    variables = base_template_vars(ctx)
    grok_config_vars = {
        **variables,
        "mcp_section": render_grok_mcp_toml_section(ctx.mcps).rstrip("\n"),
    }
    dirs = [
        Path(".grok"),
        Path(".grok") / "rules",
        Path(".grok") / "skills",
        Path(".grok") / "skills" / "sdd-workflow",
    ]
    files = [
        (
            Path("GROK.md"),
            render_ide_template("grok.md.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path(".grok") / "config.toml",
            render_ide_template("grok_config.toml.tmpl", grok_config_vars, ctx.templates_dir),
        ),
        (
            Path(".grok") / "rules" / "sdd.md",
            render_ide_template("sdd_rule.md.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path(".grok") / "skills" / "sdd-workflow" / "SKILL.md",
            render_ide_template("sdd_skill.md.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return dirs, files
