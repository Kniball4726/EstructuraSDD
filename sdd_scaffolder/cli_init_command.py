"""Handler del comando principal `init` (creación interactiva, flags y `--dry-run`)."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import TextIO, TypeVar

from ._version import __version__
from .app_types import APP_TYPES, DEFAULT_APP_TYPE
from .blueprint import build_scaffold_plan
from .cli_banner import print_welcome_banner
from .cli_parsers import build_init_parser
from .cli_presentation import format_dry_run_preview, format_next_steps
from .cli_prompts import (
    InputFn,
    prompt_app_type_selection,
    prompt_exit_pause,
    prompt_ide_selection,
    prompt_mcp_selection,
    prompt_output_dir,
    prompt_preset_selection,
    prompt_project_name,
)
from .cli_style import CliStyler, resolve_color_enabled
from .config import DEFAULT_SRC_DIR, ScaffoldConfig, ScaffoldResult
from .generator import ProjectExistsError, create_sdd_project
from .ide_profiles import DEFAULT_IDES, IDE_PROFILES
from .mcp_catalog import DEFAULT_MCPS, MCP_CATALOG, ides_support_project_mcp
from .presets import DEFAULT_PRESET_NAME
from .tree_formatter import format_directory_tree
from .user_prefs import load_user_preferences
from .validators import (
    ValidationError,
    validate_app_type,
    validate_ides,
    validate_mcps,
    validate_output_dir,
    validate_preset_name,
)

_T = TypeVar("_T")


def _resolve_option(
    cli_value: str | None,
    pref_value: _T | None,
    default_value: _T,
    *,
    interactive: bool,
    parse_fn: Callable[[str], _T],
    prompt_fn: Callable[[], _T],
) -> _T:
    """Resuelve una opción con prioridad: flag CLI -> prompt interactivo -> preferencia -> defecto."""
    if cli_value is not None:
        return parse_fn(cli_value)
    if interactive:
        return prompt_fn()
    return pref_value if pref_value is not None else default_value


def _resolve_init_config(
    args_list: list[str],
    input_fn: InputFn,
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> tuple[ScaffoldConfig, bool, bool, CliStyler, CliStyler]:
    """Parsea argumentos, ejecuta prompts interactivos faltantes y arma `ScaffoldConfig`."""
    args = build_init_parser().parse_args(args_list)
    no_color = force_no_color or args.no_color
    out_style = CliStyler(resolve_color_enabled(out_stream, no_color=no_color))
    err_style = CliStyler(resolve_color_enabled(err_stream, no_color=no_color))
    prefs = load_user_preferences()

    interactive_mode = args.project_name is None
    if interactive_mode:
        print_welcome_banner(out_stream, out_style, version=__version__, no_banner=args.no_banner)

    project_name = (
        args.project_name
        if not interactive_mode
        else prompt_project_name(input_fn=input_fn, err_stream=err_stream, styler=err_style)
    )
    base_dir = _resolve_option(
        args.output,
        prefs.output_dir,
        Path.cwd(),
        interactive=interactive_mode,
        parse_fn=validate_output_dir,
        prompt_fn=lambda: prompt_output_dir(
            input_fn=input_fn,
            out_stream=out_stream,
            err_stream=err_stream,
            styler=out_style,
            default_dir=prefs.output_dir,
        ),
    )
    selected_ides = _resolve_option(
        args.ide,
        prefs.ides,
        DEFAULT_IDES,
        interactive=interactive_mode,
        parse_fn=validate_ides,
        prompt_fn=lambda: prompt_ide_selection(
            input_fn=input_fn,
            out_stream=out_stream,
            err_stream=err_stream,
            styler=out_style,
            default_ides=prefs.ides,
        ),
    )
    supports_mcp = ides_support_project_mcp(selected_ides)
    selected_mcps = _resolve_option(
        args.mcp,
        prefs.mcps if supports_mcp else None,
        DEFAULT_MCPS,
        interactive=interactive_mode and supports_mcp,
        parse_fn=validate_mcps,
        prompt_fn=lambda: prompt_mcp_selection(
            input_fn=input_fn,
            out_stream=out_stream,
            err_stream=err_stream,
            styler=out_style,
            default_mcps=prefs.mcps,
        ),
    )
    selected_app_type = _resolve_option(
        args.app_type,
        prefs.app_type,
        DEFAULT_APP_TYPE,
        interactive=interactive_mode,
        parse_fn=validate_app_type,
        prompt_fn=lambda: prompt_app_type_selection(
            input_fn=input_fn,
            out_stream=out_stream,
            err_stream=err_stream,
            styler=out_style,
            default_app_type=prefs.app_type,
        ),
    )
    selected_preset = _resolve_option(
        args.preset,
        prefs.preset,
        DEFAULT_PRESET_NAME,
        interactive=interactive_mode,
        parse_fn=validate_preset_name,
        prompt_fn=lambda: prompt_preset_selection(
            input_fn=input_fn,
            out_stream=out_stream,
            err_stream=err_stream,
            styler=out_style,
            default_preset=prefs.preset,
        ),
    )
    effective_src_dir = (
        args.src_dir
        if args.src_dir is not None
        else (prefs.src_dir if prefs.src_dir is not None else DEFAULT_SRC_DIR)
    )

    config = ScaffoldConfig(
        project_name=project_name,
        base_dir=base_dir,
        src_dir=effective_src_dir,
        ides=selected_ides,
        mcps=selected_mcps,
        preset=selected_preset,
        app_type=selected_app_type,
        init_git=False,
        templates_dir=args.templates_dir,
        overwrite=args.force,
    )
    return config, args.dry_run, interactive_mode, out_style, err_style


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
        config, dry_run, interactive_mode, out_style, err_style = _resolve_init_config(
            args_list,
            input_fn,
            out_stream,
            err_stream,
            force_no_color=force_no_color,
        )
        if dry_run:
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
            if interactive_mode:
                prompt_exit_pause(input_fn=input_fn, styler=out_style)
            return 0

        result = create_sdd_project(config)
    except (KeyboardInterrupt, EOFError):
        print(err_style.warn("\nOperación cancelada por el usuario."), file=err_stream)
        return 130
    except (ValidationError, ProjectExistsError, OSError) as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        if interactive_mode:
            prompt_exit_pause(input_fn=input_fn, styler=err_style)
        return 1

    _print_init_summary(config, result, out_stream, out_style)
    if interactive_mode:
        prompt_exit_pause(input_fn=input_fn, styler=out_style)
    return 0
