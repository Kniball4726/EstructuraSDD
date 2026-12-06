"""Parser y handler del subcomando `sdd-init config` para gestionar `~/.sdd-init.toml`."""

from __future__ import annotations

import argparse
from typing import TextIO

from .app_types import APP_TYPE_ORDER
from .cli_extension_parsers import add_no_color_argument
from .cli_style import CliStyler, resolve_color_enabled
from .ide_profiles import IDE_ORDER
from .mcp_catalog import MCP_ORDER
from .presets import PRESET_ORDER
from .user_prefs import (
    UserPreferences,
    default_user_config_path,
    format_user_preferences,
    load_user_preferences,
    reset_user_preferences,
    save_user_preferences,
)
from .validators import (
    ValidationError,
    validate_app_type,
    validate_directory_name,
    validate_ides,
    validate_mcps,
    validate_output_dir,
    validate_preset_name,
)


def build_config_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para `sdd-init config`."""
    parser = argparse.ArgumentParser(
        prog="sdd-init config",
        description=(
            "Consulta, guarda o restablece preferencias por defecto en ~/.sdd-init.toml "
            "(también configurable mediante SDD_INIT_CONFIG)."
        ),
    )
    parser.add_argument(
        "--ide",
        default=None,
        help=f"IDE(s) por defecto separados por coma ({', '.join(IDE_ORDER)}).",
    )
    parser.add_argument(
        "--mcp",
        default=None,
        help=f"MCP(s) por defecto separados por coma o 'none' ({', '.join(MCP_ORDER)}).",
    )
    parser.add_argument(
        "--type",
        dest="app_type",
        default=None,
        help=f"Tipo de desarrollo por defecto ({', '.join(APP_TYPE_ORDER)}).",
    )
    parser.add_argument(
        "--preset",
        default=None,
        help=f"Stack/lenguaje por defecto ({', '.join(PRESET_ORDER)}).",
    )
    parser.add_argument(
        "--src-dir",
        default=None,
        help="Carpeta de código fuente por defecto (ej. src o app).",
    )
    parser.add_argument(
        "-o",
        "--output",
        dest="output_dir",
        default=None,
        help="Carpeta padre por defecto donde se crearán los nuevos proyectos.",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Elimina el archivo de preferencias ~/.sdd-init.toml.",
    )
    add_no_color_argument(parser)
    return parser


def run_config_command(
    args_list: list[str],
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    force_no_color: bool = False,
) -> int:
    """Muestra, actualiza o restablece las preferencias en `~/.sdd-init.toml`."""
    args = build_config_parser().parse_args(args_list)
    no_color = force_no_color or args.no_color
    out_style = CliStyler(resolve_color_enabled(out_stream, no_color=no_color))
    err_style = CliStyler(resolve_color_enabled(err_stream, no_color=no_color))
    config_path = default_user_config_path()

    try:
        if args.reset:
            removed = reset_user_preferences(config_path)
            if removed:
                print(
                    out_style.success(f"Preferencias eliminadas: {config_path}"),
                    file=out_stream,
                )
            else:
                print(
                    out_style.dim(f"No existía archivo de preferencias en: {config_path}"),
                    file=out_stream,
                )
            return 0

        existing = load_user_preferences(config_path)
        has_updates = any(
            value is not None
            for value in (
                args.ide,
                args.mcp,
                args.app_type,
                args.preset,
                args.src_dir,
                args.output_dir,
            )
        )
        if not has_updates:
            print(format_user_preferences(existing, config_path, out_style), file=out_stream)
            return 0

        updated = UserPreferences(
            ides=validate_ides(args.ide) if args.ide is not None else existing.ides,
            mcps=validate_mcps(args.mcp) if args.mcp is not None else existing.mcps,
            app_type=(
                validate_app_type(args.app_type)
                if args.app_type is not None
                else existing.app_type
            ),
            preset=(
                validate_preset_name(args.preset)
                if args.preset is not None
                else existing.preset
            ),
            src_dir=(
                validate_directory_name(args.src_dir, field_label="carpeta de código")
                if args.src_dir is not None
                else existing.src_dir
            ),
            output_dir=(
                validate_output_dir(args.output_dir).resolve()
                if args.output_dir is not None
                else existing.output_dir
            ),
        )
        saved_path = save_user_preferences(updated, config_path)
    except (ValidationError, OSError) as exc:
        print(err_style.error(f"Error: {exc}"), file=err_stream)
        return 1

    print(out_style.success(f"Preferencias guardadas en: {saved_path}"), file=out_stream)
    print(format_user_preferences(updated, saved_path, out_style), file=out_stream)
    return 0
