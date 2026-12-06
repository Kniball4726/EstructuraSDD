"""Handlers de consulta e inspección del CLI (`list`, `status` y `doctor`)."""

from __future__ import annotations

from typing import TextIO

from ._version import __version__
from .cli_banner import print_welcome_banner
from .cli_completion import render_shell_completion
from .cli_parsers import build_audit_parser, build_completion_parser, build_list_parser
from .cli_presentation import format_catalog_list
from .cli_style import CliStyler, resolve_color_enabled
from .doctor import audit_sdd_project, format_audit_json, format_audit_report
from .project_discovery import InvalidProjectError


def run_list_command(
    args_list: list[str],
    out_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Muestra todos los IDEs, perfiles y servidores MCP disponibles."""
    args = build_list_parser().parse_args(args_list)
    out_style = CliStyler(
        resolve_color_enabled(out_stream, no_color=force_no_color or args.no_color)
    )
    print_welcome_banner(out_stream, out_style, version=__version__, no_banner=args.no_banner)
    print(format_catalog_list(out_style), file=out_stream)
    return 0


def run_audit_command(
    command_name: str,
    args_list: list[str],
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Ejecuta `status` (informativo) o `doctor` (falla con código 1 si hay faltantes)."""
    args = build_audit_parser(command_name).parse_args(args_list)
    no_color = force_no_color or args.no_color
    out_style = CliStyler(resolve_color_enabled(out_stream, no_color=no_color))
    err_style = CliStyler(resolve_color_enabled(err_stream, no_color=no_color))

    try:
        audit = audit_sdd_project(args.project_path)
    except (InvalidProjectError, OSError) as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        return 1

    if args.json:
        print(format_audit_json(audit), file=out_stream)
    else:
        print(format_audit_report(audit, styler=out_style), file=out_stream)

    if command_name == "doctor" and not audit.is_healthy:
        return 1
    return 0


def run_completion_command(
    args_list: list[str],
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Imprime el script de autocompletado de shell (`bash`, `zsh` o `powershell`)."""
    args = build_completion_parser().parse_args(args_list)
    err_style = CliStyler(
        resolve_color_enabled(err_stream, no_color=force_no_color or args.no_color)
    )
    try:
        script = render_shell_completion(args.shell)
    except ValueError as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        return 1
    print(script, end="", file=out_stream)
    return 0
