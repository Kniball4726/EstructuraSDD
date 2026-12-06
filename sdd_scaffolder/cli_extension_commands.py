"""Handlers de extensión de proyectos SDD existentes (`add-spec` y `add-ide`)."""

from __future__ import annotations

from typing import TextIO

from ._version import __version__
from .cli_banner import print_welcome_banner
from .cli_extension_parsers import build_add_ide_parser, build_add_spec_parser
from .cli_presentation import format_dry_run_preview
from .cli_prompts import InputFn, prompt_ide_selection
from .cli_style import CliStyler, create_cli_stylers
from .ide_extension import IdeAdditionResult, add_ides_to_project
from .ide_profiles import IDE_PROFILES
from .mcp_catalog import DEFAULT_MCPS
from .project_discovery import InvalidProjectError
from .specs import add_spec_iteration
from .tree_formatter import format_directory_tree
from .validators import ValidationError, validate_ides, validate_mcps


def _print_add_ide_result(
    result: IdeAdditionResult,
    *,
    dry_run: bool,
    out_stream: TextIO,
    out_style: CliStyler,
) -> None:
    """Imprime la vista previa `--dry-run` o el resumen final de `add-ide`."""
    if dry_run:
        print(
            format_dry_run_preview(
                result.project_root,
                result.created_files,
                out_style,
                skipped_files=result.skipped_files,
            ),
            file=out_stream,
        )
        return

    ide_names = ", ".join(IDE_PROFILES[key].display_name for key in result.added_ides)
    print(
        out_style.success(f"\nIDEs agregados en {result.project_root}: {ide_names}"),
        file=out_stream,
    )
    print(f"Archivos creados/actualizados: {len(result.created_files)}", file=out_stream)
    if result.skipped_files:
        print(
            out_style.warn(
                "Archivos existentes conservados (usa --force para sobrescribir): "
                f"{len(result.skipped_files)}"
            ),
            file=out_stream,
        )


def run_add_spec_command(
    args_list: list[str],
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Ejecuta el subcomando `add-spec` sobre un proyecto SDD existente."""
    args = build_add_spec_parser().parse_args(args_list)
    out_style, err_style = create_cli_stylers(
        out_stream, err_stream, no_color=force_no_color or args.no_color
    )

    try:
        result = add_spec_iteration(
            project_root=args.project_path,
            title=args.title,
            src_dir=args.src_dir,
            preset=args.preset,
            app_type=args.app_type,
            templates_dir=args.templates_dir,
        )
    except (ValidationError, InvalidProjectError, OSError) as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        return 1

    print(
        out_style.success(
            f"\nNueva especificación '{result.spec_id}' creada en: {result.spec_dir}\n"
        ),
        file=out_stream,
    )
    print(
        format_directory_tree(
            result.spec_dir,
            encoding=getattr(out_stream, "encoding", "utf-8"),
        ),
        file=out_stream,
    )
    return 0


def run_add_ide_command(
    args_list: list[str],
    input_fn: InputFn,
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Ejecuta el subcomando `add-ide` sobre un proyecto SDD existente."""
    args = build_add_ide_parser().parse_args(args_list)
    out_style, err_style = create_cli_stylers(
        out_stream, err_stream, no_color=force_no_color or args.no_color
    )

    try:
        if args.ide is None:
            print_welcome_banner(
                out_stream, out_style, version=__version__, no_banner=args.no_banner
            )
        selected_ides = (
            validate_ides(args.ide)
            if args.ide is not None
            else prompt_ide_selection(
                input_fn=input_fn,
                out_stream=out_stream,
                err_stream=err_stream,
                styler=out_style,
            )
        )
        selected_mcps = validate_mcps(args.mcp) if args.mcp is not None else DEFAULT_MCPS
        result = add_ides_to_project(
            project_root=args.project_path,
            ides=selected_ides,
            mcps=selected_mcps,
            src_dir=args.src_dir,
            preset=args.preset,
            templates_dir=args.templates_dir,
            overwrite=args.force,
            dry_run=args.dry_run,
        )
    except (KeyboardInterrupt, EOFError):
        print(err_style.warn("\nOperación cancelada por el usuario."), file=err_stream)
        return 130
    except (ValidationError, InvalidProjectError, OSError) as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        return 1

    _print_add_ide_result(
        result, dry_run=args.dry_run, out_stream=out_stream, out_style=out_style
    )
    return 0
