"""Constructores declarativos de carpetas y archivos por cada IDE/agente."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from types import MappingProxyType

from .ide_profiles import IDE_PROFILES, primary_constitution_path
from .mcp_catalog import render_grok_mcp_toml_section
from .templates import (
    render_constitution_md,
    render_ide_template,
    render_mcp_servers_json,
    render_opencode_commands,
    render_opencode_json,
    render_plan_md,
    render_spec_md,
    render_tasks_md,
    render_vscode_mcp_json,
)


@dataclass(frozen=True)
class IdeArtifacts:
    """Carpetas, archivos y descripciones generadas por la combinación de IDEs."""

    directories: tuple[Path, ...]
    files: tuple[tuple[Path, str], ...]
    summary_lines: tuple[str, ...]


@dataclass(frozen=True)
class _BuilderContext:
    project_name: str
    src_dir: str
    preset_name: str
    constitution_path: str
    created_on: date
    mcps: tuple[str, ...]
    templates_dir: Path | None


_SDD_PHASE_PROMPTS: tuple[tuple[str, str, str], ...] = (
    (
        "spec",
        "Redacta o refina una especificación SDD en specs/<NNN>/spec.md",
        "Revisa `AGENTS.md` y `$constitution_path`. Completa `specs/<NNN>/spec.md` con "
        "objetivos, no objetivos, requisitos verificables y criterios de aceptación sin implementar código aún.",
    ),
    (
        "plan",
        "Diseña el plan técnico en specs/<NNN>/plan.md",
        "Lee `$constitution_path`, `MEMORY.md` y `specs/<NNN>/spec.md`. Diseña la arquitectura "
        "modular en `$src_dir/`, contratos e interfaces y estrategia de pruebas en `specs/<NNN>/plan.md`.",
    ),
    (
        "tasks",
        "Desglosa specs/<NNN>/plan.md en tareas verificables",
        "Convierte `specs/<NNN>/plan.md` en una lista ordenada de tareas atómicas y testeables "
        "dentro de `specs/<NNN>/tasks.md`, incluyendo refactorización modular y actualización de `MEMORY.md`.",
    ),
    (
        "implement",
        "Implementa las tareas de specs/<NNN>/tasks.md con pruebas",
        "Ejecuta las tareas de `specs/<NNN>/tasks.md` dentro de `$src_dir/`, crea pruebas en `tests/`, "
        "verifica que pasen en verde, refactoriza y registra decisiones en `MEMORY.md`.",
    ),
)

_SPECKIT_PROMPTS: tuple[tuple[str, str, str], ...] = (
    (
        "speckit.constitution",
        "Define o actualiza la constitución del proyecto en .specify/memory/constitution.md",
        "Actualiza `.specify/memory/constitution.md` con principios no negociables, stack, "
        "límites arquitectónicos y criterios de calidad del proyecto.",
    ),
    (
        "speckit.specify",
        "Genera specs/<NNN>/spec.md a partir de requisitos de negocio",
        "Redacta `specs/<NNN>/spec.md` enfocándote en el qué y el porqué: historias de usuario, "
        "requisitos funcionales/no funcionales y criterios de aceptación medibles.",
    ),
    (
        "speckit.plan",
        "Genera el plan técnico en specs/<NNN>/plan.md",
        "Traduce `specs/<NNN>/spec.md` en un diseño técnico dentro de `specs/<NNN>/plan.md` "
        "alineado con `.specify/memory/constitution.md` y `$src_dir/`.",
    ),
    (
        "speckit.tasks",
        "Genera el checklist de tareas en specs/<NNN>/tasks.md",
        "Desglosa `specs/<NNN>/plan.md` en tareas incrementales y verificables en `specs/<NNN>/tasks.md`.",
    ),
    (
        "speckit.implement",
        "Ejecuta el checklist de specs/<NNN>/tasks.md",
        "Implementa las tareas definidas en `specs/<NNN>/tasks.md` dentro de `$src_dir/`, "
        "ejecuta las pruebas en `tests/` y actualiza `MEMORY.md`.",
    ),
)


def _base_vars(ctx: _BuilderContext) -> dict[str, str]:
    return {
        "project_name": ctx.project_name,
        "src_dir": ctx.src_dir,
        "constitution_path": ctx.constitution_path,
    }


def _render_prompt_files(
    prompts: tuple[tuple[str, str, str], ...],
    template_name: str,
    target_dir: Path,
    extension: str,
    ctx: _BuilderContext,
) -> list[tuple[Path, str]]:
    """Renderiza una colección de comandos/prompts en la carpeta objetivo."""
    rendered: list[tuple[Path, str]] = []
    for name, description, raw_instructions in prompts:
        instructions = raw_instructions.replace("$src_dir", ctx.src_dir).replace(
            "$constitution_path", ctx.constitution_path
        )
        content = render_ide_template(
            template_name,
            {"description": description, "instructions": instructions},
            ctx.templates_dir,
        )
        rendered.append((target_dir / f"{name}{extension}", content))
    return rendered


def _opencode_builder(
    ctx: _BuilderContext,
) -> tuple[list[Path], list[tuple[Path, str]]]:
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


def _antigravity_builder(
    ctx: _BuilderContext,
) -> tuple[list[Path], list[tuple[Path, str]]]:
    variables = _base_vars(ctx)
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


def _speckit_builder(
    ctx: _BuilderContext,
) -> tuple[list[Path], list[tuple[Path, str]]]:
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
                templates_dir=ctx.templates_dir,
            ),
        ),
        (
            Path(".specify") / "templates" / "spec-template.md",
            render_spec_md(
                ctx.project_name,
                "NNN",
                ctx.created_on,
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
                templates_dir=ctx.templates_dir,
            ),
        ),
        (
            Path(".specify") / "templates" / "tasks-template.md",
            render_tasks_md(
                ctx.project_name,
                "NNN",
                templates_dir=ctx.templates_dir,
            ),
        ),
        *_render_prompt_files(
            _SPECKIT_PROMPTS,
            "github_prompt.md.tmpl",
            Path(".github") / "prompts",
            ".prompt.md",
            ctx,
        ),
    ]
    return dirs, files


def _claude_code_builder(
    ctx: _BuilderContext,
) -> tuple[list[Path], list[tuple[Path, str]]]:
    variables = _base_vars(ctx)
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
        *_render_prompt_files(
            _SDD_PHASE_PROMPTS,
            "claude_command.md.tmpl",
            Path(".claude") / "commands",
            ".md",
            ctx,
        ),
    ]
    return dirs, files


def _cursor_builder(
    ctx: _BuilderContext,
) -> tuple[list[Path], list[tuple[Path, str]]]:
    variables = _base_vars(ctx)
    dirs = [Path(".cursor"), Path(".cursor") / "rules"]
    files = [
        (
            Path(".cursor") / "rules" / "sdd.mdc",
            render_ide_template("cursor_rule.mdc.tmpl", variables, ctx.templates_dir),
        ),
        (Path(".cursor") / "mcp.json", render_mcp_servers_json(ctx.mcps)),
    ]
    return dirs, files


def _vscode_copilot_builder(
    ctx: _BuilderContext,
) -> tuple[list[Path], list[tuple[Path, str]]]:
    variables = _base_vars(ctx)
    dirs = [Path(".github"), Path(".github") / "prompts", Path(".vscode")]
    files: list[tuple[Path, str]] = [
        (
            Path(".github") / "copilot-instructions.md",
            render_ide_template(
                "copilot_instructions.md.tmpl", variables, ctx.templates_dir
            ),
        ),
        (Path(".vscode") / "mcp.json", render_vscode_mcp_json(ctx.mcps)),
        *_render_prompt_files(
            _SDD_PHASE_PROMPTS,
            "github_prompt.md.tmpl",
            Path(".github") / "prompts",
            ".prompt.md",
            ctx,
        ),
    ]
    return dirs, files


def _codex_builder(
    ctx: _BuilderContext,
) -> tuple[list[Path], list[tuple[Path, str]]]:
    variables = _base_vars(ctx)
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


def _grok_builder(
    ctx: _BuilderContext,
) -> tuple[list[Path], list[tuple[Path, str]]]:
    variables = _base_vars(ctx)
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


_IDE_BUILDERS: Mapping[
    str, Callable[[_BuilderContext], tuple[list[Path], list[tuple[Path, str]]]]
] = MappingProxyType(
    {
        "opencode": _opencode_builder,
        "antigravity": _antigravity_builder,
        "spec-kit": _speckit_builder,
        "claude-code": _claude_code_builder,
        "cursor": _cursor_builder,
        "vscode-copilot": _vscode_copilot_builder,
        "codex": _codex_builder,
        "grok": _grok_builder,
    }
)


def build_ide_artifacts(
    ides: tuple[str, ...],
    project_name: str,
    src_dir: str,
    preset_name: str,
    created_on: date,
    mcps: tuple[str, ...] = (),
    templates_dir: Path | None = None,
) -> IdeArtifacts:
    """Construye y deduplica carpetas y archivos para los IDEs seleccionados."""
    ctx = _BuilderContext(
        project_name=project_name,
        src_dir=src_dir,
        preset_name=preset_name,
        constitution_path=primary_constitution_path(ides),
        created_on=created_on,
        mcps=mcps,
        templates_dir=templates_dir,
    )

    dirs: list[Path] = []
    seen_dirs: set[Path] = set()
    files_by_path: dict[Path, str] = {}
    summary_lines: list[str] = []

    for ide_key in ides:
        builder = _IDE_BUILDERS[ide_key]
        ide_dirs, ide_files = builder(ctx)
        for directory in ide_dirs:
            if directory not in seen_dirs:
                seen_dirs.add(directory)
                dirs.append(directory)
        for file_path, content in ide_files:
            if file_path not in files_by_path:
                files_by_path[file_path] = content
        summary_lines.append(IDE_PROFILES[ide_key].summary_bullet)

    return IdeArtifacts(
        directories=tuple(dirs),
        files=tuple(files_by_path.items()),
        summary_lines=tuple(summary_lines),
    )
