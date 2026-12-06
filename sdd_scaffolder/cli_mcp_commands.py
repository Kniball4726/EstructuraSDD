"""Handlers CLI dedicados a gestión de servidores MCP (`add-mcp`, `remove-mcp`, `sync-mcp`)."""

from __future__ import annotations

from typing import TextIO

from ._version import __version__
from .cli_banner import print_welcome_banner
from .cli_extension_parsers import (
    build_add_mcp_parser,
    build_remove_mcp_parser,
    build_sync_mcp_parser,
)
from .cli_presentation import format_dry_run_preview
from .cli_prompts import InputFn, prompt_mcp_selection
from .cli_style import CliStyler, resolve_color_enabled
from .ide_profiles import IDE_PROFILES
from .mcp_catalog import MCP_CATALOG
from .mcp_extension import add_mcps_to_project
from .mcp_sync import remove_mcps_from_project, sync_mcps_across_ides
from .project_discovery import InvalidProjectError
from .validators import ValidationError, validate_mcps


def _make_stylers(
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    no_color: bool = False,
) -> tuple[CliStyler, CliStyler]:
    return (
        CliStyler(resolve_color_enabled(out_stream, no_color=no_color)),
        CliStyler(resolve_color_enabled(err_stream, no_color=no_color)),
    )


def run_add_mcp_command(
    args_list: list[str],
    input_fn: InputFn,
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Ejecuta el subcomando `add-mcp` sobre un proyecto SDD existente."""
    args = build_add_mcp_parser().parse_args(args_list)
    out_style, err_style = _make_stylers(
        out_stream, err_stream, no_color=force_no_color or args.no_color
    )

    try:
        if args.mcp is None:
            print_welcome_banner(
                out_stream, out_style, version=__version__, no_banner=args.no_banner
            )
        selected_mcps = (
            validate_mcps(args.mcp)
            if args.mcp is not None
            else prompt_mcp_selection(
                input_fn=input_fn,
                out_stream=out_stream,
                err_stream=err_stream,
                styler=out_style,
            )
        )
        result = add_mcps_to_project(
            project_root=args.project_path,
            mcps=selected_mcps,
            ides=args.ide,
            dry_run=args.dry_run,
        )
    except (KeyboardInterrupt, EOFError):
        print(err_style.warn("\nOperación cancelada por el usuario."), file=err_stream)
        return 130
    except (ValidationError, InvalidProjectError, OSError) as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        return 1

    if args.dry_run:
        print(
            format_dry_run_preview(
                result.project_root,
                result.updated_files,
                out_style,
                action_label="Archivos MCP que se actualizarían",
            ),
            file=out_stream,
        )
        return 0

    mcp_names = ", ".join(MCP_CATALOG[key].display_name for key in result.added_mcps)
    ide_names = ", ".join(IDE_PROFILES[key].display_name for key in result.target_ides)
    print(
        out_style.success(
            f"\nServidores MCP configurados en {result.project_root}: {mcp_names}"
        ),
        file=out_stream,
    )
    print(f"IDEs actualizados: {ide_names}", file=out_stream)
    for file_path in result.updated_files:
        rel_path = file_path.relative_to(result.project_root).as_posix()
        print(f"  - {rel_path}", file=out_stream)
    return 0


def run_remove_mcp_command(
    args_list: list[str],
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Ejecuta el subcomando `remove-mcp` para quitar servidores MCP del proyecto."""
    args = build_remove_mcp_parser().parse_args(args_list)
    out_style, err_style = _make_stylers(
        out_stream, err_stream, no_color=force_no_color or args.no_color
    )

    try:
        result = remove_mcps_from_project(
            project_root=args.project_path,
            mcps=args.mcp,
            ides=args.ide,
            dry_run=args.dry_run,
        )
    except (ValidationError, InvalidProjectError, OSError) as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        return 1

    if args.dry_run:
        print(
            format_dry_run_preview(
                result.project_root,
                result.updated_files,
                out_style,
                action_label="Archivos MCP que se modificarían",
            ),
            file=out_stream,
        )
        return 0

    if not result.removed_mcps:
        print(
            out_style.dim("No se encontraron esos servidores MCP en los archivos del proyecto."),
            file=out_stream,
        )
        return 0

    print(
        out_style.success(
            f"\nServidores MCP eliminados en {result.project_root}: {', '.join(result.removed_mcps)}"
        ),
        file=out_stream,
    )
    for file_path in result.updated_files:
        rel_path = file_path.relative_to(result.project_root).as_posix()
        print(f"  - {rel_path}", file=out_stream)
    return 0


def run_sync_mcp_command(
    args_list: list[str],
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Ejecuta `sync-mcp` para alinear los MCPs entre todos los IDEs del proyecto."""
    args = build_sync_mcp_parser().parse_args(args_list)
    out_style, err_style = _make_stylers(
        out_stream, err_stream, no_color=force_no_color or args.no_color
    )

    try:
        result = sync_mcps_across_ides(
            project_root=args.project_path,
            ides=args.ide,
            dry_run=args.dry_run,
        )
    except (ValidationError, InvalidProjectError, OSError) as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        return 1

    if not result.synced_mcps:
        print(
            out_style.dim(
                "No se encontraron servidores MCP activos del catálogo para sincronizar."
            ),
            file=out_stream,
        )
        return 0

    if args.dry_run:
        print(
            format_dry_run_preview(
                result.project_root,
                result.updated_files,
                out_style,
                action_label=(
                    f"Archivos MCP que se sincronizarían ({', '.join(result.synced_mcps)})"
                ),
            ),
            file=out_stream,
        )
        return 0

    mcp_names = ", ".join(MCP_CATALOG[key].display_name for key in result.synced_mcps)
    ide_names = ", ".join(IDE_PROFILES[key].display_name for key in result.target_ides)
    print(
        out_style.success(f"\nServidores MCP sincronizados en {result.project_root}: {mcp_names}"),
        file=out_stream,
    )
    print(f"IDEs alineados: {ide_names}", file=out_stream)
    for file_path in result.updated_files:
        rel_path = file_path.relative_to(result.project_root).as_posix()
        print(f"  - {rel_path}", file=out_stream)
    return 0
