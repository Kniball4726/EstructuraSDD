"""Handler del comando principal `init` (creación interactiva, flags y `--dry-run`)."""

from __future__ import annotations

from typing import TextIO

from .app_types import APP_TYPES, DEFAULT_APP_TYPE
from .blueprint import build_scaffold_plan
from .cli_init_resolver import resolve_init_config
from .cli_presentation import format_dry_run_preview, format_next_steps
from .cli_prompts import InputFn, prompt_exit_pause
from .cli_style import CliStyler, resolve_color_enabled
from .config import ScaffoldConfig, ScaffoldResult
from .generator import ProjectExistsError, create_sdd_project
from .ide_profiles import IDE_PROFILES
from .mcp_catalog import MCP_CATALOG
from .tree_formatter import format_directory_tree
from .validators import ValidationError


def _print_dry_run_plan(
    config: ScaffoldConfig,
    out_stream: TextIO,
    out_style: CliStyler,
) -> None:
    """Renderiza la vista previa `--dry-run` del plan de scaffolding sin escribir en disco."""
    plan = build_scaffold_plan(config)
    resolved_root = config.project_root.resolve()
    planned_files = [resolved_root / rel_path for rel_path, _ in plan.files]
    print("", file=out_stream)
    print(
        format_dry_run_preview(
            resolved_root,
            planned_files,
            out_style,
            action_label="Archivos que se crearían",
        ),
        file=out_stream,
    )


def _print_init_summary(
    config: ScaffoldConfig,
    result: ScaffoldResult,
    out_stream: TextIO,
    out_style: CliStyler,
) -> None:
    """Imprime el resumen del scaffolding creado, el árbol de directorios y próximos pasos."""
    ide_names = ", ".join(IDE_PROFILES[key].display_name for key in config.ides)
    print(
        out_style.success(
            f"\nScaffolding SDD creado correctamente en: {result.project_root.resolve()}"
        ),
        file=out_stream,
    )
    print(f"Entorno(s) configurado(s): {ide_names}", file=out_stream)
    if config.app_type != DEFAULT_APP_TYPE:
        print(
            f"Tipo de desarrollo: {APP_TYPES[config.app_type].display_name}",
            file=out_stream,
        )
    if config.mcps:
        mcp_names = ", ".join(MCP_CATALOG[key].display_name for key in config.mcps)
        print(f"Servidores MCP preconfigurados: {mcp_names}", file=out_stream)
    print("", file=out_stream)
    print(
        format_directory_tree(
            result.project_root,
            encoding=getattr(out_stream, "encoding", "utf-8"),
        ),
        file=out_stream,
    )
    print("", file=out_stream)
    print(format_next_steps(result.project_root, config.ides, out_style), file=out_stream)


def run_init_command(
    args_list: list[str],
    input_fn: InputFn,
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Ejecuta el flujo de creación (o vista previa `--dry-run`) de un proyecto SDD."""
    err_style = CliStyler(resolve_color_enabled(err_stream, no_color=force_no_color))
    interactive_mode = False
    try:
        resolved = resolve_init_config(
            args_list,
            input_fn,
            out_stream,
            err_stream,
            force_no_color=force_no_color,
        )
        interactive_mode = resolved.interactive_mode
        err_style = resolved.err_style
        if resolved.dry_run:
            _print_dry_run_plan(resolved.config, out_stream, resolved.out_style)
            if interactive_mode:
                prompt_exit_pause(input_fn=input_fn, styler=resolved.out_style)
            return 0

        result = create_sdd_project(resolved.config)
    except (KeyboardInterrupt, EOFError):
        print(err_style.warn("\nOperación cancelada por el usuario."), file=err_stream)
        return 130
    except (ValidationError, ProjectExistsError, OSError) as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        if interactive_mode:
            prompt_exit_pause(input_fn=input_fn, styler=err_style)
        return 1

    _print_init_summary(resolved.config, result, out_stream, resolved.out_style)
    if interactive_mode:
        prompt_exit_pause(input_fn=input_fn, styler=resolved.out_style)
    return 0
