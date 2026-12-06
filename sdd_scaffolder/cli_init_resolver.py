"""Resolución de configuración inicial de `sdd-init` (flags, prompts y `~/.sdd-init.toml`)."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO, TypeVar

from ._version import __version__
from .app_types import DEFAULT_APP_TYPE
from .cli_banner import print_welcome_banner
from .cli_parsers import build_init_parser
from .cli_prompts import (
    InputFn,
    prompt_app_type_selection,
    prompt_ide_selection,
    prompt_mcp_selection,
    prompt_output_dir,
    prompt_preset_selection,
    prompt_project_name,
)
from .cli_style import CliStyler, create_cli_stylers
from .config import DEFAULT_SRC_DIR, ScaffoldConfig
from .ide_profiles import DEFAULT_IDES
from .mcp_catalog import DEFAULT_MCPS, ides_support_project_mcp
from .presets import DEFAULT_PRESET_NAME
from .user_prefs import UserPreferences, load_user_preferences
from .validators import (
    validate_app_type,
    validate_ides,
    validate_mcps,
    validate_output_dir,
    validate_preset_name,
)

_T = TypeVar("_T")


@dataclass(frozen=True)
class InitResolution:
    """Configuración y contexto resuelto listo para ejecutar `init` o `--dry-run`."""

    config: ScaffoldConfig
    dry_run: bool
    interactive_mode: bool
    out_style: CliStyler
    err_style: CliStyler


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


def _resolve_ide_and_mcp_choices(
    args: argparse.Namespace,
    prefs: UserPreferences,
    *,
    interactive: bool,
    input_fn: InputFn,
    out_stream: TextIO,
    err_stream: TextIO,
    out_style: CliStyler,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Resuelve los IDEs y servidores MCP según flags, prompts y preferencias."""
    selected_ides = _resolve_option(
        args.ide,
        prefs.ides,
        DEFAULT_IDES,
        interactive=interactive,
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
        interactive=interactive and supports_mcp,
        parse_fn=validate_mcps,
        prompt_fn=lambda: prompt_mcp_selection(
            input_fn=input_fn,
            out_stream=out_stream,
            err_stream=err_stream,
            styler=out_style,
            default_mcps=prefs.mcps,
        ),
    )
    return selected_ides, selected_mcps


def _resolve_profile_choices(
    args: argparse.Namespace,
    prefs: UserPreferences,
    *,
    interactive: bool,
    input_fn: InputFn,
    out_stream: TextIO,
    err_stream: TextIO,
    out_style: CliStyler,
) -> tuple[str, str]:
    """Resuelve el tipo de desarrollo (`--type`) y el stack (`--preset`)."""
    selected_app_type = _resolve_option(
        args.app_type,
        prefs.app_type,
        DEFAULT_APP_TYPE,
        interactive=interactive,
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
        interactive=interactive,
        parse_fn=validate_preset_name,
        prompt_fn=lambda: prompt_preset_selection(
            input_fn=input_fn,
            out_stream=out_stream,
            err_stream=err_stream,
            styler=out_style,
            default_preset=prefs.preset,
        ),
    )
    return selected_app_type, selected_preset


def resolve_init_config(
    args_list: list[str],
    input_fn: InputFn,
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> InitResolution:
    """Parsea argumentos, ejecuta prompts interactivos faltantes y arma `InitResolution`."""
    args = build_init_parser().parse_args(args_list)
    out_style, err_style = create_cli_stylers(
        out_stream, err_stream, no_color=force_no_color or args.no_color
    )
    prefs = load_user_preferences()

    interactive = args.project_name is None
    if interactive:
        print_welcome_banner(out_stream, out_style, version=__version__, no_banner=args.no_banner)

    project_name = (
        args.project_name
        if not interactive
        else prompt_project_name(input_fn=input_fn, err_stream=err_stream, styler=err_style)
    )
    base_dir = _resolve_option(
        args.output,
        prefs.output_dir,
        Path.cwd(),
        interactive=interactive,
        parse_fn=validate_output_dir,
        prompt_fn=lambda: prompt_output_dir(
            input_fn=input_fn,
            out_stream=out_stream,
            err_stream=err_stream,
            styler=out_style,
            default_dir=prefs.output_dir,
        ),
    )
    selected_ides, selected_mcps = _resolve_ide_and_mcp_choices(
        args,
        prefs,
        interactive=interactive,
        input_fn=input_fn,
        out_stream=out_stream,
        err_stream=err_stream,
        out_style=out_style,
    )
    selected_app_type, selected_preset = _resolve_profile_choices(
        args,
        prefs,
        interactive=interactive,
        input_fn=input_fn,
        out_stream=out_stream,
        err_stream=err_stream,
        out_style=out_style,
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
    return InitResolution(
        config=config,
        dry_run=args.dry_run,
        interactive_mode=interactive,
        out_style=out_style,
        err_style=err_style,
    )
